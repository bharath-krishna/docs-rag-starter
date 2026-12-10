# Docs RAG API

A FastAPI service that indexes the Docusaurus Markdown in `../website/docs` into Chroma. It answers
questions by streaming an LLM answer grounded in those sections, with links to each one.

```
app/
├── config.py      every setting, read from environment variables or .env
├── ingest.py      splits docs by heading, builds Docusaurus URLs, indexes into Chroma
├── embeddings.py  local MiniLM (default), OpenAI-compatible /v1/embeddings, or Gemini
├── rag.py         retrieval + answer generation (OpenAI-compatible endpoint or Gemini)
└── main.py        HTTP API
```

## Setup (uv)

Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`.

```bash
cd backend
uv sync                         # creates .venv from uv.lock
cp .env.example .env            # then edit LLM_BASE_URL / LLM_MODEL
export LLM_API_KEY=...          # keep the key out of .env
uv run python -m app.ingest     # index ../website/docs into ./.chroma
uv run uvicorn app.main:app --reload --port 8000
```

To make the server reachable from other machines, add `--host 0.0.0.0`. Also add the site's origin
to `ALLOWED_ORIGINS`, for example `http://192.168.1.14:3010`.

To add or upgrade a dependency, run `uv add <package>` or `uv lock --upgrade-package <package>`, then
commit `pyproject.toml` and `uv.lock`. The Docker images install from `uv.lock` with `--frozen`, so a
lock file that is out of date fails the build.

## Indexing

`uv run python -m app.ingest` rebuilds the whole index from `DOCS_DIR`:

- It reads every `.md` and `.mdx` file, but skips pages with `draft: true` or `unlisted: true` in
  front matter.
- It splits each page on headings, so each section becomes one chunk. Sections longer than
  `MAX_CHUNK_CHARS` are split again.
- It works out the URL Docusaurus will give each section: number prefixes, `slug`, `index.md` and
  heading anchors are handled. The chat's links therefore point at the exact section on the site.

Re-run it after changing docs or the embedding settings, then restart the API. The Docker images
run it automatically at startup.

## API

| Endpoint | Description |
| --- | --- |
| `GET /health` | `{"ok": true, "sections_indexed": 100}` |
| `GET /search?q=...&k=8` | Semantic search only, no LLM. Useful for debugging retrieval |
| `POST /chat` | `{"question": "...", "history": [{"role": "user", "content": "..."}]}`, answered as a Server-Sent Events stream |

`/chat` sends events in this order: `sources` (the sections it found, with URLs), then many `token`
events (`{"t": "..."}`), then `done`. If the LLM fails, the error arrives as a final `token`, so the
chat panel never hangs.

```bash
curl -N localhost:8000/chat -H 'Content-Type: application/json' -d '{"question":"How do I get started?"}'
curl 'localhost:8000/search?q=on-call'
```

If no LLM is configured, `/chat` still works: it lists the matching sections as links.

## Configuration

Settings come from the environment first, then `.env`. See `.env.example` for a commented template.

| Variable | Default | Notes |
| --- | --- | --- |
| `DOCS_DIR` | `../website/docs` | Folder to index (`/docs` in the images) |
| `DOCS_ROUTE_BASE` | `/docs` | Must match `routeBasePath` in `docusaurus.config.js` |
| `SITE_URL` | (empty) | Prefix for absolute links. Leave it empty for relative links |
| `CHROMA_DIR` | `./.chroma` | Where the index is stored |
| `TOP_K` | `6` | Sections sent to the LLM per question |
| `MAX_CHUNK_CHARS` | `3000` | Longer sections are split |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | Comma-separated site origins allowed by CORS |
| `LLM_PROVIDER` | `openai` | `openai` = any OpenAI-compatible endpoint; `gemini` uses `GEMINI_API_KEY` / `GEMINI_MODEL` |
| `LLM_BASE_URL` | (none) | Ends at `/v1`, e.g. `https://nemo35-lightning.krishb.in/v1` |
| `LLM_MODEL` | first model at `/v1/models` | e.g. `nemotron-3.5-lightning-bf16` |
| `LLM_API_KEY` | (none) | Set it in the environment, not in `.env` |
| `LLM_REASONING` | `off` | `off` turns reasoning off (Nemotron, Qwen3); `on` allows it and filters `<think>` from the answer; `none` sends no switch |
| `LLM_TEMPERATURE` / `LLM_MAX_TOKENS` | `0.2` / `1024` | Raise max tokens if reasoning is on |
| `LLM_EXTRA_BODY` | `{}` | Extra JSON merged into the request |
| `EMBEDDINGS` | `local` | `local` (MiniLM on CPU), `openai` (`EMBEDDING_BASE_URL` / `EMBEDDING_MODEL`), or `gemini`. Re-ingest after changing it |

## Docker

- `backend/Dockerfile` builds a standalone API image. You mount the docs at `/docs`:
  ```bash
  docker build -t docs-api backend
  docker run -p 8000:8000 -v $PWD/website/docs:/docs \
    -e LLM_BASE_URL=... -e LLM_MODEL=... -e LLM_API_KEY=$LLM_API_KEY docs-api
  ```
- `deploy/docker/backend.Dockerfile` builds the Kubernetes image. It bakes in the docs and the
  embedding model and runs as non-root. See [../deploy/README.md](../deploy/README.md).
