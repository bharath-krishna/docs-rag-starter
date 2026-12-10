---
sidebar_position: 2
---

# Local development

## Prerequisites

- Docker Desktop or Colima, with at least 8 GB of memory assigned
- Node.js 20, Python 3.12, Go 1.22
- `make` and `kubectl`

## Start the stack

```bash
git clone git@github.com:acme-shop/platform.git
cd platform
make dev-up        # starts Postgres, Kafka, Redis and all services with docker compose
make seed          # loads sample products, users and orders
```

The storefront runs at http://localhost:8080 and the API gateway at http://localhost:8000.

## Running one service from source

Stop its container and run it directly so you get hot reload:

```bash
docker compose stop orders
cd services/orders && make run
```

## Common problems

### Kafka keeps restarting

Usually not enough memory. Raise Docker's memory limit to 8 GB and run `make dev-reset`.

### Port already in use

Another local Postgres is probably running on 5432. Stop it, or set `PG_PORT=5433` in `.env.local`.
