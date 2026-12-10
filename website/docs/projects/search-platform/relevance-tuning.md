---
sidebar_position: 3
---

# Relevance tuning

## Ranking signals

Results are scored by text match (BM25) and then re-ranked with:

- **Popularity:** orders in the last 30 days, log-scaled.
- **Freshness:** small boost for products added in the last 14 days.
- **Availability:** out-of-stock items are pushed below in-stock ones, never hidden.

## Hybrid search

In the A/B test, we combine BM25 and vector similarity with reciprocal rank fusion. Embeddings come from a small sentence-transformer model, recomputed when a product's title or description changes.

## How to change ranking

1. Change boosts in `search/config/ranking.yaml`.
2. Run the offline evaluation: `make eval`. It reports NDCG@10 against the judged query set.
3. Ship behind an experiment flag and compare click-through for at least 7 days.

## Synonyms

Synonyms live in `search/config/synonyms.txt`, for example `tee, t-shirt, tshirt`. Changes need a reindex.
