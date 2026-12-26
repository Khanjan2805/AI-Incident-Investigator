# Technical Decisions

This document records decisions made so far. Preserve historical decisions when updating it; add dated or clearly labeled entries rather than silently replacing prior choices.

## Technologies used or selected

- **Python 3.13** is the target runtime for the Payment Demo Service, as requested.
- **FastAPI** provides the HTTP API and integrates request validation and generated API documentation.
- **Pydantic** models validate payment inputs. It is provided through FastAPI's dependency tree rather than declared separately.
- **Uvicorn** serves the ASGI application.
- Python standard-library logging, UUIDs, timestamps, locks, and in-memory collections support the demo without introducing a database or logging dependency.
- OpenTelemetry tracing is configured with the service-local SDK and FastAPI's native telemetry support; metrics/logs and remote export remain deferred.

## Dependencies installed

`payment-demo-service/requirements.txt` declares the direct requirements below. They were installed into the isolated `payment-demo-service/.venv` for runtime verification on 2026-12-15:

- FastAPI 0.168.1 (satisfies `fastapi>=0.115,<1.0`)
- Uvicorn 0.57.0 (satisfies `uvicorn>=0.30,<1.0`)

The same install resolved Pydantic 2.14.4 and `opentelemetry-api` 1.46.1, among FastAPI/Uvicorn transitive dependencies. The API package arrived transitively through the selected FastAPI version; the service has no OpenTelemetry instrumentation or exporter configured. The service-local environment uses Python 3.13.14. The pre-existing root `.venv` was not used or modified.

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
- Keeping persistence and telemetry export out of this first implementation keeps it small and easy to run; state resets on restart. FastAPI's resolved dependency set includes `opentelemetry-api` transitively, but the application does not instrument or export telemetry.
- Run from `payment-demo-service` with `python -m uvicorn app.main:app --reload`. The documented local URL is `http://127.0.0.1:8000`; API docs are at `/docs`.
- The service README recommends an isolated `.venv` inside the service folder. The existing project-root `.venv` configuration is not to be changed.
- No credentials, secrets, or API keys are required or recorded.

## Milestone 1 — OpenTelemetry SDK Foundation (2026-12-26)

- Declare `opentelemetry-api` and `opentelemetry-sdk` directly because the application now uses the stable tracing API and the SDK implementation to create, process, and export spans. Both requirements use compatible 1.x constraints: `>=1.30,<2.0`.
- `app.telemetry.resources.create_resource()` creates an SDK `Resource` with `service.name=payment-demo-service`, `service.version=1.0.0`, and `deployment.environment.name=development`.
- `app.telemetry.tracing` owns a single process-wide `TracerProvider`, configured with that Resource and a `BatchSpanProcessor` connected to `ConsoleSpanExporter`. The provider is registered globally and initialization is idempotent. Shutdown is safe to repeat; initialization after shutdown is rejected.
- Installed versions in `payment-demo-service/.venv` during this milestone: `opentelemetry-api` 1.46.2 and `opentelemetry-sdk` 1.46.2. Their transitive semantic conventions package is 0.67b2.
- The console exporter is temporary for local development and verification: it makes exported span fields visible without requiring an OTLP endpoint or Collector. No FastAPI instrumentation, telemetry pipeline, metrics, logs, or OTLP exporter is configured in this milestone.

## Milestone 2 — FastAPI Automatic OpenTelemetry Tracing (2026-12-26)

- FastAPI's native `telemetry` argument is used (installed FastAPI 0.168.1); no third-party FastAPI instrumentor is installed. The requirements minimum was raised from `fastapi>=0.115,<1.0` to `fastapi>=0.142,<1.0`, the requested compatibility floor for the native API. The installed FastAPI version was already compatible, so it was not upgraded.
- `app.telemetry.instrumentation.create_fastapi_telemetry_config()` initializes and supplies the existing TracerProvider, enables tracing and operation spans, disables metrics and logs, and sets `auto_configure=False` so FastAPI does not add another exporter.
- `app.main` passes this configuration through `FastAPI(telemetry=...)`. Its existing lifespan shuts down the configured provider in a `finally` block. Resource, provider, and ConsoleSpanExporter setup remain in their existing telemetry modules.
- Versions verified before integration: Python 3.13.14, FastAPI 0.168.1, `opentelemetry-api` 1.46.2, and `opentelemetry-sdk` 1.46.2. No dependency package was installed or upgraded in Milestone 2.
- Actual local HTTP requests returned 200 (`GET /health`), 201 (successful `POST /payments`), 500 (`scenario=http_500`), and 503 (`scenario=database_timeout`). Console output showed server spans named `GET /health` and `POST /payments`, and operation spans named `fastapi.dependencies`, `fastapi.endpoint`, and `fastapi.serialization`. Server spans included trace/span IDs, method, route, response status, and `service.name=payment-demo-service`.
- Error status behavior observed: 500 and 503 endpoint spans and their server spans had status `ERROR`; endpoint spans included the exception type, and server spans included `error.type` as the response status code. The 201 success server span remained `UNSET`.
- FastAPI HTTP tracing is implemented; manual payment-operation spans, OTel metrics/logs, OTLP/Collector export, telemetry ingestion, and AI investigation are not implemented.

## Milestone 3 — Manual OpenTelemetry Instrumentation (2026-12-26)

- The payment application reuses `get_tracer("payment-demo-service.payments")`; generic SDK and FastAPI telemetry modules remain unchanged. No new provider, exporter, dependency, or instrumentation package was added.
- `payment.process` wraps the `create_payment()` flow and records only the safe `payment.scenario` attribute plus `payment.outcome` after success. `payment.apply_scenario` wraps the scenario branch, including its async wait and failures, and records `payment.scenario`. `payment.create_transaction` and `payment.store_transaction` wrap only the corresponding successful operations.
- Context-manager span handling records exceptions and ERROR status automatically. No manual `record_exception()` call is made, avoiding duplicate exception events per span.
- No customer IDs, amounts, transaction IDs, credentials, or other payment data are added to custom span attributes. The existing HTTP telemetry may still include framework-provided request attributes; the manual spans add only the scenario and successful outcome fields specified above.
- Verified live trace IDs and parent IDs for a successful payment: trace `0x901bbb3dee11b19010fe775c05684c3b`; `POST /payments` server span `0xfe3b395069db7ef1` (root); `fastapi.endpoint` `0x328bba468161f4e2` (child of server); `payment.process` `0x4366f18121535f38` (child of endpoint); `payment.apply_scenario` `0xceddf5cc07ec9391`, `payment.create_transaction` `0xa927916a1a68f722`, and `payment.store_transaction` `0x32d0a6d1f33caf63` (children of process).
- The 250 ms latency request returned 201; its `payment.apply_scenario` span ran from `13:41:46.437168Z` to `13:41:46.700019Z` (about 263 ms), reflecting the async delay.
- For `http_500` and `database_timeout`, the process/scenario spans were ERROR and contained automatic exception events (`RuntimeError` and `DatabaseTimeoutError` respectively). No create-transaction or store-transaction spans appeared for either failed request.
- FastAPI automatic tracing and manual payment spans are verified. OTel metrics/logs, OTLP/Collector integration, generic telemetry ingestion, and AI incident analysis remain pending.
