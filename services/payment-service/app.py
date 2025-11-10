import random
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor

FAIL_RATE = float(os.getenv("FAIL_RATE", "0.15"))

app = FastAPI(title="Payment Service")

#  OpenTelemetry setup
provider = TracerProvider()
processor = BatchSpanProcessor(
    OTLPSpanExporter(
        endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4318/v1/traces")
    )
)
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

FastAPIInstrumentor.instrument_app(app)

PAYMENT_REQUESTS = Counter(
    "payment_requests_total", "Total payment requests", ["status"]
)
PAYMENT_LATENCY = Histogram(
    "payment_latency_seconds", "Payment processing latency"
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/pay")
def pay(amount: float, currency: str = "EUR"):
    with PAYMENT_LATENCY.time():
        # Simulate random failures controlled by FAIL_RATE
        if random.random() < FAIL_RATE:
            PAYMENT_REQUESTS.labels("failed").inc()
            raise HTTPException(status_code=502, detail="Payment gateway error")

        PAYMENT_REQUESTS.labels("success").inc()
        return {"status": "PAID", "amount": amount, "currency": currency}
