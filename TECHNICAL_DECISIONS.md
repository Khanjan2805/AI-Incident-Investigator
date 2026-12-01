# Technical Decisions

This document records decisions made so far. Preserve historical decisions when updating it; add dated or clearly labeled entries rather than silently replacing prior choices.

## Technologies used or selected

- **Python 3.13** is the target runtime for the Payment Demo Service, as requested.
- **FastAPI** provides the HTTP API and integrates request validation and generated API documentation.
- **Pydantic** models validate payment inputs. It is provided through FastAPI's dependency tree rather than declared separately.
- **Uvicorn** serves the ASGI application.
- Python standard-library logging, UUIDs, timestamps, locks, and in-memory collections support the demo without introducing a database or logging dependency.
- **OpenTelemetry is deferred** until the payment service is runnable and verified.

## Dependencies installed

No service dependencies have been confirmed as installed. `payment-demo-service/requirements.txt` declares:

- `fastapi>=0.115,<1.0`
- `uvicorn>=0.30,<1.0`

Pydantic is brought in by FastAPI. The root `.venv` has Python 3.13.14 metadata and pip 26.1.2, but it is an existing environment and has not been used or modified for the service. A Python executable invocation against it failed in the earlier inspection, so its usable runtime and installed application packages were not verified.

## Architecture decisions

- Keep the payment demo separate under `payment-demo-service/` with an `app` Python package.
- Keep this first backend intentionally small and self-contained; successful payments are held in process memory, capped at the latest 100 records.
- Use `POST /payments` body field `scenario` to choose `success`, `latency`, `http_500`, or `database_timeout`. Latency is controlled by `latency_ms` and limited to 0–10,000 ms.
- Represent the simulated database timeout as HTTP 503 Service Unavailable and the internal failure as HTTP 500. Input validation failures use FastAPI/Pydantic's HTTP 422 behavior.
- Expose basic process-local counters through `GET /metrics`; these are demo metrics, not an OpenTelemetry exporter.
- Log request method, path, status, duration, client address, and relevant payment/scenario events with timestamps and severity levels.

## Reasons and configuration details

- FastAPI and Pydantic provide a quick, typed API with request validation and interactive docs while keeping implementation overhead low.
- Uvicorn is the ASGI server used by the documented launch command.
- Avoiding a database and extra observability packages keeps this first implementation easy to run; state resets on restart.
- Run from `payment-demo-service` with `python -m uvicorn app.main:app --reload`. The documented local URL is `http://127.0.0.1:8000`; API docs are at `/docs`.
- The service README recommends an isolated `.venv` inside the service folder. The existing project-root `.venv` configuration is not to be changed.
- No credentials, secrets, or API keys are required or recorded.
