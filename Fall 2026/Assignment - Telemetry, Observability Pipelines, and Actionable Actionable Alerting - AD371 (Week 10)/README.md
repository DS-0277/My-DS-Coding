# Assignment - Telemetry, Observability Pipelines, and Actionable Actionable Alerting - AD371 (Week 10)

*1. Objective & Overview:*

In production architectures, you cannot fix what you cannot see. Unstructured console dumps like `console.log("here")` or `print("error occurred")` are useless in distributed environments. Professional observability requires:

1. **Structured, Correlated Logging:** JSON logs containing timestamps, standard log levels (INFO, WARN, ERROR), request IDs, and error stack traces.
2. **Standardized Metrics Instrumentation:** Exposing operational metrics (such as the Four Golden Signals or RED method: Rate, Errors, Duration) via a scraper endpoint like `/metrics` for systems such as Prometheus.
3. **Automated Alerting & Thresholds:** Proactive notifications triggered when operational thresholds or error budgets are breached.

When developers use AI to generate observability code, LLMs frequently introduce critical anti-patterns:

- Generating raw, unstructured text strings rather than structured JSON log payloads.
- Hardcoding user IDs or high-cardinality timestamps as Prometheus metric labels (which can crash the Prometheus time-series database).
- Creating noisy, non-actionable alert rules that fire on momentary CPU blips rather than real user-impacting symptom failures.

In this assignment, you will:

1. Instrument a web application with structured JSON logging and request correlation IDs.
2. Expose key application metrics (Request Rate, Error Rate, and Request Latency) using a client library (e.g., `prom-client` in Node.js, `prometheus_client` in Python, or Go Prometheus client).
3. Configure Prometheus and Grafana (or Alertmanager/Webhook) to scrape metrics, visualize dashboards, and trigger an automated alert.
4. Use an AI tool to generate the initial telemetry scaffolding and alerting rules.
5. Audit and verify the AI-generated telemetry against observability standards.
6. Execute a structured Web Project QA test suite with synthetic error injection to trigger alerts live.
7. Submit your GitHub repository, live URL (if applicable), AI prompt log, and a video walkthrough demonstrating functionality and testing.

*2. Source Files:*

The source files for this assignment are stored in the [`monitoring-logging-alerting`](./monitoring-logging-alerting) folder.

*3. YouTube Link:*

The explanation is provided via the [YouTube video](https://youtu.be/I1Jwh2eHva4).
