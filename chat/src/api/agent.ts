import type { AgentSource, Role } from '@/types/chat'

type AgentChatRequest = {
  question: string
  history: Array<{
    role: Role
    content: string
  }>
  knowledgeBaseIds?: string[]
  documentIds?: string[]
  sourceTypes?: string[]
  topK?: number
}

type StreamHandlers = {
  onSources?: (sources: AgentSource[]) => void
  onDelta?: (content: string) => void
  onStatus?: (message: string) => void
  onDone?: () => void
}

type ServerResult = {
  code?: string
  msg?: string
}

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL || '/chant').replace(
  /\/+$/,
  ''
)

export async function streamAgentChat(
  request: AgentChatRequest,
  handlers: StreamHandlers,
  signal?: AbortSignal
) {
  const token = import.meta.env.VITE_API_TOKEN || getStoredToken()
  const headers: Record<string, string> = {
    Accept: 'text/event-stream',
    'Content-Type': 'application/json'
  }
  if (token) {
    headers.token = token
  }

  const response = await fetch(`${apiBaseUrl}/agent/chat/stream`, {
    method: 'POST',
    headers,
    body: JSON.stringify(request),
    signal
  })

  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    const result = (await response.json()) as ServerResult
    throw new Error(result.msg || 'RAG Agent 调用失败')
  }
  if (!response.ok || !response.body) {
    throw new Error(`RAG Agent 调用失败（${response.status}）`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    buffer += decoder.decode(value, { stream: !done }).replace(/\r\n/g, '\n')
    let boundary = buffer.indexOf('\n\n')
    while (boundary >= 0) {
      dispatchEvent(buffer.slice(0, boundary), handlers)
      buffer = buffer.slice(boundary + 2)
      boundary = buffer.indexOf('\n\n')
    }
    if (done) {
      if (buffer.trim()) {
        dispatchEvent(buffer, handlers)
      }
      break
    }
  }
}

function dispatchEvent(block: string, handlers: StreamHandlers) {
  let event = 'message'
  const data: string[] = []
  for (const line of block.split('\n')) {
    if (line.startsWith('event:')) {
      event = line.slice(6).trim()
    } else if (line.startsWith('data:')) {
      data.push(line.slice(5).trimStart())
    }
  }
  if (!data.length) {
    return
  }

  const payload = parseJson(data.join('\n'))
  if (event === 'sources') {
    handlers.onSources?.(Array.isArray(payload.items) ? payload.items : [])
  } else if (event === 'delta') {
    handlers.onDelta?.(String(payload.content || ''))
  } else if (event === 'status') {
    handlers.onStatus?.(String(payload.message || ''))
  } else if (event === 'done') {
    handlers.onDone?.()
  } else if (event === 'error') {
    throw new Error(String(payload.message || 'RAG Agent 生成回答失败'))
  }
}

function parseJson(value: string): Record<string, any> {
  try {
    return JSON.parse(value)
  } catch {
    return {}
  }
}

function getStoredToken() {
  return (
    localStorage.getItem('-token') ||
    localStorage.getItem('token') ||
    sessionStorage.getItem('-token') ||
    sessionStorage.getItem('token') ||
    ''
  )
}
