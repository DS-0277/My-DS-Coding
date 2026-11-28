# Assignment - Performance & Elasticity - Caching Strategies and Dynamic Auto-Scaling - AD371 (Week 9)

*1. Objective & Overview:*

Scalability and resilience represent the twin pillars of high-traffic application architecture:

1. **Caching Layer (e.g., Redis, Memcached):** Prevents downstream database saturation and slashes response latency by serving hot data from fast, in-memory key-value stores.
2. **Auto-Scaling (e.g., Kubernetes Horizontal Pod Autoscaler [HPA], Docker Compose scale with a dynamic load balancer, or Cloud Auto Scaling Groups [ASG]):** Automatically provisions additional compute replicas during traffic surges and de-provisions them when traffic subsides to optimize costs.

When developers use AI to generate caching and scaling architectures, LLMs frequently introduce critical anti-patterns:

- Generating in-memory, process-local caches (e.g., a local JavaScript `Map` or Python dictionary) that create inconsistent cache state across multiple horizontally scaled replicas.
- Omitting cache expiration (TTL), leading to memory leaks and permanently stale data.
- Writing auto-scaling policies with no cooldown periods or missing CPU/memory resource requests, triggering scaling thrashing / flapping or preventing the autoscaler from collecting metrics.

In this assignment, you will:

1. Implement an external caching layer (using Redis or Memcached) to accelerate expensive database or compute-heavy operations using the Cache-Aside (Lazy-Loading) pattern.
2. Configure dynamic auto-scaling for your web application using Kubernetes HPA (via Minikube/Kind) or Docker Compose + load generation scripts.
3. Use an AI tool to generate the initial architecture, caching logic, and auto-scaling configuration.
4. Audit and verify the AI-generated code against caching consistency and elastic scaling best practices.
5. Execute a structured Web Project QA test suite with load testing to prove cache hit acceleration and automated replica scaling.
6. Submit your GitHub repository, live URL (if applicable), AI prompt log, and a video walkthrough demonstrating functionality and testing.

*2. Source Files:* The source files to the assignment are stored in 'autoscaling-caching' folder.

*3. YouTube Link:* The explanation is provided via the youtube link as follows: https://youtu.be/J5IPwRFAvBQ
