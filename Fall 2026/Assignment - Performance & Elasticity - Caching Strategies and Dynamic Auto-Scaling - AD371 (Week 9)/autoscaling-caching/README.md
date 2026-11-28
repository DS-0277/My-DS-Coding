# Autoscaling Caching

Initial Step 1 draft for the Performance & Elasticity assignment.

## Architecture

Clients and the load generator call the Kubernetes Service, which routes traffic to the
scalable application pods. Every pod shares the external Redis service. The application
checks Redis before running the simulated 500ms expensive operation.

```text
Client / Load Generator -> App Service -> App Pods (2-6) -> Redis Service
```

## Initial files

- `app/`: Node.js Express application and container image definition.
- `k8s/`: Redis, application, service, and HPA manifests.
- `load-test/`: synthetic traffic generator.
- `ai-prompts/`: prompt record for the initial AI draft.
- `qa/`: repeatable cache and Kubernetes QA runbooks.

## Planned verification

Step 2 audit results are recorded in `docs/audit.md`. The draft passed the shared-cache,
TTL, resource-request, and stabilization checks. A liveness probe was added, and the audit
records the Minikube image-loading requirement.

Before the autoscaling QA, the expensive operation was corrected to perform real bounded CPU
work in a worker thread, and the load generator was changed to use fresh IDs so CPU-based HPA
can react without blocking health checks.

Step 3 QA is prepared in `qa/cache-test.sh` and `qa/scale-test.md`. Live measurements are
recorded for the local cache test: approximately 539 ms for a miss, 13 ms for a hit, and
an active Redis TTL that decreased from 60 to 49 seconds. Kubernetes replica-scaling
measurements are recorded in `qa/scale-test.md`: the in-cluster load completed 243 requests
with 0 failures, HPA scaled from 2 to 6 replicas, and the deployment returned to 2 after
the cooldown and scale-down policy completed.
