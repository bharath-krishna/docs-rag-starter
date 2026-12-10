---
sidebar_position: 2
---

# Search API reference

Base path: `/search/v1`

## GET /products

Search products.

| Parameter | Type | Description |
| --- | --- | --- |
| `q` | string | Search text. Required. |
| `category` | string | Filter by category ID. |
| `in_stock` | boolean | Only in-stock products. Default `true`. |
| `page`, `size` | integer | Paging. `size` max 100. |

Returns `{ total, items: [{ id, title, price, score }] }`.

## GET /suggest

Autocomplete. Takes `q` (at least 2 characters) and returns up to 8 suggestions.

## Errors

| Code | Meaning |
| --- | --- |
| 400 | Missing or invalid parameter |
| 429 | Rate limited (100 requests per second per client) |
| 503 | OpenSearch unavailable; the client should retry with backoff |
