"""Initialize and manage the process-wide OpenTelemetry tracing SDK."""

from threading import Lock

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

from app.telemetry.resources import create_resource

_provider: TracerProvider | None = None
_provider_lock = Lock()
_shutdown = False


def initialize_tracing() -> TracerProvider:
    """Configure the global tracer provider once and return it.

    Repeated calls return the already configured provider. Initialization after
    shutdown is rejected because OpenTelemetry's global provider cannot safely
    be replaced after registration.
    """
    global _provider, _shutdown

    with _provider_lock:
        if _provider is not None:
            if _shutdown:
                raise RuntimeError("Tracing has already been shut down")
            return _provider

        provider = TracerProvider(resource=create_resource())
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(provider)
        _provider = provider
        return provider


def get_tracer(name: str = "payment-demo-service") -> trace.Tracer:
    """Return an API tracer, initializing the SDK if needed."""
    initialize_tracing()
    return trace.get_tracer(name)


def force_flush_tracing(timeout_millis: int = 30_000) -> bool:
    """Flush queued spans through the configured provider."""
    provider = initialize_tracing()
    return provider.force_flush(timeout_millis=timeout_millis)


def shutdown_tracing() -> None:
    """Flush and shut down the configured provider safely."""
    global _shutdown

    with _provider_lock:
        if _provider is None or _shutdown:
            return
        _provider.shutdown()
        _shutdown = True
