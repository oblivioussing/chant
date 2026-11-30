# syntax=docker/dockerfile:1.7
FROM node:24-bookworm-slim AS build

ARG PNPM_VERSION=11.9.0
ENV PNPM_HOME=/pnpm
ENV PATH=$PNPM_HOME:$PATH

RUN npm install --global "pnpm@${PNPM_VERSION}"

WORKDIR /app
COPY chat/package.json chat/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY chat ./
RUN pnpm build:prod

FROM nginx:stable-alpine AS runtime

COPY deploy/nginx/spa.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
