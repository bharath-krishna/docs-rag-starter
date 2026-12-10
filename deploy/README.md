# Deploying to Kubernetes

```
deploy/
├── deploy.sh                 build, push, apply (one command)
├── docker/
│   ├── backend.Dockerfile    FastAPI from uv.lock + docs + embedding model baked in; indexed at pod start
│   ├── website.Dockerfile    Docusaurus static build served by unprivileged nginx
│   └── nginx.conf
└── k8s/
    ├── base/                 namespace, api + web Deployments/Services, Ingresses, shared config
    └── overlays/prod/        image names/tags, LLM endpoint, CORS origin, hostnames
```

| Host | Serves |
| --- | --- |
| `docs-rag.krishb.in` | Docs site (`docs-rag-web`) |
| `docs-rag-api.krishb.in` | RAG API (`docs-rag-api`) |

Both Ingresses use the `haproxy` class (NodePort 30080/30443 on this machine) over plain HTTP, like
the other `*.krishb.in` apps on this cluster. DNS points at the edge, which terminates TLS and
forwards to the cluster.

## Deploy

Run this from the repo root on a machine where `docker` is logged in to `registry.krishb.in` and
`kubectl` points at the cluster:

```bash
export LLM_API_KEY=...        # key for the Nemotron endpoint
./deploy/deploy.sh
```

The script:

1. Builds both images with a timestamp tag and pushes them to `registry.krishb.in/docs-rag/{api,web}`.
2. Pins that tag in `k8s/overlays/prod/kustomization.yaml`.
3. Creates the `docs-rag` namespace and copies the `registry-krishb-creds` pull secret into it
   from `banking`.
4. Creates or updates the `docs-rag-api-secrets` Secret from `LLM_API_KEY`. The key is never
   written to a file. Later deploys can omit `LLM_API_KEY` and keep the current key.
5. Runs `kubectl apply -k k8s/overlays/prod` and waits for both rollouts.

Options: `TAG=...` sets the image tag, `SKIP_BUILD=1` re-applies an existing tag without building,
and `PULL_SECRET_FROM_NS=...` copies the pull secret from a different namespace.

## Check it

```bash
kubectl -n docs-rag get pods,ingress
kubectl -n docs-rag logs deploy/docs-rag-api        # shows "Indexed N sections ..." at startup
curl https://docs-rag-api.krishb.in/health
# bypass DNS/TLS and test the ingress directly:
curl -H 'Host: docs-rag-api.krishb.in' http://192.168.1.14:30080/health
```

## Roll back

Re-apply an earlier tag (the tags are timestamps, and each deploy pins one in the overlay):

```bash
SKIP_BUILD=1 TAG=20261210-094832 ./deploy/deploy.sh
```

## Things to know

- **Docs changes need a new deploy.** The Markdown is baked into both images: the site renders it,
  and the API indexes it into an in-pod Chroma store (`emptyDir`) on every start.
- **The API URL is baked into the site.** Docusaurus inlines `CHAT_API_URL` at build time. If the
  API hostname changes, rebuild the web image and update `ALLOWED_ORIGINS` in
  `k8s/overlays/prod/api.env`.
- **LLM settings** live in `k8s/base/api.env` (shared) and `k8s/overlays/prod/api.env`
  (endpoint, model, CORS). A change rolls the API pod automatically, because the ConfigMap name
  carries a content hash.
- **Rotating the key:** `export LLM_API_KEY=<new> && SKIP_BUILD=1 TAG=<current tag> ./deploy/deploy.sh`.
  The script restarts the API when the key changes.
- **Python dependencies** come from `backend/uv.lock` (`uv sync --frozen`). After `uv add` or
  `uv lock`, commit the lock file before deploying, or the image build fails.
- **Chat answers stop mid-stream?** The API Ingress allows 300s (`haproxy.org/timeout-server`);
  check that the edge proxy in front doesn't buffer or time out Server-Sent Events.
- **Preview the manifests** without applying them: `kubectl kustomize deploy/k8s/overlays/prod`.
