# OpenTelemetry Learning Notes

## Core pieces

- **API vs SDK:** The API provides interfaces used by application code, such as tracers and spans. The SDK supplies the implementation that creates providers, processes spans, and exports them.
- **Resource:** A set of attributes that describes the entity producing telemetry. Here it identifies the payment service, its version, and the development environment.
- **TracerProvider:** The process-level SDK entry point that creates tracers and applies the configured resource and span processors.
- **BatchSpanProcessor:** Queues completed spans and exports them in batches, reducing export work on the request path.
- **ConsoleSpanExporter:** A development exporter that prints spans to standard output. It is useful for inspection but is not a production telemetry destination.
- **`force_flush()`:** Requests immediate export of queued spans. A batch processor may otherwise wait for its batch schedule, so the smoke test flushes before shutting down.

## Interview review

**Q: Why separate the API from the SDK?**

A: Instrumentation can depend on the API while an application chooses and configures an SDK implementation at startup.

**Q: What belongs in a Resource?**

A: Stable identity of the telemetry producer, such as service name, version, and deployment environment. Request-specific details belong on spans instead.

**Q: Why batch spans?**

A: Batching reduces synchronous export overhead and groups completed spans for more efficient delivery.

**Q: Why flush in a smoke test?**

A: The test exits quickly; flushing ensures queued spans are exported before process shutdown.

**Q: Is a console exporter suitable for production?**

A: Usually not. It is mainly useful during local development; production commonly exports to an operationally managed telemetry pipeline.

## FastAPI automatic tracing

- **FastAPI native OpenTelemetry support:** FastAPI can create HTTP request spans and operation spans using configuration passed to its `telemetry` constructor argument. This project uses that built-in support rather than a separate instrumentation package.
- **Automatic instrumentation:** FastAPI wraps its request lifecycle and records spans without adding tracing calls inside each route function.
- **`instrumentation.py`:** This adapter calls the shared `initialize_tracing()` function and returns the options FastAPI needs. It does not create another provider or exporter.
- **`main.py` connection:** The app passes the returned dictionary as `FastAPI(telemetry=...)`. FastAPI receives the existing TracerProvider and uses its configured BatchSpanProcessor and ConsoleSpanExporter.
- **HTTP server span vs operation spans:** A server span covers the whole HTTP request and carries method, route, response status, and timing. Child operation spans cover framework work such as dependency resolution, endpoint execution, and response serialization.
- **Request lifecycle:** FastAPI starts the server span, runs request parsing and dependencies, runs the endpoint, serializes the response, sets response attributes, then ends the span. Completed spans go to the provider's processor and are printed by the console exporter.
- **Why disable metrics and logs:** This milestone is limited to tracing; disabling them avoids configuring telemetry signals that are not part of the current scope.
- **Why disable `auto_configure`:** The app already supplies a provider with a ConsoleSpanExporter. Disabling automatic configuration avoids FastAPI adding another exporter.
- **Why manage shutdown:** The application created and supplied the provider, so its lifespan owns shutdown. A `finally` block calls `shutdown_tracing()` even if the application exits abnormally; provider shutdown flushes queued spans.

```text
Application startup
  -> main.py builds FastAPI telemetry options
  -> instrumentation.py reuses the existing TracerProvider
  -> FastAPI starts and receives HTTP requests
  -> server span wraps request; operation spans wrap framework work
  -> completed spans go through BatchSpanProcessor
  -> ConsoleSpanExporter prints spans
Application shutdown
  -> lifespan finally calls shutdown_tracing()
  -> provider flushes queued spans and shuts down
```

### Interview review

**Q: Why inject a TracerProvider into FastAPI?**

A: It makes FastAPI use the application's existing Resource, processor, and exporter instead of creating a second tracing pipeline.

**Q: What does `operation_spans=True` add?**

A: Child spans for work inside the request, such as dependency resolution, endpoint execution, and response serialization.

**Q: Why set `auto_configure=False`?**

A: The provider already has a ConsoleSpanExporter. Automatic exporter setup could add another exporter and duplicate output.

**Q: Why can a handled HTTP error still have an ERROR operation span?**

A: The endpoint raised an exception before FastAPI's exception handler converted it to an HTTP response. The endpoint span can record the exception even though the server span later records the handled response status.

**Q: Who should shut down an injected provider?**

A: The application or library that created and configured the provider. Here, the app lifespan shuts it down in `finally` so queued spans are flushed during exit.

## Manual payment instrumentation

- **Manual vs automatic instrumentation:** FastAPI automatically creates HTTP and framework operation spans. Manual instrumentation adds spans around selected application operations that the framework cannot name or explain on its own.
- **Why business-operation spans:** `payment.process` groups the payment flow, while scenario execution, transaction construction, and transaction storage each get a named child span. This lets an investigator see which part of a payment request took time or failed.
- **Nested spans:** When a span is active, a new span created with `start_as_current_span()` becomes its child. The trace ID is shared; the child records its parent's span ID. The endpoint span parents `payment.process`, which parents its three operation spans.
- **Exception recording:** If an exception escapes a span context manager, the OpenTelemetry API records an exception event and marks that span ERROR. Because the exception crosses both scenario and process contexts, both can record it. Do not manually record the same exception again inside those contexts.
- **Sensitive data:** Span attributes can be exported and retained. Do not add customer identifiers, transaction IDs, amounts, credentials, or other private data. The manual spans use only a scenario label and successful outcome.
- **Investigator evidence:** Traces now expose request and operation names, timing, hierarchy, response status, service identity, scenario, success outcome, and failure exception types. This is evidence for future analysis, not a complete investigator or a confirmed root cause by itself.

```text
POST /payments (SERVER)
  -> fastapi.endpoint
      -> payment.process [payment.scenario; payment.outcome on success]
          -> payment.apply_scenario [payment.scenario]
          -> payment.create_transaction [success path only]
          -> payment.store_transaction [success path only]

Exceptions in apply_scenario propagate through process; both spans record
the exception and ERROR status. Failed paths have no create/store spans.
```

### Interview review

**Q: Why add manual spans when FastAPI already traces requests?**

A: Automatic spans show framework work. Manual spans name application-specific operations so their time and failures can be distinguished.

**Q: How do you confirm parent-child relationships?**

A: Spans in one trace share a trace ID. A child span's `parent_id` equals its parent's span ID.

**Q: Why avoid customer and transaction identifiers on spans?**

A: Telemetry is exported and can be broadly accessible or retained. High-cardinality identifiers and private payment data increase privacy and security risk.

**Q: Why did the failed request have no transaction spans?**

A: The scenario operation raised before the code reached transaction construction and storage, so those spans were never created.

**Q: Why can both process and scenario spans contain an exception event?**

A: The exception escapes both active span contexts. Each context manager records the exception as it unwinds; the code does not add duplicate manual events.
