# Build from the repo root: docker build -f frontend/Dockerfile .
FROM node:22-alpine AS builder

WORKDIR /app
ENV ELECTRON_SKIP_BINARY_DOWNLOAD=1
RUN npm install -g pnpm@10.34.10
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY frontend/package.json frontend/
RUN pnpm install --frozen-lockfile --filter web
COPY frontend frontend
RUN pnpm --filter web run build

# ── Production stage ──────────────────────────────────────────
FROM nginx:alpine

COPY --from=builder /app/frontend/dist /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
