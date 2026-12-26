"""Connect the shared tracing SDK to FastAPI's native telemetry support."""

from app.telemetry.tracing import initialize_tracing


def create_fastapi_telemetry_config() -> dict[str, object]:
    """Return FastAPI options using the existing provider for traces only."""
    provider = initialize_tracing()
    return {
        "tracer_provider": provider,
        "tracing": True,
        "metrics": False,
        "logs": False,
        "operation_spans": True,
        "auto_configure": False,
    }
