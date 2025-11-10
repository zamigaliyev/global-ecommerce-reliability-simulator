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
