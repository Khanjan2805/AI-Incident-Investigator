"""Standalone smoke test for the OpenTelemetry SDK configuration."""

from app.telemetry.tracing import (
    force_flush_tracing,
    get_tracer,
    initialize_tracing,
    shutdown_tracing,
)


def main() -> None:
    """Create and export one trace span, then stop the SDK cleanly."""
    initialize_tracing()
    tracer = get_tracer()
    try:
        with tracer.start_as_current_span("telemetry.sdk.smoke_test") as span:
            span.set_attribute("verification.status", "passed")
        if not force_flush_tracing():
            raise RuntimeError("OpenTelemetry span flush timed out")
    finally:
        shutdown_tracing()

    print("OpenTelemetry SDK smoke test completed successfully.")


if __name__ == "__main__":
    main()
