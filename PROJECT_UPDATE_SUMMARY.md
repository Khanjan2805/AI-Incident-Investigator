# Project Update Summary

Paste the section below into ChatGPT when asking for the next project update.

---

## Project: AI Incident Investigator

### Latest update — Milestone 1 (2026-12-26)

OpenTelemetry SDK foundation is now implemented on `feature/opentelemetry`. API and SDK are declared as direct dependencies (both installed at 1.46.2 in the service `.venv`). `app/telemetry/resources.py` defines the payment service Resource; `tracing.py` configures a process-wide TracerProvider with BatchSpanProcessor and ConsoleSpanExporter. `verify_telemetry.py` created and exported `telemetry.sdk.smoke_test` with expected resource attributes and `verification.status=passed`. The existing FastAPI app imported and started successfully. Payment application code remains unchanged.

The next milestone is FastAPI automatic instrumentation. Collector/OTLP export and AI investigation remain pending. Milestone commit `24ee128` was pushed successfully to `origin/feature/opentelemetry`.

### Goal

Build an AI incident investigation system that uses application telemetry to describe observed failures, suggest possible causes, and identify evidence needed next. The initial monitored application is a simulated payment backend. The SDK foundation is implemented; FastAPI instrumentation and the investigator workflow remain pending.

### Current repository structure

```text
AI-Incident-Investigator/
├── .gitignore
├── CODEX_HANDOFF.md
├── PROJECT_STATUS.md
├── PROJECT_UPDATE_SUMMARY.md
├── TECHNICAL_DECISIONS.md
├── test_ai.py
├── .venv/                         # Existing project-root virtual environment
└── payment-demo-service/
    ├── .gitignore
    ├── README.md
    ├── requirements.txt
    ├── .venv/                     # Service dependencies; ignored by Git
    └── app/
        ├── __init__.py
        └── main.py
```

### Implemented

- `payment-demo-service` is a FastAPI application served by Uvicorn, targeted at Python 3.13.
- `GET /health` reports service health.
- `POST /payments` accepts validated payment requests and supports `success`, `latency`, `http_500`, and `database_timeout` scenarios.
- `GET /payments` lists recent successful transactions; records are held in process memory and capped at 100.
- `GET /metrics` returns process-local request, server-error, and successful-payment counters.
- Console logs include request method, path, resulting status, duration, client address, and payment/scenario events.
- `test_ai.py` sends a static incident prompt to a local Ollama API (`http://localhost:11434/api/generate`) using model `qwen3:4b`. It is a standalone connectivity/example script, not yet connected to service telemetry.
- The service dependencies are declared in `payment-demo-service/requirements.txt` (`fastapi`, `uvicorn`). Pydantic comes through FastAPI's dependencies.
- Service README documents setup, endpoints, and failure scenarios. Root docs record status, decisions, and prior handoff details.

### Verification recorded in project docs

The payment service was exercised with local HTTP checks: health 200, successful payment 201, listing 200, latency scenario 201, simulated internal failure 500, simulated database timeout 503, invalid input 422, and metrics 200. Logs were checked to confirm the database timeout completion line reports 503. These were live integration checks; no formal test suite is present or recorded as run.

### Constraints and known gaps

- No OpenTelemetry instrumentation or exporter is configured. `opentelemetry-api` was noted as a transitive dependency, not as active instrumentation.
- There is no telemetry ingestion, incident correlation, or AI investigator workflow yet.
- There is no frontend.
- Payments and metrics are in-memory and reset on service restart; this is intentional for the demo stage.
- The payment service's simulated failures and current metrics are demo behavior, not production monitoring.
- The local Ollama endpoint/model must be available for `test_ai.py` to run successfully.

### Current Git state

At the time this summary was created, the working tree was clean and branch `main` tracked `origin/main`. Local virtual environments and Python cache files are ignored. Recheck Git before relying on this state in a later update.

### Suggested next project step

Add OpenTelemetry instrumentation to the payment service and establish a local telemetry path that the investigator can consume. Then implement an initial incident analysis workflow that uses observed spans, metrics, and logs, clearly separates observed facts from hypotheses, and asks for more evidence when needed. Keep the demo service behavior documented and add focused checks for the new telemetry and analysis flow.

### Instruction for the next ChatGPT session

First inspect the current repository and this summary because the code may have changed. Continue the AI Incident Investigator project from its actual current state. Prioritize the next unfinished milestone: OpenTelemetry instrumentation and the first telemetry-to-investigation workflow. Preserve the existing payment demo and its documented scenarios, avoid claiming a root cause without evidence, and update `PROJECT_STATUS.md`, `TECHNICAL_DECISIONS.md`, and `CODEX_HANDOFF.md` when implementation work is completed. Do not assume the status or Git state in this summary is still current.

---
