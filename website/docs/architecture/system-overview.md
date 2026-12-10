---
sidebar_position: 1
---

# System overview

Acme Shop is a set of services behind an API gateway, running on Kubernetes in two regions.

## Components

| Service | Owns | Store |
| --- | --- | --- |
| Gateway | Routing, TLS, rate limits | none |
| Users | Accounts, profiles, sessions | Postgres |
| Catalog | Products, prices, inventory | Postgres + Redis cache |
| Orders | Order lifecycle | Postgres |
| Payments | Charges, refunds, providers | Postgres |
| Search | Product search and ranking | OpenSearch |
| Notifications | Email, SMS, push | Postgres + queue |

Each service owns its database. See [ADR 002](./decisions/002-postgres-per-service.md).

## Request path

1. The client calls the gateway, which checks the access token and applies rate limits.
2. The gateway routes to the service by path prefix (`/orders`, `/catalog`, ...).
3. Services call each other over gRPC inside the mesh.
4. State changes are published as events to Kafka. See [Data flow](./data-flow.md).

## Regions

We run active-active in two regions. Writes for a user go to their home region; reads can be served from either.
