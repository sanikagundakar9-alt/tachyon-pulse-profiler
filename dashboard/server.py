import asyncio
import json
import os
import psutil
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from profiler.stack_walker import AsyncStackWalker

app = FastAPI(title="TachyonPulse Live APM Dashboard")
walker = AsyncStackWalker()


@app.get("/")
async def get_dashboard():
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.websocket("/ws/metrics")
async def websocket_metrics(websocket: WebSocket):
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

            payload = {
                "cpu_percent": cpu,
                "memory_mb": mem_mb,
                "threads": threads,
                "active_tasks": len(async_tasks),
                "top_stacks": top_stacks,
                "tasks_preview": async_tasks[:5]
            }

            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        pass