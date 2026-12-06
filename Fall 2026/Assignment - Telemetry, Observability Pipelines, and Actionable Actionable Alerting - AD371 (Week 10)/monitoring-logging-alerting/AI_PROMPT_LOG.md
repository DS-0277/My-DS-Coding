# AI Prompt Log

## Step 1: Initial prompt

The initial draft was generated from the assignment's SRE prompt, adapted to use Node.js, Express, Pino, `prom-client`, Prometheus, and Docker Compose.

The generated draft is intentionally treated as untrusted scaffolding. Step 2 will audit the implementation for structured logging, metric-label cardinality, histogram design, and symptom-based alerting.

## Exact adapted prompt

```text
Act as a senior Site Reliability Engineer and observability architect. Create a Node.js and Express web application instrumented with structured JSON logging, Prometheus metrics, and automated alerting.

The application must:
- Use Pino for JSON logs with timestamps, levels, methods, paths, statuses, correlation IDs, and error stack traces.
- Expose /metrics using prom-client.
- Record request count partitioned by method, route, and status code.
- Record request duration with a histogram and buckets suitable for p50, p95, and p99 analysis.
- Track active requests with a gauge.
- Provide /api/fast, /api/slow, and /api/error endpoints for testing.

Create Docker Compose configuration for the application and Prometheus. Prometheus must scrape the application every five seconds and evaluate a high-5xx-error-rate alert and a high-p95-latency alert. Include a README, a synthetic error-load script, and an AI prompt log.
```

## Step 2 audit findings

| Check | Result | Simple explanation |
| --- | --- | --- |
| Structured JSON instead of raw text | Passed | We want structured JSON. Each log is an organized record with fields such as time, level, page, status, and request ID. Plain text like `something went wrong` is harder to search and understand. |
| High-cardinality metric labels | Failed, then fixed | A label is a way to group monitoring numbers. If we use full URLs, every user ID or search value can create a new group. Too many groups use a lot of memory and make monitoring slow. We changed the code to use the simple route name, such as `/api/error`. |
| Histogram instead of average latency | Passed | We want a histogram. It groups response times into ranges, so we can see slow requests and calculate p95. An average can look normal even when some users have very slow requests. |
| Symptom-based instead of noise-based warnings | Passed, then improved | We want symptom-based warnings. Our warnings look for real user problems: too many failed requests or very slow requests. We do not warn about a brief, unrelated spike that may not affect users. |

## Step 2 result

The high-cardinality route-label issue was corrected before the monitoring stack is treated as ready for QA testing.
