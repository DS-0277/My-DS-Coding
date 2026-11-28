# Video Walkthrough Commands

Run these sections in order during the presentation. The first section demonstrates Redis
cache behavior. The second section demonstrates Kubernetes autoscaling.

## Block 1: Cache miss, cache hit, and Redis TTL

Run this block from the project directory. It starts the local Docker Compose app and Redis,
uses a fresh ID, sends the same request twice, verifies the Redis key, and then stops the
local services.

```sh
cd /Users/sendara/Desktop/autoscaling-caching
docker compose up --build -d
sleep 5
TEST_ID="video-qa-$(date +%s)"
URL="http://localhost:3000/api/data/$TEST_ID"
KEY="data:$TEST_ID"
echo "Testing $URL"
curl -sS -D - -o /dev/null -w '\nHTTP status: %{http_code}\nTotal time: %{time_total}s\n' "$URL"
curl -sS -D - -o /dev/null -w '\nHTTP status: %{http_code}\nTotal time: %{time_total}s\n' "$URL"
docker compose exec redis redis-cli EXISTS "$KEY"
docker compose exec redis redis-cli TTL "$KEY"
sleep 5
docker compose exec redis redis-cli TTL "$KEY"
docker compose down
```

Expected result:

```text
First request: X-Cache: MISS, approximately 500 ms
Second request: X-Cache: HIT, substantially faster
HTTP status: 200 for both requests
Redis EXISTS: (integer) 1
Redis TTL: approximately 60, then a smaller number
```

Say:

> “The first request is a cache miss, so the application performs the expensive operation.
> The second request is a cache hit, so Redis returns the saved result much faster. The TTL
> confirms that the cached value will expire.”

## Block 2: Kubernetes scale-up and scale-down

This block assumes Docker Desktop Kubernetes is enabled, Metrics Server is installed, and
`kubectl top nodes` already returns CPU values. It applies the project manifests, starts an
in-cluster load generator, prints HPA and pod status during the load, then waits for the
configured stabilization and scale-down policy.

```sh
cd /Users/sendara/Desktop/autoscaling-caching
kubectl get nodes
kubectl top nodes
docker build -t autoscaling-caching-app:local ./app
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/hpa.yaml
kubectl rollout status deployment/redis
kubectl rollout status deployment/autoscaling-caching-app
echo "BASELINE"
kubectl get hpa
kubectl get pods
kubectl delete pod autoscaling-loadgen --ignore-not-found >/dev/null 2>&1 || true
kubectl delete pod autoscaling-loadgen --ignore-not-found >/dev/null 2>&1 || true
kubectl run autoscaling-loadgen --restart=Never --image=node:22-alpine --env=TARGET_URL=http://autoscaling-caching-app:3000 --command -- node --input-type=module -e "const target=process.env.TARGET_URL; const end=Date.now()+60000; let completed=0; let failures=0; async function worker(){while(Date.now()<end){try{const id='video-'+Date.now()+'-'+Math.random().toString(36).slice(2); const response=await fetch(target+'/api/data/'+id); if(response.ok) completed++; else failures++;}catch{failures++;}}} await Promise.all(Array.from({length:8},worker)); console.log(JSON.stringify({completed,failures},null,2));" >/tmp/video-autoscaling-load.log 2>&1
for i in $(seq 1 6); do
  echo "CHECK $i"
  date
  kubectl get hpa
  kubectl get pods --no-headers
  kubectl top pods 2>/dev/null || true
  sleep 10
done
kubectl wait --for=jsonpath='{.status.phase}'=Succeeded pod/autoscaling-loadgen --timeout=90s
kubectl logs autoscaling-loadgen
kubectl delete pod autoscaling-loadgen >/dev/null
echo "LOAD STOPPED; WAITING FOR SCALE DOWN"
sleep 130
echo "FINAL RESULT"
kubectl get hpa
kubectl get pods
```

Run these two commands again after the cooldown to refresh the final result on screen:

```sh
kubectl get hpa
kubectl get pods
```

Expected final state:

```text
HPA replicas: 2
Application pods: 2
```

Expected result:

```text
Before load: 2 replicas
During load: more than 2 replicas, possibly up to 6
Load result: completed requests and 0 failures
After cooldown: replicas return to 2
```

Say:

> “The application starts with two replicas. The in-cluster load generator creates
> CPU-intensive requests. HPA sees CPU above the 50 percent target and adds replicas. After
> the load stops, Kubernetes waits through the stabilization and scale-down policies before
> returning to the minimum of two replicas.”

The autoscaling block waits 130 seconds after the load because the HPA is configured to
reduce capacity by at most 50 percent per 60 seconds. A scale from 6 to 3 and then from 3 to
2 therefore requires more than one scale-down interval.

## Basic browser health-check verification

After the application rollout completes, use a fresh local port so an older port-forward does
not interfere:

```sh
kubectl port-forward service/autoscaling-caching-app 3002:3000
```

Keep that command running, then open this URL in the browser:

```text
http://localhost:3002/healthz
```

In the browser Network tab, refresh once and show:

```text
Status: 200
Response: {"status":"ok"}
Cache-Control: no-store
```
