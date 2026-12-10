---
sidebar_position: 4
---

# Deployment

## Environments

| Environment | Purpose | Deploys |
| --- | --- | --- |
| dev | Shared integration testing | Every merge to `main` |
| staging | Production-like, real integrations in test mode | Every merge to `main`, after dev passes |
| production | Customers | Manual promotion from staging |

## Pipeline

1. CI builds the container image, runs tests and scans the image.
2. The image tag is written to the environment's GitOps repo.
3. Argo CD syncs the change to the cluster.
4. Production uses canary rollouts: 5%, then 25%, then 100%, with automatic rollback if the error rate or latency SLO is breached.

## Kubernetes layout

- One namespace per service.
- Every service sets resource requests and limits, a PodDisruptionBudget and horizontal autoscaling on CPU.
- Stateful systems (Postgres, Kafka, OpenSearch) are managed services, not run in the cluster.

## Rolling back

Revert the image tag in the GitOps repo, or run `argo rollouts undo <service>` for an in-progress canary.
