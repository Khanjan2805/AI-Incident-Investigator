# Project Status

## Project objective

Build an AI Incident Investigator that can investigate application incidents using observed telemetry. The first monitored target is a realistic simulated payment backend; OpenTelemetry integration is planned after the service is validated.

## Current phase

**Milestone 1: OpenTelemetry SDK Foundation — completed.** The standalone console smoke test exported a span with the expected service resource and verification attribute. The existing payment service flows were not changed. FastAPI automatic instrumentation and export to a Collector remain pending. Frontend cleanup is complete; no frontend has been started.

## Completed components

- Modular OpenTelemetry tracing setup under `payment-demo-service/app/telemetry/`, with Resource configuration, a global TracerProvider, BatchSpanProcessor, and ConsoleSpanExporter.
- `payment-demo-service/verify_telemetry.py`, a standalone smoke test that creates and flushes a trace span.

- Existing root-level `test_ai.py`, which sends a sample incident prompt to a local Ollama endpoint.
- `payment-demo-service/`, a standalone FastAPI application with health, payment create/list, and basic metrics endpoints.
- Payment request validation and success, artificial latency, simulated HTTP 500, and simulated database timeout scenarios.
- In-memory transaction storage and timestamped application/request logging.
- Service README, dependency declaration, and local `.gitignore`.
- Root-level handoff documentation (this file, `TECHNICAL_DECISIONS.md`, and `CODEX_HANDOFF.md`).
- Frontend cleanup inspection completed; no frontend artifacts were found or removed.
- Payment Demo Service started under Python 3.13.14 and its health, payment, validation, latency, failure, and metrics behaviors were exercised over HTTP.

## Pending components

- Add FastAPI automatic instrumentation and verify HTTP request spans.
- Configure export to an OpenTelemetry Collector in a later milestone, then connect telemetry to the AI Incident Investigator.
- Implement and validate the investigator's telemetry ingestion and incident analysis workflow.

## Current working state

The payment service remains validated for the flows exercised in earlier local end-to-end checks. The root `.venv` was preserved. A separate `payment-demo-service/.venv` contains the service dependencies and is ignored by Git. OpenTelemetry tracing is currently verified through the console smoke test only; it is not connected to FastAPI. FastAPI instrumentation, Collector export, investigator workflow, and frontend remain unimplemented. Transaction state and metrics are in-memory and reset on process restart.
