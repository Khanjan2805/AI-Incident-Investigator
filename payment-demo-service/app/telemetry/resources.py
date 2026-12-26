"""Resource configuration for service telemetry."""

from opentelemetry.sdk.resources import Resource


def create_resource() -> Resource:
    """Return the identifying resource attributes for this service."""
    return Resource.create(
        {
            "service.name": "payment-demo-service",
            "service.version": "1.0.0",
            "deployment.environment.name": "development",
        }
    )
