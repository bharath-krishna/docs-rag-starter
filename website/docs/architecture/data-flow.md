---
sidebar_position: 2
---

# Data flow

## Events

Every service publishes domain events (`OrderPlaced`, `PaymentCaptured`, `ProductUpdated`) to Kafka. Topics are named `<service>.<entity>.v<version>`, for example `orders.order.v1`.

Consumers must be idempotent: the same event can arrive more than once.

## Main flows

### Placing an order

1. Orders writes the order as `PENDING` and publishes `OrderPlaced`.
2. Payments consumes it, charges the customer and publishes `PaymentCaptured` or `PaymentFailed`.
3. Orders moves the order to `CONFIRMED` or `CANCELLED`.
4. Notifications sends the confirmation email.

### Catalog to search

Catalog publishes `ProductUpdated`; the search indexer consumes it and updates OpenSearch within about 30 seconds.

## Analytics

A connector copies all topics to the data warehouse every hour.

## Retention

Raw events stay in Kafka for 7 days and in the warehouse for 2 years. Aggregates are kept indefinitely.
