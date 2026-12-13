# Assignment - FinOps Architecture: Cost Modeling, Waste Analysis, and Optimization Modeling - AD371 (Week 09)

*1. Objective & Overview:*

In production cloud environments, software architects are directly responsible for the financial viability of their systems. An architecture that achieves 10 ms latency with 99.999% availability is an engineering failure if its infrastructure bill bankrupts the company. Cost optimization requires FinOps discipline rather than simply shutting down servers over the weekend.

Professional FinOps analysis includes:

1. **Bill of Materials (BOM) and baseline cost modeling:** Map every workload component—compute, managed databases, storage, egress data transfer, NAT gateways, and cache—to actual cloud pricing engines.
2. **Identifying architectural leaks:** Find non-obvious cost drivers such as idle over-provisioning, inter-AZ network egress, excessive high-frequency API calls, un-tiered storage, and NAT Gateway data-processing fees.
3. **Modeling concrete optimizations:** Propose right-sizing, Spot/preemptible batch fleets, Savings Plans/Reserved Instances, CDN edge caching, and VPC endpoints, then quantify their impact on unit economics such as cost per user or cost per 10,000 requests while protecting latency and availability SLAs.

AI-generated cost analyses can hallucinate outdated prices, omit egress and NAT charges, or recommend dangerous cuts that undermine production availability. This assignment addresses those risks by auditing AI output against official vendor pricing and testing the calculation model.

*2. Assignment Objectives:*

By completing this assignment, you will:

1. Analyze a realistic baseline application architecture with defined traffic and resource profiles.
2. Build an interactive Cost Calculator / FinOps Dashboard that models baseline cloud spend, simulates architectural optimizations, and visualizes before-and-after savings.
3. Use an AI tool to generate the initial cost breakdown and dashboard scaffold.
4. Audit and verify AI-generated pricing against official AWS, Azure, or GCP pricing calculators.
5. Execute a structured Web Project QA test suite covering calculation accuracy, responsive UI design, and input edge cases.
6. Deploy and submit the project with a live URL, GitHub repository, AI prompt log, and video walkthrough.

*3. Source Files:*

The FinOps cost calculator project is included in the [`finops-cost-optimizer`](./finops-cost-optimizer) folder. It contains the interactive calculator, pricing audit, and QA materials.

*4. YouTube Link:*

https://youtu.be/aORuUTcb8mc
