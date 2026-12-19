# ⚡ TachyonPulse: Zero-Overhead Production Async & Thread Profiler

TachyonPulse is a lightweight, external statistical sampler and live APM dashboard designed for mixed `asyncio` + multi-threaded Python services (like FastAPI). It attaches to live Process IDs (PIDs) without code modifications or service restarts, pinpoints event-loop blockers, and streams real-time metrics and folded stack hotspots over WebSockets.

---

## 🚀 Features Implemented (Week 1 & Week 2)

* **External PID Attachment (`profiler/sampler.py`, `profiler/cli.py`):** Attaches to running Python PIDs and tracks CPU overhead, memory RSS, and active threads.
* **Target Workload Simulator (`target_app/app.py`):** A FastAPI + `asyncio` app with deliberate CPU spikes, memory leaks, and event-loop blockers for benchmarking.
* **Async-Aware Stack Walker (`profiler/stack_walker.py`):** Reconstructs coroutine `await` chains alongside OS thread dumps into folded stack profiles.
* **Event-Loop Blocker Detector (`profiler/blocker_detector.py`):** Detects synchronous blocking calls holding the event loop longer than a configurable threshold (default: `20.0 ms`).
* **Live APM Dashboard (`dashboard/server.py`, `dashboard/index.html`):** Real-time WebSocket streaming dashboard featuring live CPU/Memory graphs (Chart.js) and top folded stack hotspot bars (Flamegraph view).

---

## 📊 Mid-Project Review Audit Results

Verified using `benchmark_audit.py` with zero changes to the target application code:

| Audit Check | Metric | Target | Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Overhead Audit** | Throughput Degradation | `< 2.0%` | **`0.00%`** | ✅ PASS |
| **Blocker Detection** | Hidden `50ms` `time.sleep()` in `async def` | Detect `> 20.0 ms` | **`50.13 ms`** (`simulated_async_route`) | ✅ PASS |

---

## 🛠️ How to Run Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Live APM Dashboard
```bash
uvicorn dashboard.server:app --reload --port 8050
```
Open **`http://127.0.0.1:8050`** in your browser to view live CPU/Memory charts and folded stack hotspots.

### 3. Run the Mid-Project Benchmark & Audit Suite
```bash
python benchmark_audit.py
```

---

## 🗂️ Project Structure
```text
tachyon-pulse-profiler/
├── target_app/app.py              # Chaos FastAPI workload simulator
├── profiler/
│   ├── sampler.py                 # External PID sampler engine
│   ├── cli.py                     # CLI attachment wrapper
│   ├── stack_walker.py            # Async-aware folded stack reconstructor
│   └── blocker_detector.py        # Event-loop blocker detector
├── dashboard/
│   ├── server.py                  # FastAPI + WebSocket streaming backend
│   └── index.html                 # Live APM UI & Flamegraph hotspots
├── benchmark_audit.py             # Overhead (<2%) & 50ms blocker audit suite
└── requirements.txt               # Project dependencies
```