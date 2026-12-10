# Build from the repo root:  docker build -f deploy/docker/backend.Dockerfile .
# The docs are baked into the image and indexed at startup, so the index always matches them.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv

ENV PYTHONUNBUFFERED=1 \
    ANONYMIZED_TELEMETRY=False \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH

WORKDIR /app
# Same versions as local development: installed from uv.lock.
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-install-project --no-cache

RUN useradd --uid 10001 --create-home app
USER 10001

# Download the local MiniLM embedding model at build time, not on every pod start.
RUN python -c "from chromadb.utils import embedding_functions as e; e.DefaultEmbeddingFunction()(['warm up'])"

COPY --chown=10001:10001 backend/app ./app
COPY --chown=10001:10001 website/docs /docs

ENV DOCS_DIR=/docs \
    CHROMA_DIR=/data/chroma

EXPOSE 8000
CMD ["sh", "-c", "python -m app.ingest && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'"]
