# ⚡ TachyonPulse — Step-by-Step Project Progress Log

## 1. Core Architecture & Live Streaming Setup
* Built the backend using **FastAPI** (`dashboard/server.py`) integrated with `psutil`, `AsyncStackWalker` (`profiler/stack_walker.py`), and `DifferentialAnalyzer` (`profiler/diff_engine.py`).
* Implemented a real-time WebSocket endpoint (`/ws/metrics`) streaming **CPU usage (%)**, **Memory RSS (MB)**, **active threads**, `asyncio` task previews, and folded stack samples every **2 seconds**.
* Added the REST API endpoint (`/api/diff`) to inspect current stack snapshots against the captured baseline.

## 2. Advanced Live APM Dashboard UI (`dashboard/index.html`)
* **KPI Cards:** Displayed live CPU utilization, Memory RSS, active OS/worker threads, and a dynamic **Blocker Threshold Slider** (5 ms to 100 ms).
* **Live Telemetry Charts:** Integrated **Chart.js** to plot real-time CPU Utilization (%) and Memory RSS (MB) streams.
* **Interactive Flamegraph:** Added folded stack visualization for `asyncio` tasks with **hover tooltips**, **live search filtering**, and **click-to-zoom** drill-downs (with Reset Zoom).
* **Stream Controls:** Added **Pause / Resume** buttons to freeze live updates and inspect spikes.
* **Baseline & Regression Diffing:** Built browser-side `localStorage` **Save Baseline** & **Compare** functionality alongside server-side **Live Regression Alerts** (`ALL`, `REGRESSION`, `IMPROVEMENT` filters).
* **One-Click Exports:** Implemented export buttons for **JSON telemetry snapshots** and shareable **HTML performance reports**.
* **Live Anomaly & Event Log:** Added a terminal-style console logging WebSocket status, spikes, baseline actions, exports, and webhook alert results with timestamps.

## 3. Slack / Discord Webhook Alert Integration
* Created the `POST /api/test-alert` endpoint in `dashboard/server.py` using Pydantic validation (`WebhookAlertRequest`).
* Added the **Webhook Alert Integration** UI card in `dashboard/index.html` to paste a Slack/Discord webhook URL and send real-time test alerts.

## 4. Security & Accessibility Fixes (SonarCloud Compliance)
* **SSRF / API Traversal Fix (`dashboard/server.py`):** Secured `send_test_alert()` using `urllib.parse.urlparse()` with strict `https://` enforcement, embedded credential rejection, Discord path validation (`/api/webhooks/`), and an exact host allowlist (`hooks.slack.com`, `discord.com`, `discordapp.com`).
* **Accessibility Fix — WCAG2-A (`dashboard/index.html`):** Added proper `aria-label` attributes to all interactive inputs:
  * Blocker Threshold Slider (`thresholdSlider`)
  * Flamegraph Search Box (`hotspotSearch`)
  * Webhook URL Input (`webhookUrl`)
* **Result:** **SonarCloud Code Analysis** passed with **Quality Gate: Passed** (0 security and 0 accessibility issues).

## 5. Local Verification & Presentation Prep
* Verified the live dashboard running locally at `http://127.0.0.1:8000` (CPU ~0.8%, stable Memory RSS ~51.2 MB, 5 active threads, active flamegraph & event logs).
* Prepared concise **1-minute Marathi and English presentation scripts** covering all dashboard features and live demo flow.

## 6. Documentation & GitHub Deployment
* Created a comprehensive, GitHub-ready `README.md` covering features, project structure, quick-start setup, API endpoints, sample `/api/test-alert` payload, and security/accessibility compliance.
* Committed and pushed all updates (`dashboard/server.py`, `dashboard/index.html`, `README.md`) to the `main` branch on GitHub.
* Handled GitHub Actions CI (`perf-check.yml` / `test-and-diff`) queue delay by cancelling and re-running the workflow (with optional `ubuntu-24.04` fallback noted).
* Planned the `assets/` folder structure and Markdown image links to embed dashboard screenshots directly inside `README.md`.

## 📁 Project Structure

```text
TachyonPulse/
├── dashboard/
│   ├── server.py          # FastAPI backend, WebSocket telemetry & /api/test-alert
│   └── index.html         # Live APM Dashboard UI (Chart.js, Flamegraph, Alerts)
├── profiler/
│   ├── stack_walker.py    # AsyncStackWalker for thread & asyncio coroutine stacks
│   └── diff_engine.py     # DifferentialAnalyzer for baseline vs current comparison
├── README.md
└── requirements.txt

```

---

## 🚀 Quick Start

### 1. Clone & Install Dependencies

```bash
git clone [https://github.com/](https://github.com/)<your-username>/TachyonPulse.git
cd TachyonPulse
pip install fastapi uvicorn psutil pydantic

```

### 2. Run the Live APM Dashboard

```bash
uvicorn dashboard.server:app --reload

```

### 3. Open in Browser

Navigate to:

```text
[http://127.0.0.1:8000](http://127.0.0.1:8000)

```

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
| --- | --- | --- |
| `/` | `GET` | Serves the TachyonPulse Live APM Dashboard (`dashboard/index.html`). |
| `/ws/metrics` | `WebSocket` | Streams real-time CPU, Memory RSS, threads, stack samples, and diff reports every 2s. |
| `/api/diff` | `GET` | Returns the latest differential comparison against the captured baseline snapshot. |
| `/api/test-alert` | `POST` | Sends a validated test alert to a Slack or Discord webhook URL. |

### Sample `/api/test-alert` Payload

```json
{
  "webhook_url": "[https://discord.com/api/webhooks/YOUR_ID/YOUR_TOKEN](https://discord.com/api/webhooks/YOUR_ID/YOUR_TOKEN)",
  "message": "⚡ TachyonPulse Alert: Event-loop blocker exceeded threshold!"
}

```

---

## 🛡️ Security & Quality

* **SSRF Protection:** The `/api/test-alert` endpoint parses URLs using `urllib.parse.urlparse`, enforces `https://`, rejects embedded credentials, validates Discord webhook paths, and restricts outbound requests strictly to allowlisted hosts (`hooks.slack.com`, `discord.com`, `discordapp.com`).
* **Accessibility (WCAG2-A):** All interactive inputs (threshold slider, stack search, webhook URL input) include proper `aria-label` attributes.

---
<img width="1906" height="813" alt="image" src="https://github.com/user-attachments/assets/e94e42b6-f7cb-4cfe-b5cd-95fab211d9e1" />
<img width="1899" height="560" alt="image" src="https://github.com/user-attachments/assets/9b7b8b64-a27a-4373-ba38-6b43d7ad4a97" />
<img width="1907" height="951" alt="image" src="https://github.com/user-attachments/assets/78bca700-6506-488b-9f8c-0ebfec52571b" />


## 📄 License

This project is licensed under the **MIT License**.

```

```
