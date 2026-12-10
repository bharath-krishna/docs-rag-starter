# Docs site + RAG assistant

A Docusaurus site that builds its left-hand navigation from your Markdown folders. It has an
**Ask the docs** panel that drops down from the navbar. The panel calls a small FastAPI backend
that searches the same Markdown files and answers with summaries and links to the exact sections.

**Live:** https://docs-rag.krishb.in (API: https://docs-rag-api.krishb.in)

```
docs-rag-starter/
├── website/                      Docusaurus 3 site
│   ├── docs/                     ← your Markdown (folders = sidebar categories)
│   ├── docusaurus.config.js      chat API URL = customFields.chatApiUrl (CHAT_API_URL at build)
│   └── src/
│       ├── theme/Root.js                      mounts the chat panel on every page
│       ├── theme/NavbarItem/ComponentTypes.js registers the navbar button
│       └── components/ChatPanel/              the panel, button, styles
├── backend/                      FastAPI RAG API (uv project), see backend/README.md
│   └── app/  ingest.py · embeddings.py · rag.py · main.py · config.py
└── deploy/                       Dockerfiles, Kustomize manifests, deploy.sh, see deploy/README.md
```

## How a question is answered

1. `/chat` embeds the question and pulls the top `TOP_K` sections from Chroma.
2. It streams a `sources` event first. The panel shows these as link chips.
3. The LLM (Nemotron on vLLM, or any OpenAI-compatible endpoint, or Gemini) gets those sections
   with their URLs. It is told to answer only from them and to cite links.
4. Tokens stream back as `token` events. Links like `/docs/...#anchor` open inside the site.

## Run it locally

**Backend** (needs [uv](https://docs.astral.sh/uv/))

```bash
cd backend
uv sync                          # .venv from uv.lock
cp .env.example .env             # set LLM_BASE_URL and LLM_MODEL
export LLM_API_KEY=...           # keep the key out of .env
uv run python -m app.ingest      # index ../website/docs
uv run uvicorn app.main:app --reload --port 8000
```

For this setup, `.env` contains:

```
LLM_BASE_URL=https://nemo35-lightning.krishb.in/v1
LLM_MODEL=nemotron-3.5-lightning-bf16
```

Environment variables override `.env`. If `LLM_BASE_URL` is not set, the chat still works: it lists
the best-matching sections as links. [backend/README.md](backend/README.md) lists every setting.

**Site**

```bash
cd website
npm install
npm start                        # http://localhost:3000, calls the API at http://localhost:8000
```

**From another machine on the LAN**, bind both servers to all interfaces and point the site at the
machine's IP:

```bash
# backend: add the site's origin to ALLOWED_ORIGINS in .env, e.g. http://192.168.1.14:3010
uv run uvicorn app.main:app --host 0.0.0.0 --port 8810
# website
CHAT_API_URL=http://192.168.1.14:8810 npx docusaurus start --host 0.0.0.0 --port 3010
```

Then open http://192.168.1.14:3010 from your laptop.

## Adding your documents

Put your Markdown in `website/docs/`. The folder tree becomes the left panel:

```
docs/
├── intro.md                  front matter `slug: /` makes it the /docs/ home page
├── architecture/
│   ├── _category_.json       {"label": "Architecture", "position": 2}
│   └── system-overview.md
└── projects/
    └── payments/
        ├── index.md          becomes the "Payments" category page
        └── 02-runbook.md     number prefix sets order, is stripped from the URL
```

- Use `title`, `sidebar_position` and `slug` in front matter to control labels, order and URLs.
- Use clear `##` headings. Each heading becomes one searchable section and a link target.
- Pages with `draft: true` or `unlisted: true` are left out of the chat index.
- Keep images next to the doc and link them relatively: `![diagram](./img/arch.png)`.
- Only `.md` and `.mdx` files are indexed. Convert PDFs and Word files to Markdown first.

Things that commonly break the build when you import existing docs:

- **Broken links** fail the build (`onBrokenLinks: 'throw'`). Fix them, or set the option to
  `'warn'` in `docusaurus.config.js`.
- **Docusaurus 3 parses `.md` as MDX**, so a bare `<` or `{` in plain Markdown breaks it. Add
  `markdown: { format: 'detect' }` to `docusaurus.config.js` to treat `.md` as plain Markdown.

After changing docs:

- **Locally:** re-run `uv run python -m app.ingest` and restart the API. `npm start` picks up
  changes by itself.
- **Kubernetes:** run `./deploy/deploy.sh`. The docs are baked into both images and the API
  re-indexes on startup.

## Deploying

The app runs on the Kubernetes cluster on this machine, in namespace `docs-rag`:

```bash
export LLM_API_KEY=...
./deploy/deploy.sh               # build, push to registry.krishb.in, kubectl apply -k
```

See [deploy/README.md](deploy/README.md) for the layout, settings, key rotation and
troubleshooting.

## Where to take it next

- Swap Chroma for pgvector or Qdrant once you have many docs or several API replicas.
- Add hybrid search (BM25 + vectors) so exact terms like service names and error codes match well.
- Put the API behind your SSO if the docs are internal, and add rate limiting.
- Rewrite the follow-up question using chat history before retrieval, for better multi-turn search.
