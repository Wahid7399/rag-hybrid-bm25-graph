# Observability & Site Reliability Engineering (SRE)

## The Three Pillars of Observability
1. **Metrics**: Numeric time-series measurements (e.g., HTTP request latency p99, CPU usage, error rate) collected by **Prometheus** and visualized in **Grafana**.
2. **Logs**: Structured JSON event records emitted by applications and aggregated in Loki or Elasticsearch.
3. **Distributed Traces**: End-to-end request timelines across microservices, capturing spans and parent-child causality to pinpoint bottlenecks.

## OpenTelemetry (OTel)
**OpenTelemetry** is the CNCF standard for vendor-neutral instrumentation. Applications use OTel SDKs to emit metrics, logs, and traces in OTLP format to an OpenTelemetry Collector, which batches, filters, and exports telemetry to Prometheus, Jaeger, or Tempo.

## SLOs, SLIs, and Error Budgets
- **SLI (Service Level Indicator)**: A quantitative measure of service behavior, such as successful HTTP requests divided by total requests (availability) or p95 latency < 200ms.
- **SLO (Service Level Objective)**: The target reliability threshold over a rolling window (e.g., 99.9% availability over 30 days).
- **Error Budget**: `100% - SLO` (e.g., 0.1% or ~43.2 minutes of allowable downtime per month). When the error budget is exhausted, feature releases are frozen in favor of reliability work.
