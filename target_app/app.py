import asyncio
import json
import os
import time
from fastapi import FastAPI

app = FastAPI(title="TachyonPulse Target Workload Simulator")

# Deliberate memory leak container for testing
LEAKED_MEMORY = []


@app.get("/")
async def health_check():
    """Fast endpoint to verify service health and check process PID."""
    return {
        "status": "healthy",
        "pid": os.getpid(),
        "message": "Target simulator is running smoothly."
    }


@app.get("/api/fast")
async def fast_async_endpoint():
    """Proper non-blocking async endpoint."""
    await asyncio.sleep(0.01)
    return {"endpoint": "fast", "latency_ms": 10}


@app.get("/api/blocker")
async def event_loop_blocker():
    """
    Deliberate Event-Loop Blocker (Mid-Review Detection Check):
    Uses synchronous time.sleep(0.05) inside an async def route,
    which freezes the entire asyncio event loop for 50ms.
    """
    time.sleep(0.05)  # Rogue 50ms synchronous block
    return {"endpoint": "blocker", "blocked_ms": 50}


@app.get("/api/cpu-spike")
async def cpu_bound_spike():
    """Simulates a heavy CPU-bound task (e.g., large JSON parsing/computation)."""
    payload = {"items": list(range(5000))}
    for _ in range(50):
        serialized = json.dumps(payload)
        _ = json.loads(serialized)
    return {"endpoint": "cpu-spike", "status": "completed"}


@app.get("/api/memory-leak")
async def simulate_memory_leak():
    """Allocates memory on every request without releasing it."""
    chunk = "X" * (1024 * 512)  # 512 KB string
    LEAKED_MEMORY.append(chunk)
    return {
        "endpoint": "memory-leak",
        "leaked_chunks": len(LEAKED_MEMORY),
        "approx_mb": round(len(LEAKED_MEMORY) * 0.5, 2)
    }


if __name__ == "__main__":
    import uvicorn
    print(f"Starting Target Simulator on PID: {os.getpid()}")
    uvicorn.run(app, host="127.0.0.1", port=8000)