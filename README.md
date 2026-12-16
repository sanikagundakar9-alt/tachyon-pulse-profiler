# TachyonPulse — Zero-Overhead Production Async & Thread Profiler

A lightweight, non-intrusive APM and statistical profiler designed to debug live production Python services (`asyncio` + multi-threaded backends) with near-zero CPU overhead.

## Key Features
* **External PID Attachment:** Attaches to running Python processes without code changes or service restarts.
* **Event-Loop Blocker Detection:** Uses `sys.monitoring` to catch rogue synchronous calls (e.g., `time.sleep()`, heavy `json.loads()`) blocking the `asyncio` event loop.
* **Async-Aware Stack Walking:** Reconstructs full coroutine `await` chains alongside OS thread stacks.
* **Differential Flamegraphs & Live APM UI:** Real-time WebSocket streaming and before/after regression analysis.

## Project Structure
* `target_app/` — Workload simulator with deliberate CPU spikes, memory leaks, and event-loop blockers.
* `profiler/` — External PID sampler engine, stack aggregator, and CLI wrapper.
* `dashboard/` — Live React + D3-Flamegraph visualization interface.

## Quick Start
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python target_app/app.py
