```markdown
# ⚡ TachyonPulse

**Zero-Overhead Production Async & Thread Profiler with Live APM Dashboard**

TachyonPulse is a lightweight, real-time performance profiler designed for Python **FastAPI** and **`asyncio`** applications. It captures live CPU, memory (RSS), thread, and coroutine stack samples over WebSockets—visualizing bottlenecks through an interactive flamegraph, automated baseline diffing, and Slack/Discord webhook alerts.

---

## ✨ Key Features

* **Real-Time WebSocket Telemetry (`/ws/metrics`):** Streams live CPU utilization (%), Memory RSS (MB), active OS/worker threads, and `asyncio` task previews every 2 seconds with near-zero overhead.
* **Interactive Flamegraph:** Visualize folded stack samples across async tasks and threads with **hover tooltips**, **live search filtering**, and **click-to-zoom** drill-downs.
* **Baseline Save & Regression Diffing:**
  * **Server-side live diffing** via `DifferentialAnalyzer` comparing the initial snapshot against current stack samples (`/api/diff`).
  * **In-browser session diffing** (`Save Baseline` & `Compare` via `localStorage`) with `ALL`, `REGRESSION`, and `IMPROVEMENT` filters.
* **Dynamic Blocker Threshold Slider:** Adjust event-loop blocker sensitivity on the fly (5 ms to 100 ms).
* **Pause / Resume Stream:** Freeze live charts and tables to inspect performance spikes without losing data.
* **One-Click Exports:** Download complete telemetry snapshots as **JSON** or shareable **HTML Performance Reports**.
* **Webhook Alert Integration (`/api/test-alert`):** Send real-time test alerts directly to **Slack** or **Discord** channels with strict SSRF protection (`urlparse` exact host allowlist).
* **Live Anomaly & Event Log:** Terminal-style console logging stream events, spikes, baseline comparisons, exports, and alert deliveries with timestamps.
* **Security & Accessibility Compliant:** Verified against **SonarCloud** (SSRF-safe webhook validation and **WCAG2-A** `aria-label` accessibility support).

---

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
