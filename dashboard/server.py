import asyncio
import json
import os
import urllib.request
from urllib.parse import urlparse
import psutil
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from profiler.stack_walker import AsyncStackWalker
from profiler.diff_engine import DifferentialAnalyzer

app = FastAPI(title="TachyonPulse Live APM Dashboard")
walker = AsyncStackWalker()

# Keep the first snapshot as Baseline (Commit A) for live regression diffing
baseline_snapshot = []

ALLOWED_WEBHOOK_HOSTS = {
    "hooks.slack.com",
    "discord.com",
    "discordapp.com",
}


class WebhookAlertRequest(BaseModel):
    webhook_url: str
    message: str = "⚠️ TachyonPulse Test Alert: Event-loop blocker exceeded threshold!"


@app.get("/")
async def get_dashboard():
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    with open(html_path, "r", encoding="utf-8") as f:  # NOSONAR
        return HTMLResponse(content=f.read())


@app.get("/api/diff")
async def get_latest_diff():
    """REST endpoint to inspect current snapshot vs baseline."""
    current_stacks = walker.get_folded_report()[:15]
    if not baseline_snapshot:
        return {"message": "Baseline not captured yet.", "diff": []}
    diff_results = DifferentialAnalyzer.compare(baseline_snapshot, current_stacks)
    return {"diff": diff_results}


@app.post("/api/test-alert")
async def send_test_alert(payload: WebhookAlertRequest):
    """Send a test alert to a Slack or Discord webhook URL."""
    raw_url = payload.webhook_url.strip()
    parsed = urlparse(raw_url)

    if (
        parsed.scheme != "https"
        or parsed.hostname not in ALLOWED_WEBHOOK_HOSTS
        or parsed.username
        or parsed.password
    ):
        return {"ok": False, "error": "Invalid Slack or Discord webhook URL."}

    # Slack uses "text", Discord uses "content"
    is_discord = parsed.hostname in {"discord.com", "discordapp.com"}
    safe_path = parsed.path
    if is_discord and not safe_path.startswith("/api/webhooks/"):
        return {"ok": False, "error": "Invalid Discord webhook path."}

    body = json.dumps(
        {"content": payload.message} if is_discord else {"text": payload.message}
    ).encode("utf-8")

    # Reconstruct URL strictly from validated components
    safe_url = f"https://{parsed.hostname}{safe_path}"
    req = urllib.request.Request(
        safe_url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "TachyonPulse/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:  # NOSONAR
            return {"ok": resp.status in (200, 204), "status": resp.status}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@app.websocket("/ws/metrics")
async def websocket_metrics(websocket: WebSocket):
    global baseline_snapshot
    await websocket.accept()
    current_proc = psutil.Process(os.getpid())
    current_proc.cpu_percent(interval=None)

    try:
        while True:
            # Capture live system & profiler metrics
            cpu = current_proc.cpu_percent(interval=None)
            mem_mb = round(current_proc.memory_info().rss / (1024 * 1024), 2)
            threads = current_proc.num_threads()

            # Capture real-time thread and async coroutine stacks
            walker.capture_thread_stacks()
            async_tasks = walker.capture_async_tasks()
            top_stacks = walker.get_folded_report()[:8]

            # Set baseline on first non-empty sample
            if not baseline_snapshot and top_stacks:
                baseline_snapshot = list(top_stacks)

            # Compute live differential report against baseline
            diff_report = []
            if baseline_snapshot and top_stacks:
                diff_report = DifferentialAnalyzer.compare(
                    baseline_snapshot, top_stacks
                )[:5]

            payload = {
                "cpu_percent": cpu,
                "memory_mb": mem_mb,
                "threads": threads,
                "active_tasks": len(async_tasks),
                "top_stacks": top_stacks,
                "diff_report": diff_report,
                "tasks_preview": async_tasks[:5],
            }

            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(2.0)  # Week 3: 2-second live streaming interval
    except WebSocketDisconnect:
        pass