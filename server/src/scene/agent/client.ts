import {
  BadRequestException,
  Injectable,
  ServiceUnavailableException
} from '@nestjs/common'

type AgentFetchOptions = {
  body?: unknown
  signal?: AbortSignal
}

@Injectable()
export class AgentClient {
  private readonly baseUrl = (
    process.env.AGENT_BASE_URL || 'http://127.0.0.1:8000'
  ).replace(/\/+$/, '')
  private readonly token = process.env.AGENT_INTERNAL_TOKEN?.trim() || ''

  async get<T>(path: string, signal?: AbortSignal): Promise<T> {
    return this.requestJson<T>(path, { signal })
  }

  async post<T>(path: string, body: unknown, signal?: AbortSignal): Promise<T> {
    return this.requestJson<T>(path, { body, signal })
  }

  async openStream(
    path: string,
    body: unknown,
    signal?: AbortSignal
  ): Promise<Response> {
    const response = await this.send(path, { body, signal })
    if (!response.ok) {
      await this.throwUpstreamError(response)
    }
    if (!response.body) {
      throw new ServiceUnavailableException('RAG Agent 未返回流式内容')
    }
    return response
  }

  private async requestJson<T>(
    path: string,
    options: AgentFetchOptions
  ): Promise<T> {
    const response = await this.send(path, options)
    if (!response.ok) {
      await this.throwUpstreamError(response)
    }
    return (await response.json()) as T
  }

  private async send(
    path: string,
    options: AgentFetchOptions
  ): Promise<Response> {
    const headers: Record<string, string> = {
      Accept: 'application/json'
    }
    if (this.token) {
      headers.Authorization = `Bearer ${this.token}`
    }

    let body: BodyInit | undefined
    if (options.body instanceof FormData) {
      body = options.body
    } else if (options.body !== undefined) {
      headers['Content-Type'] = 'application/json'
      body = JSON.stringify(options.body)
    }

    try {
      return await fetch(`${this.baseUrl}${path}`, {
        method: body === undefined ? 'GET' : 'POST',
        headers,
        body,
        signal: options.signal
      })
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        throw error
      }
      throw new ServiceUnavailableException(
        `无法连接 RAG Agent（${error instanceof Error ? error.message : 'network error'}）`
      )
    }
  }

  private async throwUpstreamError(response: Response): Promise<never> {
    const raw = await response.text()
    let detail = raw
    try {
      const parsed = JSON.parse(raw)
      detail = parsed.error || parsed.message || raw
    } catch {
      // Keep the raw body for non-JSON upstream errors.
    }
    const message = `RAG Agent 请求失败（${response.status}）：${detail || '无错误详情'}`
    if ([400, 413, 422].includes(response.status)) {
      throw new BadRequestException(message)
    }
    throw new ServiceUnavailableException(message)
  }
}
