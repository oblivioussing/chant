export type Role = 'user' | 'assistant'

export interface ChatMessage {
  id: string
  role: Role
  content: string
  time: string
  sources?: AgentSource[]
}

export interface AgentSource {
  index: number
  chunk_id: string
  document_id: string
  file_name: string
  page_number: number | null
  score: number
}

export interface Conversation {
  id: string
  title: string
  time: string
  group: '今天' | '近7天' | '更早'
  messages: ChatMessage[]
}

export interface Suggestion {
  id: string
  icon: string
  title: string
  description: string
}
