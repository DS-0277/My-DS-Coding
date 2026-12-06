# QA Checklist

## Step 3 execution status

Static and live Docker checks completed on 2026-12-05/06 local time. The live test used the local Docker Compose stack.

### 1. Structured logging and context

- [x] `GET /api/fast` and `GET /api/slow` are defined.
- [x] `GET /api/error` is defined for synthetic failures.
- [x] Logs are emitted as JSON through Pino.
- [x] Logs include timestamp, level, method, path, route, status code, duration, and correlation ID.
- [x] The error handler passes the error object to Pino so its stack trace is serialized.
- [x] Live terminal output inspected after Docker was available.

### 2. Metrics exposure and scrape health

- [x] `/metrics` is defined.
- [x] Request counter, duration histogram, and active-request gauge are defined.
- [x] Prometheus is configured to scrape the app every five seconds.
- [x] `/metrics` response inspected live.
- [x] Prometheus target confirmed `UP` through the Prometheus targets API and UI at `http://localhost:9090/targets`.

### 3. Alert trigger and synthetic incident

- [x] `HighErrorRate` alert is configured for more than 5% 5xx responses for one minute.
- [x] `HighP95Latency` alert is configured for p95 latency above 500ms for one minute.
- [x] Synthetic error script exists at `scripts/generate-errors.sh`.
- [x] Alert observed as `PENDING`.
- [x] Alert observed as `FIRING` after sustained error traffic and the one-minute evaluation window.

### 4. Browser and dashboard health

- [x] Health, metrics, Prometheus targets, and Prometheus alerts URLs are documented.
- [x] HTTP status codes and live Prometheus pages inspected.
- [ ] Grafana visualization is not included in this local stack; Prometheus alert pages are used instead.

## Commands to complete the pending checks

```sh
docker compose up --build -d
curl -i http://localhost:3000/api/fast
curl -i http://localhost:3000/api/slow
curl -i http://localhost:3000/api/error
curl http://localhost:3000/metrics
./scripts/generate-errors.sh
docker compose logs --follow app
```

Then open:

- http://localhost:9090/targets
- http://localhost:9090/alerts

Keep the alert page open for at least one minute after generating the error traffic so the `for: 1m` rule can move from `PENDING` to `FIRING`.

## Observed evidence

- `/api/fast` returned `200 OK` and included an `x-correlation-id` header.
- `/api/slow` returned `200 OK` after approximately 800ms.
- `/api/error` returned `500 Internal Server Error` and included an `x-correlation-id` header.
- Application logs were valid JSON and included normalized routes and correlation IDs.
- Error logs included the serialized error message and stack trace.
- `/metrics` exposed `HELP` and `TYPE` metadata, counters, histogram buckets, and the active-request gauge.
- Prometheus reported the application target as `up`.
- `HighErrorRate` was observed first as `pending` and later as `firing` while sustained synthetic errors continued.

The first short error burst returned to inactive before the one-minute window completed. The final sustained test kept errors flowing long enough to demonstrate the complete lifecycle.

## Video walkthrough script

### Step 1: Initial AI draft

> “I asked AI to create the first version of the application, organized messages, monitoring numbers, warning rules, and Docker setup.”

No terminal commands are needed for this step.

### Step 2: Audit and correction

> “I reviewed the AI-generated code for organized messages, request tracking, safe monitoring labels, correct slow-request measurement, and useful warnings.”

> “I found and corrected the risk of using full URLs in monitoring labels.”

No terminal commands are needed for this step.

### Step 3: QA verification

#### Start the services

```sh
cd monitoring-logging-alerting
docker compose up --build -d
```

#### Check 1: Organized messages

```sh
curl -i http://localhost:3000/api/fast
curl -i http://localhost:3000/api/error
docker compose logs --tail=30 app
```

Check for JSON messages, `correlationId`, status code, route, and error details.

#### Check 2: Monitoring numbers and connection

```sh
curl http://localhost:3000/metrics
```

Open `http://localhost:9090/targets` and check that the application target is `UP`.

#### Check 3: Warning test

```sh
for i in $(seq 1 90); do
  curl -s -o /dev/null http://localhost:3000/api/error
  sleep 1
done
```

Open `http://localhost:9090/alerts` and check the warning change from `PENDING` to `FIRING`.

#### Check 4: Browser and page health

Open:

```text
http://localhost:3000/health
http://localhost:3000/metrics
http://localhost:9090/targets
http://localhost:9090/alerts
```

Confirm that the pages load and the status codes are correct.

#### Stop after recording

```sh
docker compose down
```
