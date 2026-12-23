# ⚡ TachyonPulse: Zero-Overhead Production Async & Thread Profiler

![CI](https://github.com/sanikagundakar9-alt/tachyon-pulse-profiler/actions/workflows/perf-check.yml/badge.svg)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=sanikagundakar9-alt_tachyon-pulse-profiler&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=sanikagundakar9-alt_tachyon-pulse-profiler)

TachyonPulse is a lightweight, external statistical sampler and live APM dashboard designed for mixed `asyncio` + multi-threaded Python services (like FastAPI). It attaches to live Process IDs (PIDs) without code modifications or service restarts, pinpoints event-loop blockers, detects performance regressions across commits, streams real-time metrics and folded stack hotspots over WebSockets, and ships with automated CI/CD, SonarCloud code quality checks, and Docker support.

---

## 🚀 Features Implemented (Week 1 – Week 4)

- **External PID Attachment (`profiler/sampler.py`, `profiler/cli.py`):** Attaches to running Python PIDs and tracks CPU overhead, memory RSS, and active threads.
- **Target Workload Simulator (`target_app/app.py`):** A FastAPI + `asyncio` app with deliberate CPU spikes, memory leaks, and event-loop blockers for benchmarking.
- **Async-Aware Stack Walker (`profiler/stack_walker.py`):** Reconstructs coroutine `await` chains alongside OS thread dumps into folded stack profiles.
- **Event-Loop Blocker Detector (`profiler/blocker_detector.py`):** Detects synchronous blocking calls holding the event loop longer than a configurable threshold (default: `20.0 ms`).
- **Live APM Dashboard (`dashboard/server.py`, `dashboard/index.html`):** Real-time WebSocket streaming (`/ws/metrics`) every 2 seconds featuring live CPU/Memory graphs (Chart.js), top folded stack hotspot bars (Flamegraph view), and a live status indicator.
- **Differential Regression Engine (`profiler/diff_engine.py`):** Compares Baseline (`Commit A`) vs Current (`Commit B`) folded-stack snapshots (supporting both dict and tuple formats) to automatically detect `REGRESSION` and `IMPROVEMENT` deltas.
- **Live Regression Alerts:** Built-in dashboard UI panel powered by `DifferentialAnalyzer` highlighting performance regressions and improvements in real time.
- **CI/CD Ready Diff CLI (`profiler/cli.py`):** Compares JSON snapshots from the terminal with `--min-delta`, `--format json`, and `--fail-on-regression` exit codes (`code 2` on regression).
- **Unit Test Suite (`tests/test_diff_engine.py`, `tests/test_cli.py`, `pytest.ini`):** Automated, warning-free `pytest` suite verifying snapshot parsing, delta sorting, threshold filtering, report formatting, and CLI diff commands with configured `asyncio` loop scope.
- **GitHub Actions CI/CD (`.github/workflows/perf-check.yml`):** Automatically installs locked dependencies (`--only-binary :all:`), runs unit tests, and performs differential profiling checks on every push and pull request to `main`.
- **SonarCloud Code Quality Gate:** Automated static analysis integrated into CI with a passing Quality Gate and resolved reliability/security checks.
- **Docker Containerization (`Dockerfile`, `docker-compose.yml`, `.dockerignore`):** Secure, non-root containerized setup for running both the live APM dashboard and the target FastAPI app together using explicit file copies and pinned binary-only dependencies.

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
`pip install --only-binary :all: -r requirements.txt`

### 2. Start the Live APM Dashboard
`uvicorn dashboard.server:app --reload --port 8050`

Open **`http://127.0.0.1:8050`** in your browser to view live CPU/Memory charts, **Live Regression Alerts**, and folded stack hotspots.

### 3. Run the Mid-Project Benchmark & Audit Suite
`python benchmark_audit.py`

### 4. Run the Differential CLI (`tachyonpulse diff`)
Compare two JSON profiling snapshots (`samples/commit_a.json` vs `samples/commit_b.json`):

- **Table report:** `python -m profiler.cli diff samples/commit_a.json samples/commit_b.json`
- **JSON output:** `python -m profiler.cli diff samples/commit_a.json samples/commit_b.json --format json`
- **CI/CD mode (exits with code 2 on regression):** `python -m profiler.cli diff samples/commit_a.json samples/commit_b.json --fail-on-regression`

### 5. Run Unit Tests
Run the full warning-free test suite (configured via `pytest.ini`):
`python -m pytest -v`

---

## 🐳 Run with Docker

Make sure Docker Desktop is installed and running, then execute:

`docker compose up --build`

- **Live APM Dashboard:** `http://127.0.0.1:8050`
- **Target Workload App:** `http://127.0.0.1:8000`

*(The `Dockerfile` uses a non-root user (`appuser`), explicit directory copies instead of recursive `COPY . .`, and installs pinned dependencies with `--only-binary :all:`.)*

---

## 🗂️ Project Structure
```text
tachyon-pulse-profiler/
├── .github/workflows/
│   └── perf-check.yml             # GitHub Actions CI for pytest & diff check
├── target_app/app.py              # Chaos FastAPI workload simulator
├── profiler/
│   ├── sampler.py                 # External PID sampler engine
│   ├── cli.py                     # CLI attachment & differential diff tool
│   ├── stack_walker.py            # Async-aware folded stack reconstructor
│   ├── blocker_detector.py        # Event-loop blocker detector
│   └── diff_engine.py             # Differential regression analysis engine
├── dashboard/
│   ├── server.py                  # FastAPI + WebSocket (/ws/metrics) backend
│   └── index.html                 # Live APM UI, Regression Alerts & Flamegraph hotspots
├── samples/
│   ├── commit_a.json              # Baseline profiling snapshot
│   └── commit_b.json              # Current profiling snapshot
├── tests/
│   ├── test_diff_engine.py        # Unit tests for DifferentialAnalyzer
│   └── test_cli.py                # Unit tests for CLI diff commands
├── benchmark_audit.py             # Overhead (<2%) & 50ms blocker audit suite
├── Dockerfile                     # Secure non-root container image definition
├── docker-compose.yml             # Multi-service setup (dashboard + target app)
├── .dockerignore                  # Excludes venv, cache & git files from image
├── pytest.ini                     # Pytest & asyncio fixture loop scope configuration
└── requirements.txt               # Pinned project dependencies (pip freeze)