# Step 2: AWS pricing and architecture audit

**Scope:** us-east-1 (N. Virginia), Linux EC2, PostgreSQL RDS, 730 hours/month, decimal GB/TB for this teaching estimate. Checked December 12, 2026. Rates and AWS rules can change; use AWS Pricing Calculator with the exact workload before relying on a budget.

## Audit results

### 1. Pricing hallucination check

**What it checks:** Are the prices believable?

**Status: Bug found and fixed.** Some database prices were wrong. I corrected them in the dashboard.

### 2. Hidden egress / NAT Gateway fees

**What it checks:** Did we count fees for sending data out and through NAT?

**Status: Bug found and fixed.** The draft missed AWS's 100 GB free data allowance. I added it. NAT fees were already counted. The S3 endpoint saving assumes the NAT traffic is S3 traffic.

### 3. Availability safeguards

**What it checks:** Would the savings make the app less reliable?

**Status: No bug found.** The database stays Multi-AZ for backup availability. No Spot database was suggested.

### 4. Formula & math verification

**What it checks:** Does the calculator add and compare costs correctly?

**Status: Bug found and fixed.** The NAT hourly fee was counted twice, and the scenario forgot to subtract the free 100 GB from internet data. I fixed both. Zero requests also no longer break the cost-per-request calculation.

## Corrected baseline estimate

| Item | Calculation | Monthly estimate |
|---|---:|---:|
| EC2 compute | 4 × 730 × $0.167 | $487.64 |
| RDS PostgreSQL Multi-AZ compute | 730 × $0.356 | $259.88 |
| RDS Multi-AZ gp3 storage | 500 × $0.23 | $115.00 |
| RDS gp3 IOPS | 2,000 requested, included within 3,000 baseline | $0.00 |
| NAT Gateway hours | 730 × $0.045 | $32.85 |
| NAT processing | 3,000 × $0.045 | $135.00 |
| Internet egress | (2,000 − 100 free) × $0.09 | $171.00 |
| S3 Standard storage | 5,000 × $0.023 | $115.00 |
| S3 PUT requests | 500,000 / 1,000 × $0.005 | $2.50 |
| S3 GET requests | 2,000,000 / 1,000 × $0.0004 | $0.80 |
| **Corrected modeled total** | Sum of these lines | **$1,319.67** |

The total excludes taxes, support, database backups beyond included allowances, load balancers, monitoring, DNS, CDN fees, cross-AZ transfer, possible T3 CPU-credit charges, and other unprovided details. AWS's shared 100 GB transfer allowance is simplified here as fully available to this modeled egress.

## Verified assumptions and caveats

- EC2's AWS T3 page lists Linux/Unix us-east-1 prices of $0.1670/hr for t3.xlarge and $0.0835/hr for t3.large. The dashboard uses $0.0418/hr as the t3.medium scenario rate from the same published price table. T3 is burstable; credit costs can apply in Unlimited mode if sustained usage exceeds baseline.
- AWS RDS docs say a Multi-AZ DB instance bills compute and storage for both primary and standby. Current us-east-1 PostgreSQL db.m5.large Multi-AZ list price is $0.356/hr; gp3 Multi-AZ storage is $0.23/GB-month. This differs from the first draft's lower storage rate and its mistaken per-instance multiplication assumption.
- The requested 2,000 provisioned IOPS are below gp3's included 3,000 IOPS baseline. The draft's separate 1,000 IOPS charge was therefore removed.
- AWS's VPC pricing page confirms $0.045 per NAT Gateway hour and $0.045 per GB processed in the example region. It also describes gateway endpoints as a way to avoid NAT data-processing charges for S3 traffic; the gateway endpoint itself has no hourly/data-processing fee.
- AWS EC2 data transfer pricing lists the first 10 TB/month at $0.09/GB and a shared 100 GB monthly internet egress allowance. The modeled 2 TB is assumed eligible and the free allowance is assumed unused elsewhere.
- S3 request/storage rates match AWS-published pricing examples, but object retrieval, lifecycle, replication, and egress details are not modeled.
- The CDN toggle assumes 60% less origin egress as a scenario input. It does not estimate CloudFront request or transfer charges; the displayed savings are gross savings, not a full net quote.
- A 30% compute commitment discount is an illustrative scenario lever, not a guaranteed AWS quote. Commitment eligibility and discount depend on commitment type, term, payment option, and usage.

## Source links

- [AWS EC2 T3 instance pricing](https://aws.amazon.com/ec2/instance-types/t3/)
- [AWS RDS for PostgreSQL pricing](https://aws.amazon.com/rds/postgresql/pricing/)
- [AWS RDS On-Demand and Multi-AZ billing rules](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_OnDemandDBInstances.html)
- [AWS EBS gp3 baseline performance](https://docs.aws.amazon.com/ebs/latest/userguide/general-purpose.html)
- [AWS VPC pricing, including NAT Gateway](https://aws.amazon.com/vpc/pricing/)
- [AWS NAT Gateway pricing guidance](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html)
- [AWS EC2 data transfer pricing](https://aws.amazon.com/ec2/pricing/on-demand/)
- [AWS S3 pricing](https://aws.amazon.com/s3/pricing/)
- [AWS Pricing Calculator](https://calculator.aws/)

**Verification limit:** The AWS Pricing Calculator is the official final estimate path, but it requires selecting the full region/service configuration and traffic assumptions in its interactive form. This audit records checked list-price assumptions and official billing rules; it is not a saved calculator quote. Cross-AZ volume, CDN traffic mix, database backup retention, and T3 credit behavior still need workload inputs for a complete estimate.

## Assignment sample initial prompt

This is the original sample prompt from the assignment. It is included as a reference for checking the draft and dashboard.

```text
Act as a senior Cloud Solutions Architect and FinOps specialist. I need to model and optimize the monthly cloud infrastructure costs for a web application hosted on [AWS/GCP/Azure].

The Baseline Application Profile:

- Compute: 4x always-on VMs (e.g., t3.xlarge / 4 vCPU, 16GB RAM) running On-Demand at ~18% average CPU utilization.
- Database: 1x Multi-AZ Managed PostgreSQL instance (e.g., db.m5.large, 2 vCPU, 8GB RAM, 500GB GP3 SSD, 2000 provisioned IOPS).
- Networking & Egress: Public NAT Gateway processing 3 TB/month of outbound traffic, plus 2 TB/month internet egress.
- Storage: 5 TB of S3 Standard object storage receiving 500,000 PUT requests and 2,000,000 GET requests monthly.
- Caching: None currently implemented.

Deliverables:

A detailed monthly cost breakdown table showing line-item estimates for Compute, Database, Networking, and Storage.

An Architectural Optimization Plan detailing at least 4 specific changes (e.g., Compute Right-Sizing + 1-Year Savings Plan, introducing a Redis cache to downscale DB, adding a CDN/VPC Endpoint to slash NAT data fees, and implementing S3 lifecycle policies).

An Interactive Web Application / Cost Calculator (HTML/JS/React or Python Streamlit):
- Allows users to toggle optimization levers (e.g., switch On-Demand to Savings Plan, toggle CDN/VPC endpoints on/off, adjust database instance sizes).
- Dynamically recalculates and displays: Monthly Baseline Cost, Optimized Cost, Total Dollar Savings, and Percentage Saved.
- Includes a visual comparison chart (bar or breakdown).

Provide the code for the web application, the mathematical formulas used, and the line-item pricing assumptions.
```
