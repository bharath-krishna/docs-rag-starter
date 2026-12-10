---
title: "ADR 001: Kafka for events"
---

# ADR 001: Kafka for events

**Status:** Accepted

## Context

Services needed to react to each other's changes without tight coupling, and analytics needed a full history of changes.

## Decision

Use managed Kafka as the event backbone. Services publish domain events; no service reads another service's database.

## Consequences

- Consumers must be idempotent and handle out-of-order events.
- We run a schema registry; event schemas are versioned and backward compatible.
- Kafka is a critical dependency and is monitored as one.
