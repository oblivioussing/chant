# Chant RAG Agent

`agent/` 是 Chant 的 Python AI 服务，和 `admin/`、`chat/`、`server/` 平级。
它负责文件/图片解析、文本切分、Embedding、Alibaba Cloud DashVector 入库、
混合过滤检索、引用生成和 RAG 流式聊天。

## 职责边界

- `admin`：上传和管理知识文件。
- `server`：鉴权、文件存储、权限、任务与 MySQL 业务数据，编排所有 Agent 调用。
- `chat`：只和 `server` 通信，不直接访问本服务。
- `agent`：不承载业务权限来源；每次请求必须携带 `tenant_id`、知识库范围和会话历史。

推荐调用链：

```text
admin/chat -> server -> agent -> DashVector / Embedding / LLM / Vision
```

## 快速启动

要求 Python 3.11+。

```powershell
cd C:\Project\Code\chant\agent
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
Copy-Item .env.example .env
# 编辑 .env，填入 DashVector、Embedding、Chat 和可选的 Vision 凭证
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Swagger: <http://127.0.0.1:8000/docs>

Docker:

```powershell
cd C:\Project\Code\chant
docker compose up -d --build agent
```

## 必需配置

| 配置 | 用途 |
| --- | --- |
| `DASHVECTOR_API_KEY` | DashVector API Key |
| `DASHVECTOR_ENDPOINT` | DashVector Cluster Endpoint |
| `DASHVECTOR_COLLECTION` | Collection 名，默认 `chant_documents` |
| `DASHVECTOR_DIMENSIONS` | Collection 维度，默认 1024 |
| `EMBEDDING_API_KEY` | 阿里云百炼 Embedding 凭证 |
| `EMBEDDING_BASE_URL` | 默认百炼 OpenAI 兼容地址 |
| `EMBEDDING_MODEL` | 默认 `text-embedding-v4` |
| `CHAT_API_KEY` | DeepSeek 或任意 OpenAI 兼容聊天模型凭证 |
| `CHAT_BASE_URL` | 默认 `https://api.deepseek.com/v1` |
| `CHAT_MODEL` | 默认 `deepseek-chat` |
| `MAX_CONTEXT_CHARS` | 拼接历史与资料的上下文上限，默认 40000 字符 |

图片和扫描件还需要配置 `VISION_API_KEY`、`VISION_BASE_URL`、`VISION_MODEL`。

`DASHVECTOR_DIMENSIONS` 和 `EMBEDDING_DIMENSIONS` 必须一致，并与已有
Collection 的维度一致。小于 1 或启动后不一致会明确报错。

## API

所有 `/v1/**` 接口都要求内部凭证：

```http
Authorization: Bearer <INTERNAL_API_TOKEN>
```

也接受 `X-Internal-Token`。开发环境可以留空，但生产环境必须配置。

### 健康检查

```http
GET /health
GET /ready
```

`/health` 只表示进程存活；`/ready` 返回缺失的模型配置，不访问外部服务。

### 文件解析并入库

`POST /v1/documents/ingest`，`multipart/form-data`：

- `file`：PDF、Word、Excel、CSV、文本或图片。
- `tenant_id`：企业/租户范围，必填。
- `knowledge_base_id`：知识库范围，必填。
- `document_id`：稳定业务文档 ID；重复入库会先删除旧 chunk，再写入新 chunk。
- `file_id`：server 文件表 ID，可选。
- `source_type`：例如 `file`、`contract`、`drawing`。
- `tags`：逗号分隔或 JSON 字符串数组。

### 只解析不写向量库

`POST /v1/documents/analyze`，上传字段同上，只返回提取出的文本和页码。

### MySQL 等结构化数据入库

`POST /v1/documents/ingest-text`：

```json
{
  "metadata": {
    "tenant_id": "default",
    "knowledge_base_id": "mysql-orders",
    "document_id": "order:DD20260001",
    "file_id": null,
    "file_name": "订单 DD20260001",
    "source_type": "mysql",
    "tags": ["order", "2026"]
  },
  "content": "订单号：DD20260001\n客户：...\n金额：..."
}
```

动态业务数据优先由 `server` 查询并转成可读文本后入库；精确数字、状态和权限
仍以 MySQL 为准。RAG 不应代替业务数据库查询。

### 检索调试

`POST /v1/retrieval/search`：

```json
{
  "query": "客户要求什么时候交货？",
  "filters": {
    "tenant_id": "default",
    "knowledge_base_ids": ["mysql-orders"],
    "document_ids": [],
    "source_types": []
  },
  "top_k": 6
}
```

### RAG 聊天

`POST /v1/chat/stream`，返回 SSE：

- `event: status`：检索或生成状态。
- `event: sources`：引用资料列表。
- `event: delta`：模型增量文本。
- `event: done`：本次完成。
- `event: error`：错误信息。

请求示例：

```json
{
  "question": "这个订单的付款条件是什么？",
  "filters": {
    "tenant_id": "default",
    "knowledge_base_ids": ["mysql-orders"],
    "document_ids": ["order:DD20260001"],
    "source_types": ["mysql"]
  },
  "history": [
    {"role": "user", "content": "我在看 DD20260001"},
    {"role": "assistant", "content": "好的。"}
  ],
  "top_k": 6
}
```

`POST /v1/chat` 是相同的非流式接口，便于测试或短消息场景。

### 删除文档

`POST /v1/documents/delete`：

```json
{"tenant_id": "default", "document_id": "order:DD20260001"}
```

## RAG 策略

1. 文件解析保留 PDF 页码和 Office 表格结构。
2. 扫描 PDF 或图片交给可配置的视觉模型，提取文字、表格和数值。
3. 文本按字符窗口与自然分隔符切分，带 overlap。
4. Embedding 使用阿里云百炼 `text-embedding-v4` OpenAI 兼容接口。
5. DashVector 存储向量、正文和权限过滤字段；Collection 使用 Schema Free。
6. 查询时先按 `tenant_id`、`knowledge_base_id`、`document_id`、`source_type`
   强制过滤，再做向量召回。
7. 候选结果使用向量分数和本地词法重合度轻量重排，兼顾中文关键词。
8. 聊天模型只能基于检索资料回答，并输出编号引用；资料不足时必须明确说明。

## 与 NestJS 对接

详见 [docs/nestjs-integration.md](docs/nestjs-integration.md)。`server` 应负责：

- 决定当前用户可访问的 `tenant_id` 和 `knowledge_base_id`。
- 保存原始文件并生成稳定 `file_id/document_id`。
- 把 Agent 的 `sources` 与聊天消息一起写入 MySQL。
- 将 Agent SSE 原样转发给 `chat`，同时保存最终回答。
- 对 `agent` 使用内网地址，不把 Bearer Token 暴露给浏览器。

## 当前实现的范围

- 同步解析和入库：适合单文件 50 MB 以内的常规业务资料。
- 长视频、超大 PDF、批量历史数据回填建议后续增加 Redis 任务队列和独立 Worker。
- 图片解析依赖视觉模型；未配置时会返回明确的 503，不会静默跳过图片。

