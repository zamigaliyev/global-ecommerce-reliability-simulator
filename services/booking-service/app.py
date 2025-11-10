import random
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from db import SessionLocal, init_db
from models import Booking

# OpenTelemetry imports
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace.export import BatchSpanProcessor
import os

app = FastAPI(title="Booking Service")

# OpenTelemetry setup (only FastAPI, no HTTPX here)
provider = TracerProvider()
processor = BatchSpanProcessor(
    OTLPSpanExporter(
        endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4318/v1/traces")
    )
)
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

FastAPIInstrumentor.instrument_app(app)

# Prometheus metrics
REQUEST_COUNT = Counter(
    "booking_requests_total", "Total booking requests", ["endpoint", "method", "status"]
)
REQUEST_LATENCY = Histogram(
    "booking_request_latency_seconds", "Latency of booking requests", ["endpoint"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.post("/book")
def create_booking(user_id: str, hotel_id: str, db: Session = Depends(get_db)):
    with REQUEST_LATENCY.labels("/book").time():
        # Simulate occasional slowness
        if random.random() < 0.1:
            import time
            time.sleep(2)

        booking = Booking(user_id=user_id, hotel_id=hotel_id, status="CONFIRMED")
        db.add(booking)
        db.commit()
        db.refresh(booking)
        REQUEST_COUNT.labels("/book", "POST", "200").inc()
        return {"id": booking.id, "status": booking.status}

@app.get("/bookings/{booking_id}")
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        REQUEST_COUNT.labels("/bookings/{id}", "GET", "404").inc()
        raise HTTPException(status_code=404, detail="Booking not found")
    REQUEST_COUNT.labels("/bookings/{id}", "GET", "200").inc()
    return {
        "id": booking.id,
        "user_id": booking.user_id,
        "hotel_id": booking.hotel_id,
        "status": booking.status,
    }
