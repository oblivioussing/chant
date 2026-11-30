# NestJS 对接说明

当前仓库已提供 `server/src/scene/agent`，浏览器和后台业务只访问 NestJS，
不会接触 Agent 的内部凭证。

## 1. 环境变量

`server/env/.env.*`：

```dotenv
AGENT_BASE_URL=http://127.0.0.1:8000
AGENT_INTERNAL_TOKEN=
AGENT_TENANT_PREFIX=org:
AGENT_KNOWLEDGE_BASE_IDS=default
```

`agent/.env`：

```dotenv
APP_ENV=production
INTERNAL_API_TOKEN=与 server 的 AGENT_INTERNAL_TOKEN 保持一致
```

开发环境可以两边都留空；生产环境必须设置相同的长随机 Token。

## 2. 租户和知识库范围

NestJS 根据登录用户重新计算检索范围：

- `tenant_id = AGENT_TENANT_PREFIX + user.orgId`。
- 默认知识库来自 `AGENT_KNOWLEDGE_BASE_IDS`。
- 请求可以缩小知识库范围，但不能选择白名单以外的知识库。
- 浏览器传入的知识库 ID 不会被直接信任。

当前数据库没有独立的文档 ACL 表，因此文档级隔离边界是组织租户。增加文档
ACL 后，应在 `AgentService.scope()` 中继续计算允许的 `document_ids`。

## 3. server 对外接口

所有接口沿用 Chant 的 `token` 请求头和 `{ code, data, msg }` 响应结构：

```text
GET  /chant/agent/status
POST /chant/agent/chat
POST /chant/agent/chat/stream
POST /chant/agent/search
POST /chant/agent/documents/ingest-text
POST /chant/agent/documents/ingest
POST /chant/agent/documents/analyze
POST /chant/agent/documents/delete
```

聊天请求：

```json
{
  "question": "这个订单的付款条件是什么？",
  "history": [
    { "role": "user", "content": "我在看 DD20260001" },
    { "role": "assistant", "content": "好的。" }
  ],
  "knowledgeBaseIds": ["default"],
  "documentIds": ["order:DD20260001"],
  "sourceTypes": ["mysql"],
  "topK": 6
}
```

`chat/stream` 直接转发 Agent 的 SSE：

```text
event: status
event: sources
event: delta
event: done
event: error
```

## 4. 数据同步

- 结构化业务数据由 server 查询并转成自然语言，调用
  `documents/ingest-text`。精确金额、状态和权限仍以 MySQL 为准。
- 上传文件调用 `documents/ingest`，server 将 multipart 文件转发给 Agent。
- `documentId` 使用稳定业务键；相同 ID 重新入库会覆盖旧切片。
- 删除源数据时同步调用 `documents/delete`。

## 5. 前端

`chat` 默认请求同源 `/chant/agent/chat/stream`：

- 与后台同源部署时，读取后台已有 `localStorage['-token']`。
- 独立开发端口可通过 `VITE_API_TOKEN` 提供测试 Token。
- `VITE_API_BASE_URL` 可覆盖 API 根路径。

生产环境应由反向代理将 `/chant` 转发到 NestJS，不能把
`AGENT_INTERNAL_TOKEN` 放进任何 `VITE_*` 变量。
