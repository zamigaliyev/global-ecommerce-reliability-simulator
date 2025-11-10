import os
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# OpenTelemetry imports
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor

BOOKING_URL = os.getenv("BOOKING_URL", "http://booking-service:8000")
PAYMENT_URL = os.getenv("PAYMENT_URL", "http://payment-service:8000")

app = FastAPI(title="API Gateway")

# OpenTelemetry setup
provider = TracerProvider()
processor = BatchSpanProcessor(
    OTLPSpanExporter(
        endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4318/v1/traces")
    )
)
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

FastAPIInstrumentor.instrument_app(app)
try:
    HTTPXClientInstrumentor().instrument()
except Exception:
    pass

REQUEST_COUNT = Counter(
    "api_gateway_requests_total", "Total API requests", ["endpoint", "method", "status"]
)
REQUEST_LATENCY = Histogram(
    "api_gateway_request_latency_seconds", "API Gateway request latency", ["endpoint"]
)

client = httpx.AsyncClient(timeout=5.0)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/book-and-pay")
async def book_and_pay(user_id: str, hotel_id: str, amount: float):
    endpoint = "/book-and-pay"
    with REQUEST_LATENCY.labels(endpoint).time():
        try:
            # 1. Create booking
            booking_resp = await client.post(
                f"{BOOKING_URL}/book",
                params={"user_id": user_id, "hotel_id": hotel_id},
            )
            booking_resp.raise_for_status()
            booking = booking_resp.json()

            # 2. Process payment
            payment_resp = await client.post(
                f"{PAYMENT_URL}/pay",
                params={"amount": amount, "currency": "EUR"},
            )
            payment_resp.raise_for_status()
            payment = payment_resp.json()

            REQUEST_COUNT.labels(endpoint, "POST", "200").inc()
            return {"booking": booking, "payment": payment}
        except httpx.HTTPError as exc:
            REQUEST_COUNT.labels(endpoint, "POST", "502").inc()
            raise HTTPException(status_code=502, detail=f"Downstream error: {exc}")
