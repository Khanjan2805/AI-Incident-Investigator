"""Small in-memory payment API with controllable incident scenarios."""

from __future__ import annotations

import logging
import time
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from enum import Enum
from threading import Lock

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app.telemetry.instrumentation import create_fastapi_telemetry_config
from app.telemetry.tracing import get_tracer, shutdown_tracing


class Scenario(str, Enum):
    success = "success"
    latency = "latency"
    http_500 = "http_500"
    database_timeout = "database_timeout"


class PaymentRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    amount: float = Field(gt=0, le=1_000_000, description="Amount in the given currency")
    currency: str = Field(default="USD", min_length=3, max_length=3, pattern="^[A-Za-z]{3}$")
    customer_id: str = Field(min_length=1, max_length=100)
    scenario: Scenario = Scenario.success
    latency_ms: int = Field(default=1500, ge=0, le=10000)


class PaymentResponse(BaseModel):
    transaction_id: str
    amount: float
    currency: str
    customer_id: str
    status: str
    created_at: datetime


class Metrics:
    def __init__(self) -> None:
        self._lock = Lock()
        self.requests = 0
        self.errors = 0
        self.transactions = 0

    def record_request(self, status_code: int) -> None:
        with self._lock:
            self.requests += 1
            if status_code >= 500:
                self.errors += 1

    def record_transaction(self) -> None:
        with self._lock:
            self.transactions += 1

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return {
                "requests_total": self.requests,
                "server_errors_total": self.errors,
                "payments_processed_total": self.transactions,
            }


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S%z",
)
logger = logging.getLogger("payment_demo")
payment_tracer = get_tracer("payment-demo-service.payments")
metrics = Metrics()
transactions: list[PaymentResponse] = []
transactions_lock = Lock()


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("service_started service=payment-demo-service")
    try:
        yield
    finally:
        shutdown_tracing()
        logger.info("service_stopped service=payment-demo-service")


app = FastAPI(
    title="Payment Demo Service",
    description="In-memory payment API for exercising incident investigation scenarios.",
    version="1.0.0",
    lifespan=lifespan,
    telemetry=create_fastapi_telemetry_config(),
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    except DatabaseTimeoutError:
        # The registered exception handler turns this into HTTP 503 outside
        # this middleware's call_next boundary, so record the eventual status.
        status_code = 503
        raise
    except RuntimeError:
        # Simulated internal failures are translated to HTTP 500 by the handler.
        status_code = 500
        raise
    except Exception:
        logger.exception(
            "request_failed method=%s path=%s",
            request.method,
            request.url.path,
        )
        raise
    finally:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record_request(status_code)
        logger.info(
            "request_complete method=%s path=%s status_code=%d duration_ms=%.2f client=%s",
            request.method,
            request.url.path,
            status_code,
            duration_ms,
            request.client.host if request.client else "unknown",
        )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "payment-demo-service"}


async def apply_scenario(scenario: Scenario, latency_ms: int) -> None:
    with payment_tracer.start_as_current_span("payment.apply_scenario") as span:
        span.set_attribute("payment.scenario", scenario.value)
        if scenario is Scenario.latency:
            logger.warning("latency_spike_simulated delay_ms=%d", latency_ms)
            import asyncio

            await asyncio.sleep(latency_ms / 1000)
        elif scenario is Scenario.database_timeout:
            logger.error("database_timeout_simulated")
            raise DatabaseTimeoutError("Simulated database connection timeout")
        elif scenario is Scenario.http_500:
            logger.error("internal_error_simulated")
            raise RuntimeError("Simulated payment processing failure")


class DatabaseTimeoutError(Exception):
    """Raised when the demo simulates an unavailable database."""


@app.exception_handler(DatabaseTimeoutError)
async def handle_database_timeout(request: Request, exc: DatabaseTimeoutError) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": str(exc), "error": "database_timeout"},
    )


@app.exception_handler(RuntimeError)
async def handle_simulated_failure(request: Request, exc: RuntimeError) -> JSONResponse:
    if str(exc) == "Simulated payment processing failure":
        return JSONResponse(
            status_code=500,
            content={"detail": "Simulated internal server error", "error": "internal_error"},
        )
    logger.exception("unexpected_runtime_error path=%s", request.url.path, exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.post("/payments", response_model=PaymentResponse, status_code=201)
async def create_payment(payment: PaymentRequest) -> PaymentResponse:
    with payment_tracer.start_as_current_span("payment.process") as span:
        span.set_attribute("payment.scenario", payment.scenario.value)
        await apply_scenario(payment.scenario, payment.latency_ms)

        with payment_tracer.start_as_current_span("payment.create_transaction"):
            transaction = PaymentResponse(
                transaction_id=str(uuid.uuid4()),
                amount=payment.amount,
                currency=payment.currency.upper(),
                customer_id=payment.customer_id,
                status="succeeded",
                created_at=datetime.now(UTC),
            )

        with payment_tracer.start_as_current_span("payment.store_transaction"):
            with transactions_lock:
                transactions.insert(0, transaction)
                del transactions[100:]

        metrics.record_transaction()
        logger.info(
            "payment_processed transaction_id=%s customer_id=%s amount=%.2f currency=%s",
            transaction.transaction_id,
            transaction.customer_id,
            transaction.amount,
            transaction.currency,
        )
        span.set_attribute("payment.outcome", transaction.status)
        return transaction


@app.get("/payments", response_model=list[PaymentResponse])
async def list_payments(limit: int = Query(default=20, ge=1, le=100)) -> list[PaymentResponse]:
    with transactions_lock:
        return list(transactions[:limit])


@app.get("/metrics")
async def get_metrics() -> dict[str, int]:
    return metrics.snapshot()
