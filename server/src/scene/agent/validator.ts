import { z } from 'zod'
import type { AgentMessageRole } from './model'

const MessageVali = z.object({
  role: z.enum(['user', 'assistant'] satisfies AgentMessageRole[]),
  content: z.string().trim().min(1, '消息内容不能为空').max(100_000)
})

const FilterVali = z.object({
  knowledgeBaseIds: z
    .array(z.string().trim().min(1).max(128))
    .max(50)
    .default([]),
  documentIds: z.array(z.string().trim().min(1).max(128)).max(100).default([]),
  sourceTypes: z.array(z.string().trim().min(1).max(64)).max(50).default([]),
  topK: z.coerce.number().int().min(1).max(30).optional()
})

export const AgentChatVali = FilterVali.extend({
  question: z.string().trim().min(1, '问题不能为空').max(20_000),
  history: z.array(MessageVali).max(100).default([])
})

export const AgentSearchVali = FilterVali.extend({
  query: z.string().trim().min(1, '检索内容不能为空').max(20_000)
})

export const AgentIngestTextVali = z.object({
  knowledgeBaseId: z.string().trim().min(1).max(128).optional(),
  documentId: z.string().trim().min(1).max(128),
  fileId: z.string().trim().max(128).optional(),
  fileName: z.string().trim().max(255).default(''),
  sourceType: z.string().trim().min(1).max(64).default('server'),
  tags: z.array(z.string().trim().min(1).max(64)).max(32).default([]),
  content: z.string().min(1, '入库内容不能为空').max(5_000_000)
})

export const AgentDeleteVali = z.object({
  documentId: z.string().trim().min(1, 'documentId不能为空').max(128)
})

export const AgentFileFieldsVali = z.object({
  knowledgeBaseId: z.string().trim().min(1).max(128).optional(),
  documentId: z.string().trim().min(1).max(128).optional(),
  fileId: z.string().trim().max(128).optional(),
  sourceType: z.string().trim().min(1).max(64).default('file'),
  tags: z.string().trim().max(2_000).default('')
})
