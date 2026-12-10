---
sidebar_position: 1
---

# Incident response

## Severity levels

| Level | Example | Response |
| --- | --- | --- |
| SEV1 | Checkout down for all users | Page on-call immediately, incident commander assigned |
| SEV2 | One payment provider failing, failover working | On-call responds within 15 minutes |
| SEV3 | Minor bug, workaround exists | Ticket, fixed in normal work |

## During an incident

1. Declare it in #incidents with `/incident start`. This creates a channel and a timeline.
2. Assign an incident commander and a communications lead.
3. Stabilize first: roll back, fail over, or scale up before looking for the root cause.
4. Post updates every 30 minutes for SEV1 and SEV2.

## After an incident

Write a blameless postmortem within 5 working days: timeline, impact, root cause, and action items with owners.
