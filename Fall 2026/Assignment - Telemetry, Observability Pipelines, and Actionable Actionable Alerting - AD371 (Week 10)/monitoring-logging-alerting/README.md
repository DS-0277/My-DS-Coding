# Monitoring, Logging, and Alerting

Initial Step 1 draft for the telemetry and observability assignment.

## Topology

```text
Client -> Express app -> JSON stdout logs
                  \-> /metrics -> Prometheus -> alert rules
```

## Start the local stack

```sh
docker compose up --build
```

Then open:

- Application: http://localhost:3000/health
- Metrics: http://localhost:3000/metrics
- Prometheus targets: http://localhost:9090/targets
- Prometheus alerts: http://localhost:9090/alerts

## Test endpoints

```sh
curl http://localhost:3000/api/fast
curl http://localhost:3000/api/slow
./scripts/generate-errors.sh
```

This repository is an initial AI-generated draft. The audit and corrections are documented in Step 2.

## QA checklist and video script

See [QA_CHECKLIST.md](QA_CHECKLIST.md) for the test results, terminal commands, and concise video walkthrough script.
