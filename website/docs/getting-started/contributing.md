---
sidebar_position: 3
---

# Contributing

## Branches and pull requests

- Branch from `main` as `<your-name>/<short-description>`.
- Keep pull requests under about 400 lines of change; split larger work.
- Every pull request needs one approval from a code owner and a green CI run.

## Commit messages

Use the conventional format: `feat(payments): add UPI provider`, `fix(search): handle empty query`.

## Coding standards

- Services expose health checks at `/healthz` and metrics at `/metrics`.
- All external calls have timeouts and retries with backoff.
- New endpoints need an entry in the service's API reference.

## Documentation

Docs live in `website/docs`. Add a page next to the related ones; the left navigation updates automatically. Every new project gets an overview page, a design page and a runbook.
