---
title: Notifications overview
---

# Notifications overview

The notifications service sends email, SMS and push messages for orders, payments and account events.

## Goals

- One place for all customer messages, with templates managed outside code.
- Respect each user's channel preferences and quiet hours.
- Deliver order confirmations within 60 seconds.

## Status

Email and push are live. SMS is moving to a new provider this quarter.

## How it works

The service consumes events from Kafka, looks up the user's preferences, renders the template and hands the message to the channel provider. Failed sends retry with backoff for up to 24 hours.

## Templates

Templates are stored in the notifications database and edited in the admin console. Each template has a version; messages record which version they were sent with.
