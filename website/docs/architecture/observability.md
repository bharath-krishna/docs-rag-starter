---
sidebar_position: 5
---

# Observability

## Metrics

Services expose Prometheus metrics at `/metrics`. Every service has dashboards for request rate, error rate and latency (p50, p95, p99).

## Logs

Structured JSON logs go to the central log store and are kept for 14 days. Always include `trace_id` and never log card numbers, tokens or passwords.

## Tracing

OpenTelemetry tracing is on for all services, sampled at 10% in production and 100% for errors.

## SLOs

| Service | Availability | Latency (p95) |
| --- | --- | --- |
| Gateway | 99.95% | 200 ms |
| Orders | 99.9% | 300 ms |
| Payments | 99.95% | 800 ms |
| Search | 99.9% | 150 ms |

Alerts fire on SLO burn rate, not on single errors.
