import {
  BadRequestException,
  Injectable,
  ServiceUnavailableException
} from '@nestjs/common'
import { prisma, BaseService } from '@/share'
import { AgentClient } from './client'
import {
  type AgentAnalyzeResult,
  type AgentChatResult,
  type AgentIngestResult,
  type AgentSearchResult,
  type AgentStatus,
  type AgentUploadedFile
} from './model'
import type {
  AgentChatVali,
  AgentDeleteVali,
  AgentFileFieldsVali,
  AgentIngestTextVali,
  AgentSearchVali
} from './validator'

type ChatInput = import('zod').infer<typeof AgentChatVali>
type SearchInput = import('zod').infer<typeof AgentSearchVali>
type IngestTextInput = import('zod').infer<typeof AgentIngestTextVali>
type DeleteInput = import('zod').infer<typeof AgentDeleteVali>
type FileFieldsInput = import('zod').infer<typeof AgentFileFieldsVali>

type AgentScope = {
  tenantId: string
  knowledgeBaseIds: string[]
}

@Injectable()
export class AgentService extends BaseService {
  constructor(private readonly client: AgentClient) {
    super()
  }

  async status(): Promise<AgentStatus> {
    const [health, readiness] = await Promise.all([
      this.client.get<AgentStatus['health']>('/health'),
      this.client.get<AgentStatus['readiness']>('/ready')
    ])
    return { health, readiness }
  }

  async chat(input: ChatInput): Promise<AgentChatResult> {
    const scope = await this.scope(input.knowledgeBaseIds)
    return this.client.post<AgentChatResult>(
      '/v1/chat',
      this.chatPayload(input, scope)
    )
  }

  async chatStream(input: ChatInput, signal?: AbortSignal): Promise<Response> {
    const scope = await this.scope(input.knowledgeBaseIds)
    return this.client.openStream(
      '/v1/chat/stream',
      this.chatPayload(input, scope),
      signal
    )
  }

  async search(input: SearchInput): Promise<AgentSearchResult> {
    const scope = await this.scope(input.knowledgeBaseIds)
    return this.client.post<AgentSearchResult>('/v1/retrieval/search', {
      query: input.query,
      filters: this.filters(input, scope),
      top_k: input.topK
    })
  }

  async ingestText(input: IngestTextInput): Promise<AgentIngestResult> {
    const scope = await this.scope(
      input.knowledgeBaseId ? [input.knowledgeBaseId] : []
    )
    return this.client.post<AgentIngestResult>('/v1/documents/ingest-text', {
      metadata: {
        tenant_id: scope.tenantId,
        knowledge_base_id: scope.knowledgeBaseIds[0],
        document_id: input.documentId,
        file_id: input.fileId || null,
        file_name: input.fileName,
        source_type: input.sourceType,
        tags: input.tags
      },
      content: input.content
    })
  }

  async ingestFile(
    fields: FileFieldsInput,
    file: AgentUploadedFile
  ): Promise<AgentIngestResult> {
    const scope = await this.scope(
      fields.knowledgeBaseId ? [fields.knowledgeBaseId] : []
    )
    const form = new FormData()
    form.set('tenant_id', scope.tenantId)
    form.set('knowledge_base_id', scope.knowledgeBaseIds[0])
    if (fields.documentId) {
      form.set('document_id', fields.documentId)
    }
    if (fields.fileId) {
      form.set('file_id', fields.fileId)
    }
    form.set('source_type', fields.sourceType)
    if (fields.tags) {
      form.set('tags', fields.tags)
    }
    form.set(
      'file',
      new Blob([new Uint8Array(file.buffer)], { type: file.contentType }),
      file.fileName
    )
    return this.client.post<AgentIngestResult>('/v1/documents/ingest', form)
  }

  async analyzeFile(file: AgentUploadedFile): Promise<AgentAnalyzeResult> {
    const form = new FormData()
    form.set(
      'file',
      new Blob([new Uint8Array(file.buffer)], { type: file.contentType }),
      file.fileName
    )
    return this.client.post<AgentAnalyzeResult>('/v1/documents/analyze', form)
  }

  async deleteDocument(
    input: DeleteInput
  ): Promise<{ deleted_chunks: number }> {
    const scope = await this.scope()
    return this.client.post<{ deleted_chunks: number }>(
      '/v1/documents/delete',
      {
        tenant_id: scope.tenantId,
        document_id: input.documentId
      }
    )
  }

  private chatPayload(input: ChatInput, scope: AgentScope) {
    return {
      question: input.question,
      filters: this.filters(input, scope),
      history: input.history.map((item) => ({
        role: item.role,
        content: item.content
      })),
      top_k: input.topK
    }
  }

  private filters(
    input: { documentIds: string[]; sourceTypes: string[] },
    scope: AgentScope
  ) {
    return {
      tenant_id: scope.tenantId,
      knowledge_base_ids: scope.knowledgeBaseIds,
      document_ids: input.documentIds,
      source_types: input.sourceTypes
    }
  }

  private async scope(
    requestedKnowledgeBaseIds: string[] = []
  ): Promise<AgentScope> {
    const userId = this.getUserId()
    const user = userId
      ? await prisma.user.findUnique({
          select: { orgId: true },
          where: { id: userId }
        })
      : null
    if (!user?.orgId) {
      throw new ServiceUnavailableException('无法确定当前用户的知识库租户')
    }

    const allowed = this.allowedKnowledgeBaseIds()
    const requested = Array.from(new Set(requestedKnowledgeBaseIds))
    const disallowed = requested.filter((item) => !allowed.includes(item))
    if (disallowed.length) {
      throw new BadRequestException(`无权访问知识库：${disallowed.join(', ')}`)
    }

    const prefix = process.env.AGENT_TENANT_PREFIX?.trim() || 'org:'
    return {
      tenantId: `${prefix}${user.orgId}`,
      knowledgeBaseIds: requested.length ? requested : allowed
    }
  }

  private allowedKnowledgeBaseIds() {
    const ids = (process.env.AGENT_KNOWLEDGE_BASE_IDS || 'default')
      .split(',')
      .map((item) => item.trim())
      .filter(Boolean)
    if (!ids.length) {
      throw new ServiceUnavailableException('AGENT_KNOWLEDGE_BASE_IDS 未配置')
    }
    return Array.from(new Set(ids))
  }
}
