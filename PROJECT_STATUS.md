# Project Status

## Project objective

Build an AI Incident Investigator that can investigate application incidents using observed telemetry. The first monitored target is a realistic simulated payment backend; OpenTelemetry integration is planned after the service is validated.

## Current phase

**Payment Demo Service — tested flows working.** Local end-to-end checks passed for health, successful payment, listing, latency, HTTP 500, database-timeout, validation, metrics, and matching request log statuses. Frontend cleanup is complete; no frontend has been started. OpenTelemetry integration remains pending.

## Completed components

- Existing root-level `test_ai.py`, which sends a sample incident prompt to a local Ollama endpoint.
- `payment-demo-service/`, a standalone FastAPI application with health, payment create/list, and basic metrics endpoints.
- Payment request validation and success, artificial latency, simulated HTTP 500, and simulated database timeout scenarios.
- In-memory transaction storage and timestamped application/request logging.
- Service README, dependency declaration, and local `.gitignore`.
- Root-level handoff documentation (this file, `TECHNICAL_DECISIONS.md`, and `CODEX_HANDOFF.md`).
- Frontend cleanup inspection completed; no frontend artifacts were found or removed.
- Payment Demo Service started under Python 3.13.14 and its health, payment, validation, latency, failure, and metrics behaviors were exercised over HTTP.

## Pending components

- Integrate OpenTelemetry into the payment service and connect its telemetry to the AI Incident Investigator.
- Implement and validate the investigator's telemetry ingestion and incident analysis workflow.

## Current working state

The payment service is working for the flows exercised in local end-to-end checks: tested endpoints and scenarios returned their expected HTTP statuses, successful and latency-scenario payments were listed, failure scenarios did not create transactions, and the database-timeout completion log now reports 503 to match its response. The root `.venv` was preserved. A separate `payment-demo-service/.venv` contains the service dependencies and is ignored by Git. Documentation and application changes remain uncommitted; nothing has been pushed. No OpenTelemetry instrumentation or frontend implementation exists. Transaction state and metrics are in-memory and reset on process restart.
