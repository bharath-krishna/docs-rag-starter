# Standalone API image (build from backend/). For Kubernetes, use deploy/docker/backend.Dockerfile,
# which also bakes the docs in.
#   docker build -t docs-api backend
#   docker run -p 8000:8000 -v $PWD/website/docs:/docs -e LLM_BASE_URL=... -e LLM_API_KEY=... docs-api
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
ENV PYTHONUNBUFFERED=1 UV_COMPILE_BYTECODE=1 UV_PROJECT_ENVIRONMENT=/opt/venv PATH=/opt/venv/bin:$PATH
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-cache
COPY app ./app
# Docs are mounted or copied to /docs; the index is built at startup so it always matches them.
ENV DOCS_DIR=/docs CHROMA_DIR=/app/.chroma
EXPOSE 8000
CMD ["sh", "-c", "python -m app.ingest && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
