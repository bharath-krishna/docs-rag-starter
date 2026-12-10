---
title: "ADR 002: A database per service"
---

# ADR 002: A database per service

**Status:** Accepted

## Context

A shared database made schema changes risky and let services depend on each other's tables.

## Decision

Each service owns its own Postgres database. Other services get data through the owner's API or its events.

## Consequences

- No cross-service joins; reporting goes through the data warehouse.
- Each team manages its own migrations.
- More databases to operate, mitigated by using the managed Postgres service.
