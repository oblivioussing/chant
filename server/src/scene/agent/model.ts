export type AgentMessageRole = 'user' | 'assistant'

export type AgentHistoryMessage = {
  role: AgentMessageRole
  content: string
}

export type AgentCitation = {
  index: number
  chunk_id: string
  document_id: string
  file_name: string
  page_number: number | null
  score: number
}

export type AgentChatResult = {
  answer: string
  citations: AgentCitation[]
}

export type AgentSearchHit = {
  chunk_id: string
  content: string
  score: number
  vector_score: number
  lexical_score: number
  tenant_id: string
  knowledge_base_id: string
  document_id: string
  file_id: string | null
  file_name: string
  source_type: string
  page_number: number | null
  chunk_index: number
  metadata: Record<string, unknown>
}

export type AgentSearchResult = {
  query: string
  hits: AgentSearchHit[]
}

export type AgentIngestResult = {
  tenant_id: string
  knowledge_base_id: string
  document_id: string
  chunks: number
  sections: number
  extracted_chars: number
  collection: string
}

export type AgentAnalyzeResult = {
  file_name: string
  content_type: string
  extracted_chars: number
  sections: Array<{
    content: string
    page_number: number | null
  }>
}

export type AgentStatus = {
  health: {
    status: string
  }
  readiness: {
    status: string
    missing: string[]
    vision_enabled: boolean
    collection: string
  }
}

export type AgentUploadedFile = {
  buffer: Buffer
  fileName: string
  contentType: string
}
