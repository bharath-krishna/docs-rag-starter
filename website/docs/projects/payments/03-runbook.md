---
title: Payments runbook
id: runbook
---

# Payments runbook

## Provider outage

**Symptom:** spike in `PaymentFailed` events and the provider error-rate alert.

1. Check the payments dashboard: failover should already have moved traffic to the secondary.
2. If it hasn't, force it: `payctl provider disable <provider>`.
3. Post in #incidents and follow [Incident response](../../operations/incident-response.md).

## Refund stuck in PENDING

Re-run the refund with the original idempotency key: `payctl refund retry <refund-id>`. It is safe to repeat.

## Webhooks not arriving

Check the provider's dashboard for failed deliveries, then replay them. Our endpoint is `/payments/webhooks/<provider>`.

## Double charge reported

Search `payments` by order ID. Two captured rows with different idempotency keys mean the client generated a new key on retry; refund the duplicate and file a bug against the client.
