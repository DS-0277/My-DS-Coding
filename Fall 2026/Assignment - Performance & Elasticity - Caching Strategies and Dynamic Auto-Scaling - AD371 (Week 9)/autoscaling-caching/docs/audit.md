# Step 2: Scalability and Resilience Audit

## Checklist results

| Check | Result | Evidence |
|---|---|---|
| External shared cache | PASS | `app/server.js` uses the Redis client and `k8s/redis.yaml` provides a separate Redis Service. No process-local cache is used. |
| Cache expiration | PASS | `redis.set()` uses `EX: cacheTtlSeconds`; Kubernetes supplies a 60-second value. |
| CPU and memory requests/limits | PASS | `k8s/app.yaml` defines requests of `100m` CPU/`128Mi` memory and limits of `500m` CPU/`256Mi` memory. |
| HPA target and bounds | PASS | `k8s/hpa.yaml` targets 50% CPU with 2 minimum and 6 maximum replicas. |
| Scale-down stabilization | PASS | HPA uses a 60-second scale-down stabilization window and a 50% per-minute scale-down policy. |
| Health checks | CORRECTED | Added a liveness probe to complement the existing readiness probe. |

## Deployment caveat found

The application image is named `autoscaling-caching-app:local` and uses
`imagePullPolicy: IfNotPresent`. A local Minikube workflow must build the image inside
Minikube's container runtime or load it with `minikube image load`; otherwise pods cannot
start from the developer's local Docker image.

## Autoscaling correction before QA

The first draft used a 500ms timer to simulate expensive work. A timer increases response
latency but does not create sustained CPU utilization, so CPU-based HPA might not scale the
application. The operation now performs bounded CPU work for approximately 500ms in a worker
thread, so the main Node.js event loop remains responsive to health checks and forwarded
requests. The load generator uses fresh IDs so requests continue to exercise the expensive
path during the autoscaling demonstration.

During live QA, the original 500m CPU limit was too low for the CPU worker demonstration:
health probes timed out under load and restarted pods. The demo limit is now 1 CPU and the
probe timeout/failure settings allow health checks to survive short CPU bursts.

## Verification status

JavaScript syntax checks pass. Kubernetes client-side validation could not complete because
there is no active Kubernetes cluster/context in this environment. The command attempted was:

```sh
kubectl apply --dry-run=client -f k8s/
```

Live manifest validation and metrics-server behavior belong to Step 3, after Minikube is
started.
