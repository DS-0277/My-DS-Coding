# Autoscaling QA Runbook

## Cache hit/miss test

Start the local services:

```sh
docker compose up --build -d
```

Run the cache test:

```sh
sh qa/cache-test.sh
```

Expected result:

- First request: `X-Cache: MISS`, approximately 500 ms.
- Second request: `X-Cache: HIT`, substantially faster.
- Redis TTL: a value near 60 seconds and decreasing on later checks.

### Recorded result

- Cache miss: approximately `539 ms`, header `X-Cache: MISS`.
- Cache hit: approximately `13 ms`, header `X-Cache: HIT`.
- Redis TTL: `60` seconds immediately after creation and `49` seconds on a later check.
- Both Compose containers remained running, and the application log showed a successful
  startup on port 3000.

Stop the local services afterward:

```sh
docker compose down
```

## Kubernetes scaling test

The Kubernetes test requires an active Minikube, Kind, or Docker Desktop Kubernetes cluster
and metrics-server. For a local Docker Desktop cluster, install the official Metrics Server
manifest and wait until `kubectl top` returns values:

```sh
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl -n kube-system patch deployment metrics-server --type='json' -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl top nodes
kubectl top pods
```

Once a cluster is available, the intended sequence is:

```sh
minikube start
minikube addons enable metrics-server
minikube image build -t autoscaling-caching-app:local ./app
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/app.yaml
kubectl apply -f k8s/hpa.yaml
kubectl get hpa -w
```

In another terminal, port-forward the service and run the load generator:

```sh
kubectl port-forward service/autoscaling-caching-app 3000:3000
CONCURRENCY=8 BASE_URL=http://localhost:3000 DURATION_MS=60000 node load-test/load.js
```

Observe pods and CPU in another terminal:

```sh
kubectl get pods -w
kubectl get hpa -w
```

For a more reliable local-cluster test that avoids port-forward saturation, run the load
generator inside Kubernetes:

```sh
kubectl delete pod autoscaling-loadgen --ignore-not-found
kubectl run autoscaling-loadgen --restart=Never --image=node:22-alpine \
  --env=TARGET_URL=http://autoscaling-caching-app:3000 --command -- node --input-type=module -e "const target=process.env.TARGET_URL; const end=Date.now()+60000; let completed=0; let failures=0; async function worker(){while(Date.now()<end){try{const id='cluster-'+Date.now()+'-'+Math.random().toString(36).slice(2); const response=await fetch(target+'/api/data/'+id); if(response.ok) completed++; else failures++;}catch{failures++;}}} await Promise.all(Array.from({length:8},worker)); console.log(JSON.stringify({completed,failures},null,2));"
kubectl wait --for=jsonpath='{.status.phase}'=Succeeded pod/autoscaling-loadgen --timeout=90s
kubectl logs autoscaling-loadgen
kubectl delete pod autoscaling-loadgen
```

Do not run this `kubectl run` command with `-i` in the background from an interactive zsh
session. That can suspend the job while it waits for terminal input.

### Recorded Kubernetes result

- Metrics Server became available after the local kubelet TLS setting was added.
- In-cluster load result: `243` completed requests and `0` failures.
- HPA scaled from `2` to `6` replicas while CPU reached `751%/50%`.
- After the load stopped, replicas reduced to `3`, then to the configured minimum of `2`.
- A port-forward test using concurrency 50 was rejected as too aggressive for the local
  single-node cluster; it produced connection resets and was replaced by the in-cluster
  load test above.
