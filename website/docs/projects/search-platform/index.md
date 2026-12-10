---
title: Search platform overview
sidebar_position: 1
---

# Search platform overview

The search platform powers product search, autocomplete and category pages.

## Goals

- p95 search latency under 150 ms.
- Improve click-through on the first page of results by 10%.
- Add semantic (vector) search alongside keyword search.

## Status

Keyword search and autocomplete are live. Hybrid keyword plus vector search is in A/B testing on 10% of traffic.

## How it works

The indexer consumes `ProductUpdated` events and writes to OpenSearch. Queries go through the search API, which builds the query, applies business rules (boosts, out-of-stock handling) and returns ranked results.

## Documents

- [API reference](./api-reference.md)
- [Relevance tuning](./relevance-tuning.md)
