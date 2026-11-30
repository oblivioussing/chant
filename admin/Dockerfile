# syntax=docker/dockerfile:1.7
FROM node:24-bookworm-slim AS build

ARG PNPM_VERSION=11.9.0
ENV PNPM_HOME=/pnpm
ENV PATH=$PNPM_HOME:$PATH
ENV NODE_OPTIONS=--max-old-space-size=4096

RUN npm install --global "pnpm@${PNPM_VERSION}"

WORKDIR /app
COPY admin/package.json admin/pnpm-lock.yaml admin/pnpm-workspace.yaml ./
COPY admin/packages/app-base/package.json ./packages/app-base/package.json
COPY admin/packages/chant/package.json ./packages/chant/package.json
RUN pnpm install --frozen-lockfile

COPY admin ./
RUN pnpm --filter @app/base build:prod

FROM nginx:stable-alpine AS runtime

COPY deploy/nginx/spa.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/packages/app-base/dist /usr/share/nginx/html

EXPOSE 80
