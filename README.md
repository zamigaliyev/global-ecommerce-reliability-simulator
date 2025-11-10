# 🌍 Global E-Commerce Reliability Simulator

A microservices-based observability sandbox for learning and demonstrating **Site Reliability Engineering (SRE)** practices such as metrics collection, monitoring, and alerting using **Prometheus**, **Grafana**, and **OpenTelemetry**.

This simulator mimics a real e-commerce booking flow (Booking + Payment) and provides built-in reliability metrics and dashboards to monitor latency, error rate, and availability.

---

## 🧩 Architecture Overview

```text
                   +----------------------+
                   |   API Gateway (8000) |
                   +----------+-----------+
                              |
                              v
          +---------------------------+        +--------------------------+
          |  Booking Service (8001)   | <----> |  Payment Service (8002)  |
          +---------------------------+        +--------------------------+

                     | Metrics exposed via /metrics
                     v
            +----------------------------------+
            |        Prometheus (9090)         |
            +----------------------------------+
                     |
                     v
            +----------------------------------+
            |         Grafana (3000)           |
            +----------------------------------+


⚙️ Tech Stack
Component	Purpose
FastAPI	Web framework for microservices
Prometheus	Metrics collection and alerting
Grafana	Visualization and dashboards
PostgreSQL	Simulated backend database
OpenTelemetry	Distributed tracing and instrumentation
Docker Compose	Service orchestration
📦 Microservices
🏠 API Gateway (/services/api-gateway)

Entry point for all user requests

Exposes /book-and-pay endpoint

Records metrics:

api_gateway_requests_total

api_gateway_request_latency_seconds

Exports Prometheus metrics via /metrics

🏨 Booking Service (/services/booking-service)

Handles booking logic and persistence

Exports custom Prometheus metrics

Includes OpenTelemetry instrumentation for distributed traces

💳 Payment Service (/services/payment-service)

Simulates payment transactions with a configurable failure rate

Controlled via environment variable:

FAIL_RATE=0.15  # 15% of payments will randomly fail


Exposes:

/health

/metrics

📊 Observability Setup
🧭 Prometheus Configuration

File: /prometheus.yml

scrape_configs:
  - job_name: "api-gateway"
    static_configs:
      - targets: ["api-gateway:8000"]

  - job_name: "booking-service"
    static_configs:
      - targets: ["booking-service:8001"]

  - job_name: "payment-service"
    static_configs:
      - targets: ["payment-service:8002"]

🔔 Alerting Rules

File: /alert.rules.yml

groups:
  - name: api-gateway-alerts
    rules:
      - alert: HighErrorRateBookAndPay
        expr: (1 - (sum(rate(api_gateway_requests_total{endpoint="/book-and-pay",status="200"}[5m])) /
                    sum(rate(api_gateway_requests_total{endpoint="/book-and-pay"}[5m])))) > 0.05
        for: 10m
        labels:
          severity: page
        annotations:
          summary: High error rate on /book-and-pay
          description: More than 5% of requests are failing in the last 10 minutes.

📈 Grafana Dashboards

1️⃣ Book & Pay Success Rate (Availability SLI)

sum(rate(api_gateway_requests_total{endpoint="/book-and-pay",status="200"}[5m])) /
sum(rate(api_gateway_requests_total{endpoint="/book-and-pay"}[5m])) * 100


2️⃣ Error Rate (%)

(1 - (
  sum(rate(api_gateway_requests_total{endpoint="/book-and-pay",status="200"}[5m])) /
  sum(rate(api_gateway_requests_total{endpoint="/book-and-pay"}[5m]))
)) * 100


3️⃣ p95 Latency

histogram_quantile(0.95,
  sum by (le) (rate(api_gateway_request_latency_seconds_bucket{endpoint="/book-and-pay"}[5m]))
)


4️⃣ Request Throughput

sum(rate(api_gateway_requests_total{endpoint="/book-and-pay"}[5m]))

🚀 Running Locally
1️⃣ Clone the Repository
git clone https://github.com/<yourusername>/global-ecommerce-reliability-simulator.git
cd global-ecommerce-reliability-simulator

2️⃣ Build and Start the Stack
docker-compose up --build -d

3️⃣ Check Running Containers
docker-compose ps


Expected:

NAME                  STATUS              PORTS
api-gateway           Up                  0.0.0.0:8000->8000/tcp
booking-service       Up                  0.0.0.0:8001->8001/tcp
payment-service       Up                  0.0.0.0:8002->8002/tcp
prometheus            Up                  0.0.0.0:9090->9090/tcp
grafana               Up                  0.0.0.0:3000->3000/tcp

🧪 Testing the System
Simulate requests:
for i in {1..30}; do
  curl -s -X POST "http://localhost:8000/book-and-pay?user_id=u1&hotel_id=h1&amount=100" > /dev/null
done

Verify metrics:
curl http://localhost:8000/metrics

🖥️ Access URLs
Service	URL
API Gateway	http://localhost:8000/health

Booking Service	http://localhost:8001/health

Payment Service	http://localhost:8002/health

Prometheus	http://localhost:9090

Grafana	http://localhost:3000
📡 Next Steps

🔔 Integrate Alertmanager — send alerts to Slack or email when error rate > 5%.

📜 Add Loki & Promtail — for centralized log aggregation.

📈 Export Dashboards — as JSON templates for reproducible monitoring.

☁️ Deploy on Kubernetes (EKS) — use manifests under /k8s for cloud-native setup.

👨‍💻 Author

Zamig Aliyev
DevOps / SRE Engineer • LinkedIn

Building modern observability stacks and reliability systems.

🪪 License

MIT License © 2025 Zamig Aliyev