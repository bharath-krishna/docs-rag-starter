#!/usr/bin/env bash
# Build both images, push them, and deploy the prod overlay to the current kubectl context.
#
#   export LLM_API_KEY=...        # key for the LLM endpoint (required on first deploy)
#   ./deploy/deploy.sh            # build + push + apply
#   SKIP_BUILD=1 TAG=<tag> ./deploy/deploy.sh   # re-apply an existing tag
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OVERLAY="$ROOT/deploy/k8s/overlays/prod"
NS=docs-rag
REGISTRY="${REGISTRY:-registry.krishb.in/docs-rag}"
SITE_URL="${SITE_URL:-https://docs-rag.krishb.in}"
CHAT_API_URL="${CHAT_API_URL:-https://docs-rag-api.krishb.in}"
TAG="${TAG:-$(date +%Y%m%d-%H%M%S)}"
# Copied into the namespace so the cluster can pull from the private registry.
PULL_SECRET=registry-krishb-creds
PULL_SECRET_FROM_NS="${PULL_SECRET_FROM_NS:-banking}"

cd "$ROOT"

if [[ -z "${SKIP_BUILD:-}" ]]; then
  echo "==> Building $REGISTRY/{api,web}:$TAG"
  docker build -f deploy/docker/backend.Dockerfile -t "$REGISTRY/api:$TAG" .
  docker build -f deploy/docker/website.Dockerfile \
    --build-arg CHAT_API_URL="$CHAT_API_URL" --build-arg SITE_URL="$SITE_URL" \
    -t "$REGISTRY/web:$TAG" .
  docker push "$REGISTRY/api:$TAG"
  docker push "$REGISTRY/web:$TAG"
fi

echo "==> Pinning overlay to tag $TAG"
sed -i -E "/newName: .*\/(api|web)$/{n;s/newTag: .*/newTag: $TAG/}" "$OVERLAY/kustomization.yaml"

kubectl create namespace "$NS" --dry-run=client -o yaml | kubectl apply -f - >/dev/null

if ! kubectl -n "$NS" get secret "$PULL_SECRET" >/dev/null 2>&1; then
  echo "==> Copying image pull secret from namespace $PULL_SECRET_FROM_NS"
  kubectl -n "$PULL_SECRET_FROM_NS" get secret "$PULL_SECRET" -o json \
    | python3 -c 'import json,sys; s=json.load(sys.stdin); m=s["metadata"]; s["metadata"]={"name":m["name"],"namespace":"'"$NS"'"}; print(json.dumps(s))' \
    | kubectl apply -f -
fi

secret_changed=""
if [[ -n "${LLM_API_KEY:-}" ]]; then
  out=$(kubectl -n "$NS" create secret generic docs-rag-api-secrets \
          --from-literal=LLM_API_KEY="$LLM_API_KEY" --dry-run=client -o yaml | kubectl apply -f -)
  echo "$out"
  [[ "$out" == *unchanged* ]] || secret_changed=1
elif ! kubectl -n "$NS" get secret docs-rag-api-secrets >/dev/null 2>&1; then
  echo "LLM_API_KEY is not set and the secret does not exist yet: export LLM_API_KEY=... and re-run." >&2
  exit 1
fi

echo "==> Applying overlay"
kubectl apply -k "$OVERLAY"
# Env vars from a Secret are only read at pod start.
[[ -n "$secret_changed" ]] && kubectl -n "$NS" rollout restart deployment/docs-rag-api

kubectl -n "$NS" rollout status deployment/docs-rag-web --timeout=5m
kubectl -n "$NS" rollout status deployment/docs-rag-api --timeout=10m

echo
echo "Site: $SITE_URL"
echo "API:  $CHAT_API_URL/health"
