# Initial AI Draft Prompt

Act as a senior cloud infrastructure and scalability architect. Build a high-performance,
auto-scaling Node.js web application with an external Redis cache using the Cache-Aside
pattern. Include an expensive endpoint with a 500ms delay, X-Cache HIT/MISS headers, a
60-second Redis TTL, Kubernetes Deployment and Service manifests, CPU and memory resource
requests and limits, an HPA with 2–6 replicas targeting 50% CPU, scale-down stabilization,
and a Node.js load-generation script. Provide setup and testing commands for Minikube.

## Initial draft scope

The generated draft contains the application, Redis integration, Kubernetes manifests, and
load-generation script. Step 2 will audit the draft against the assignment checklist before
any production-style claims are made.
