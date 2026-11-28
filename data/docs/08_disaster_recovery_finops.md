# Disaster Recovery & Cloud FinOps

## Business Continuity: RPO and RTO
Disaster Recovery (DR) architectures are designed around two core metrics:
- **RPO (Recovery Point Objective)**: Maximum acceptable data loss measured in time (e.g., RPO = 5 minutes means backups or replication must lag by no more than 5 minutes).
- **RTO (Recovery Time Objective)**: Maximum acceptable downtime before service restoration after an outage.

## Multi-Region Failover Patterns
- **Backup & Restore**: Lowest cost, high RTO (hours); suitable for non-critical batch workloads.
- **Pilot Light / Warm Standby**: Core databases replicate asynchronously to a secondary region while compute scales up on failover (RTO in minutes).
- **Active-Active Multi-Region**: Traffic is load-balanced across multiple regions simultaneously via global DNS/Anycast, achieving near-zero RPO and RTO.

## Cloud FinOps Practices
Cloud Financial Operations (FinOps) aligns engineering and finance teams around cloud unit economics:
1. **Right-Sizing & Autoscaling**: Using Kubernetes HPA/VPA and Karpenter to eliminate idle over-provisioned compute.
2. **Commitment Discounts**: Purchasing Reserved Instances or Savings Plans for steady-state baseline workloads (30–60% savings).
3. **Spot / Preemptible Instances**: Running fault-tolerant Spark ETL jobs or batch ML training on Spot capacity at up to 80% discount.
