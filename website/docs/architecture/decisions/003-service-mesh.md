---
title: "ADR 003: Service mesh for mTLS"
---

# ADR 003: Service mesh for mTLS

**Status:** Accepted

## Context

Services authenticated each other with shared API keys, which were hard to rotate and leaked into logs twice.

## Decision

Adopt a service mesh to provide mTLS, workload identity and call policies between services.

## Consequences

- Certificates rotate automatically every 24 hours.
- Sidecars add about 2 ms of latency per hop.
- Service-to-service policies are reviewed by the security team.
