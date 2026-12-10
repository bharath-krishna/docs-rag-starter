---
sidebar_position: 3
---

# Authentication and authorization

## Users

Users sign in through the Users service, which issues a short-lived access token (JWT, 15 minutes) and a refresh token (30 days, rotated on each use). The gateway validates access tokens on every request.

## Service-to-service

- **Transport**: mTLS between all services, with certificates issued and rotated by the service mesh every 24 hours.
- **Identity**: each service has its own workload identity; policies in the mesh say which service may call which.
- **User context**: the gateway forwards a signed internal token with the user ID and roles, so downstream services never see the raw user token.

## Roles

| Role | Can |
| --- | --- |
| customer | Manage own account and orders |
| support | Read any order, issue refunds up to a limit |
| admin | Everything, with audit logging |

## Secrets

Secrets live in the cloud secret manager and are mounted at runtime. Never put secrets in environment files committed to git.
