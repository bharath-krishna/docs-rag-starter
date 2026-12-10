---
title: Payments overview
sidebar_position: 1
---

# Payments overview

The payments project replaces the legacy billing module with a provider-agnostic payments service.

## Goals

- Support several payment providers with automatic failover.
- An idempotent charge API, so retries never double-charge.
- Cut checkout payment failures from 3.1% to under 1.5%.

## Status

- **Phase 1 (cards):** live since March.
- **Phase 2 (UPI and wallets):** in progress, target end of Q1.
- **Phase 3 (saved payment methods):** not started.

## Team

Owned by the Payments team. Ask in #payments-eng.

## Documents

- [Design](./02-design.md): architecture, data model and provider integration.
- [Runbook](./03-runbook.md): what to do when things go wrong.
