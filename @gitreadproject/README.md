# HSARN Command Center LITE (@gitreadproject)

This is a lightweight (< 100 MB), code-only version of the HSARN Tactical Command platform. It features an independent, self-contained web application and a lightweight FastAPI backend for telemetry and tactical tasking. dependencies like PyTorch, Neo4j, and large ML checkpoints have been removed for portability.

## Features
- **Independent Web App**: A stunning, premium vanilla HTML/JS single-page application.
- **Embedded TaskAgent**: Logic-based task generation simulating the AI fleet response.
- **Data Ingestion Mode**: Manually submit sensor hazards to observe real-time dynamic zone rendering.
- **Mission Control**: Live dashboard with radar and telemetry feeds.

## Quickstart

### 1. Setup Backend
Ensure you have Python 3.9+ installed.
```bash
cd @gitreadproject
pip install -r requirements.txt
python hsarn_api_lite.py
```
*The API will start on `http://127.0.0.1:8000`*

### 2. Launch Web App
You can serve the web app using any standard HTTP server. For example:
```bash
cd @gitreadproject
# Using Python's built-in HTTP server:
python -m http.server 3000
```
*Navigate to `http://localhost:3000` in your web browser.*

## Architecture
- `hsarn_api_lite.py`: The FastAPI server containing the mocked endpoints, in-memory graph, and simplified `TaskAgentLite`.
- `index.html` & `styles.css` & `main.js`: The unified, premium front-end application without relying on generic iframes or heavy npm dependencies.
