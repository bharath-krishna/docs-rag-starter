# Build from the repo root:
#   docker build -f deploy/docker/website.Dockerfile \
#     --build-arg CHAT_API_URL=https://docs-rag-api.krishb.in \
#     --build-arg SITE_URL=https://docs-rag.krishb.in .
# Docusaurus bakes CHAT_API_URL into the static bundle, so it is a build argument, not a runtime setting.
FROM node:22-alpine AS build
WORKDIR /src
COPY website/package.json website/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY website/ ./
ARG CHAT_API_URL
ARG SITE_URL
ENV CHAT_API_URL=${CHAT_API_URL} SITE_URL=${SITE_URL}
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY deploy/docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/build /usr/share/nginx/html
EXPOSE 8080
