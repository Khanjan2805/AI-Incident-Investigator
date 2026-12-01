# Project Status

## Project objective

Build an AI Incident Investigator that can investigate application incidents using observed telemetry. The first monitored target is a realistic simulated payment backend; OpenTelemetry integration is planned after the service is validated.

## Current phase

**Phase 1 — Payment Demo Service implementation.** The service has been scaffolded. Runtime verification and the later OpenTelemetry integration remain pending.

## Completed components

- Existing root-level `test_ai.py`, which sends a sample incident prompt to a local Ollama endpoint.
- `payment-demo-service/`, a standalone FastAPI application with health, payment create/list, and basic metrics endpoints.
- Payment request validation and success, artificial latency, simulated HTTP 500, and simulated database timeout scenarios.
- In-memory transaction storage and timestamped application/request logging.
- Service README, dependency declaration, and local `.gitignore`.
- Root-level handoff documentation (this file, `TECHNICAL_DECISIONS.md`, and `CODEX_HANDOFF.md`).

## Pending components

- Create an isolated Python 3.13 environment for the payment service, install its declared dependencies, and verify startup and endpoint behavior.
- Integrate OpenTelemetry into the payment service and connect its telemetry to the AI Incident Investigator.
- Implement and validate the investigator's telemetry ingestion and incident analysis workflow.

## Current working state

The payment service code and documentation are present, but it has not been launched or tested. The root `.venv` predates the service and was not changed. The payment service declares its own dependencies in `payment-demo-service/requirements.txt`; no claim is made that those packages are installed. Transaction state and metrics are in-memory and reset on process restart. No OpenTelemetry integration exists yet. The current directory did not report as a Git repository when checked for this handoff.
