# Chant Docker 统一管理

需要先安装并启动 Docker Desktop（Windows）或兼容的 Docker Engine。

根目录的 `compose.yaml` 统一管理四个应用：

| 服务 | 容器端口 | 默认宿主机端口 | 说明 |
| --- | ---: | ---: | --- |
| admin | 80 | 7001 | Vue 管理后台 |
| chat | 80 | 7002 | RAG 聊天前端 |
| server | 7000 | 7000 | NestJS API |
| agent | 8000 | 127.0.0.1:8000 | Python RAG Agent |

admin 和 chat 的 Nginx 会把 `/chant/` 反向代理到 server，因此浏览器不需要
跨域访问，也不会接触 Agent 内部 Token。server 通过 Docker 网络访问
`http://agent:8000`。

## 启动前配置

项目已创建 `agent/.env`。请填写其中的 DashVector、Embedding 和聊天模型凭证；
如果该文件被删除，可重新复制：

```powershell
Copy-Item agent/.env.example agent/.env
```

默认使用 `server/env/.env.dev` 中的 MySQL、Redis 和 Secret 配置。需要切换环境
时，在根目录 `.env` 中修改：

```dotenv
SERVER_ENV_FILE=./server/env/.env.prod
```

生产环境还需要保证两处 Token 相同：

```text
server/env/.env.prod: AGENT_INTERNAL_TOKEN
agent/.env:          INTERNAL_API_TOKEN
```
## 常用命令

```powershell
# 构建并启动全部服务
docker compose up -d --build

# 查看状态
docker compose ps

# 查看全部日志
docker compose logs -f

# 只查看某个服务
docker compose logs -f server
docker compose logs -f agent

# 重启单个服务
docker compose restart server

# 停止并移除容器，保留数据卷
docker compose down

# 同时删除 Agent 存储和 server 日志卷
docker compose down -v
```

访问地址：

```text
管理后台：http://127.0.0.1:7001
聊天前端：http://127.0.0.1:7002
NestJS： http://127.0.0.1:7000/chant
Agent：  http://127.0.0.1:8000/health
```

Agent 仅保留 `agent/Dockerfile`，Compose 配置统一放在根目录。
