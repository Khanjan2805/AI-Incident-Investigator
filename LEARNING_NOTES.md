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
