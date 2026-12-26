# Project Update Summary

Paste the section below into ChatGPT when asking for the next project update.

---

## Project: AI Incident Investigator

### Latest update — Milestone 3 (2026-12-26)

Manual payment instrumentation was added in `payment-demo-service/app/main.py` using the existing tracer `payment-demo-service.payments`: `payment.process`, `payment.apply_scenario`, `payment.create_transaction`, and `payment.store_transaction`. Real HTTP checks returned health 200, success 201, latency 201, simulated internal failure 500, and database timeout 503. Console output confirmed shared trace IDs and parent IDs for the successful hierarchy. Failure traces showed automatic exception events and ERROR status on process/scenario spans; transaction spans were absent. The configured 250 ms latency span measured about 263 ms.

The custom spans add only the scenario and successful outcome attributes. Manual payment spans are now implemented and verified. OTLP/Collector export, OpenTelemetry metrics/logs, generic telemetry ingestion, AI investigation, and frontend remain pending. The next milestone is OTLP/Collector integration. Support for applications beyond this payment demo is a future product goal.

### Latest update — Milestone 2 (2026-12-26)

FastAPI native tracing is implemented and verified on `feature/opentelemetry`. The installed FastAPI version is 0.168.1; the requirements floor moved from 0.115 to 0.142 without upgrading installed packages. FastAPI receives the existing TracerProvider through `telemetry`, with tracing and operation spans on, metrics/logs off, and auto-configure off. Real HTTP checks returned health 200, payment success 201, simulated HTTP error 500, and database timeout 503. Console spans showed routes, IDs, status codes, service Resource, and ERROR status for the two simulated failures. Provider shutdown is attached to FastAPI lifespan cleanup.

Manual payment spans, OTel metrics/logs, OTLP/Collector export, generic telemetry ingestion, AI investigation, and frontend remain pending. The next milestone is OpenTelemetry OTLP/Collector integration. Supporting other applications is a future product goal; current implementation covers the payment demo.

### Previous update — Milestone 1 (2026-12-26)

OpenTelemetry SDK foundation is now implemented on `feature/opentelemetry`. API and SDK are declared as direct dependencies (both installed at 1.46.2 in the service `.venv`). `app/telemetry/resources.py` defines the payment service Resource; `tracing.py` configures a process-wide TracerProvider with BatchSpanProcessor and ConsoleSpanExporter. `verify_telemetry.py` created and exported `telemetry.sdk.smoke_test` with expected resource attributes and `verification.status=passed`. The existing FastAPI app imported and started successfully. Payment application code remains unchanged.

Milestone 1 commit `24ee128` was pushed to `origin/feature/opentelemetry`; Milestone 2 is the current implementation update.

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
- The service dependencies are declared in `payment-demo-service/requirements.txt` (`fastapi>=0.142,<1.0`, `uvicorn`, `opentelemetry-api`, `opentelemetry-sdk`). Pydantic comes through FastAPI's dependencies.
- Native FastAPI HTTP and operation tracing use the existing service TracerProvider and console exporter. The installed versions are FastAPI 0.168.1 and OpenTelemetry API/SDK 1.46.2.
- Service README documents setup, endpoints, and failure scenarios. Root docs record status, decisions, and prior handoff details.

### Verification recorded in project docs

The payment service was exercised with local HTTP checks: health 200, successful payment 201, listing 200, latency scenario 201, simulated internal failure 500, simulated database timeout 503, invalid input 422, and metrics 200. Logs were checked to confirm the database timeout completion line reports 503. These were live integration checks; no formal test suite is present or recorded as run.

### Constraints and known gaps

- FastAPI HTTP tracing and the four manual payment spans are implemented and verified through console span output. OpenTelemetry metrics/logs, OTLP/Collector export, generic telemetry ingestion, and AI investigation are still pending.
- There is no telemetry ingestion, incident correlation, or AI investigator workflow yet.
- There is no frontend.
- Payments and metrics are in-memory and reset on service restart; this is intentional for the demo stage.
- The payment service's simulated failures and current metrics are demo behavior, not production monitoring.
- The local Ollama endpoint/model must be available for `test_ai.py` to run successfully.

### Current Git state

Milestone 3 changes are on `feature/opentelemetry`; the milestone commit and push are pending. Local virtual environments and Python cache files are ignored. Recheck Git before relying on this state in a later update.

### Suggested next project step

Milestone 3: OpenTelemetry OTLP/Collector integration. Manual payment-operation spans, OpenTelemetry metrics/logs, and generic telemetry ingestion remain separately scoped pending work.

### Instruction for the next ChatGPT session

First inspect the current repository and this summary because the code may have changed. Continue on `feature/opentelemetry` from its actual current state. The next milestone is OpenTelemetry OTLP/Collector integration; then scope generic telemetry ingestion and the investigator workflow. Preserve the payment demo and avoid claiming a root cause without evidence. Do not assume this summary's Git state is still current.

---
