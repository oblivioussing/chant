# syntax=docker/dockerfile:1.7
FROM node:24-bookworm-slim AS build

ARG PNPM_VERSION=11.9.0
ENV PNPM_HOME=/pnpm
ENV PATH=$PNPM_HOME:$PATH
ENV MY_SQL_URL=mysql://build:build@127.0.0.1:3306/chant
ENV REDIS_URL=redis://127.0.0.1:6379/0
ENV SECRET_KEY=build-only

RUN npm install --global "pnpm@${PNPM_VERSION}"

WORKDIR /app/server
COPY server/package.json server/pnpm-lock.yaml server/prisma7.config.ts ./
COPY server/prisma ./prisma
RUN pnpm install --frozen-lockfile

COPY server ./
RUN pnpm exec nest build --config tsconfig.build.json

FROM node:24-bookworm-slim AS runtime

ENV NODE_ENV=production
ENV TZ=Asia/Shanghai

WORKDIR /app/server
COPY --from=build --chown=node:node /app/server/package.json ./package.json
COPY --from=build --chown=node:node /app/server/node_modules ./node_modules
COPY --from=build --chown=node:node /app/server/dist ./dist
COPY --from=build --chown=node:node /app/server/prisma ./prisma

RUN mkdir -p logs && chown -R node:node logs

USER node
EXPOSE 7000

CMD ["node", "dist/main.js"]
