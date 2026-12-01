# Payment Demo Service

A small FastAPI payment backend for exercising incident investigation workflows. It stores successful simulated transactions in memory and provides controlled latency, HTTP 500, and database timeout scenarios. Data resets when the process restarts.

## Requirements

- Python 3.13
- pip

## Install and run

From the `payment-demo-service` directory, create and activate a virtual environment, install the dependencies, and start the API:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API is available at <http://127.0.0.1:8000>. Interactive API documentation is at <http://127.0.0.1:8000/docs>.

## API

### Health

```http
GET /health
```

Returns `200 OK` with the service health and name.

### Create a payment

```http
POST /payments
Content-Type: application/json
```

Example successful request:

```json
{
  "amount": 49.95,
  "currency": "USD",
  "customer_id": "customer-123"
}
```

Successful requests return `201 Created` and a transaction record. The `scenario` field defaults to `success`; `latency_ms` defaults to 1500 and is bounded from 0 to 10000.

### List recent payments

```http
GET /payments?limit=20
```

Returns up to 100 most recent successful transactions (default 20).

### Application metrics

```http
GET /metrics
```

Returns process-local request, server error, and successful payment counters.

## Failure and latency simulations

Set `scenario` in a `POST /payments` body. The request is validated before a scenario runs.

| Scenario | Example field | Behavior |
| --- | --- | --- |
| Successful request | `"scenario": "success"` | Stores and returns a transaction with HTTP 201 |
| Latency spike | `"scenario": "latency", "latency_ms": 5000` | Waits 5 seconds, then stores and returns a transaction |
| HTTP 500 | `"scenario": "http_500"` | Returns HTTP 500 with an `internal_error` response |
| Database timeout | `"scenario": "database_timeout"` | Returns HTTP 503 with a `database_timeout` response |

Example latency request:

```json
{
  "amount": 15.00,
  "customer_id": "customer-latency",
  "scenario": "latency",
  "latency_ms": 5000
}
```

Change the scenario to `http_500` or `database_timeout` to exercise those failures. Failures are logged and are not added to the transaction list. Invalid request data returns HTTP 422 with Pydantic validation details.

## Logging

The application writes timestamped INFO, WARNING, and ERROR records to the console. Each HTTP request log includes its method, path, status code, duration, and client address; payment and simulated failure events include relevant transaction or scenario details.
