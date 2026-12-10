---
title: Payments design
---

# Payments design

## Architecture

The payments service sits between Orders and the external providers. A provider adapter layer hides each provider's API behind one interface: `authorize`, `capture`, `refund`, `status`.

## Charge flow

1. Orders publishes `OrderPlaced`.
2. Payments creates a payment record with the order ID as the idempotency key.
3. The router picks a provider by payment method, region and current provider health.
4. The adapter authorizes and captures; the result is stored and `PaymentCaptured` or `PaymentFailed` is published.

## Idempotency

Every charge and refund request carries an idempotency key. If a request with the same key arrives again, the stored result is returned instead of calling the provider.

## Provider failover

The router tracks each provider's error rate over a 1-minute window. Above 5%, new traffic moves to the secondary provider. Traffic returns once the primary stays under 1% for 10 minutes.

## Data model

| Table | Holds |
| --- | --- |
| payments | One row per charge: amount, currency, status, provider, idempotency key |
| refunds | One row per refund, linked to a payment |
| provider_events | Raw webhooks from providers, kept 90 days |

## Security

We never store card numbers. Cards are tokenized by the provider in the browser; we keep only the token and last four digits.
