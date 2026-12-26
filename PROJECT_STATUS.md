# Project Status

## Project objective

Build an AI Incident Investigator that can investigate application incidents using observed telemetry. The first monitored target is a realistic simulated payment backend; support for other applications is a future product goal.

## Current phase

**Milestone 2: FastAPI Automatic OpenTelemetry Tracing — completed.** FastAPI's native telemetry integration was verified with real requests and ConsoleSpanExporter output. The standalone smoke test still passes. Manual payment-operation spans, OpenTelemetry metrics/logs, OTLP/Collector export, and investigator ingestion remain pending. No frontend has been started.

## Completed components

- Modular OpenTelemetry tracing setup under `payment-demo-service/app/telemetry/`, with Resource configuration, a global TracerProvider, BatchSpanProcessor, and ConsoleSpanExporter.
- `payment-demo-service/verify_telemetry.py`, a standalone smoke test that creates and flushes a trace span.
- FastAPI native HTTP tracing with FastAPI operation spans, using the existing TracerProvider and ConsoleSpanExporter.

- Existing root-level `test_ai.py`, which sends a sample incident prompt to a local Ollama endpoint.
- `payment-demo-service/`, a standalone FastAPI application with health, payment create/list, and basic metrics endpoints.
- Payment request validation and success, artificial latency, simulated HTTP 500, and simulated database timeout scenarios.
- In-memory transaction storage and timestamped application/request logging.
- Service README, dependency declaration, and local `.gitignore`.
- Root-level handoff documentation (this file, `TECHNICAL_DECISIONS.md`, and `CODEX_HANDOFF.md`).
- Frontend cleanup inspection completed; no frontend artifacts were found or removed.
- Payment Demo Service started under Python 3.13.14 and its health, payment, validation, latency, failure, and metrics behaviors were exercised over HTTP.

## Pending components

- Add manual spans for selected payment operations if needed for incident detail.
- Configure export to an OpenTelemetry Collector in a later milestone, then build generic telemetry ingestion and AI incident analysis.
- Consider OpenTelemetry metrics and logs in separate milestones.
- Implement and validate the investigator's telemetry ingestion and incident analysis workflow.

**Next milestone: OpenTelemetry OTLP/Collector integration.**

## Current working state

FastAPI HTTP and operation spans are exported to the console using the existing provider. Live checks returned `/health` 200, successful `/payments` 201, simulated `http_500` 500, and simulated database timeout 503. Failed endpoint and server spans were marked ERROR in observed console output. FastAPI instrumentation does not add manual payment spans. OpenTelemetry metrics/logs, OTLP/Collector export, generic telemetry ingestion, AI investigation, and frontend remain unimplemented. Transaction state and process-local metrics reset on restart.
