import {
  BadRequestException,
  Body,
  Controller,
  Get,
  Post,
  Request,
  Res,
  UsePipes
} from '@nestjs/common'
import { FastifyReply } from 'fastify'
import { Readable } from 'stream'
import { ZodValidation } from '@/components'
import type { AgentUploadedFile } from './model'
import { AgentService } from './service'
import {
  AgentChatVali,
  AgentDeleteVali,
  AgentFileFieldsVali,
  AgentIngestTextVali,
  AgentSearchVali
} from './validator'

@Controller('agent')
export class AgentController {
  private readonly maxFileSize = 50 * 1024 * 1024

  constructor(private readonly agentService: AgentService) {}

  @Get('status')
  async status() {
    const data = await this.agentService.status()
    return { code: '1', data, msg: 'RAG Agent 状态查询成功' }
  }

  @Post('chat')
  @UsePipes(new ZodValidation(AgentChatVali))
  async chat(@Body() body: import('zod').infer<typeof AgentChatVali>) {
    const data = await this.agentService.chat(body)
    return { code: '1', data, msg: '回答生成成功' }
  }

  @Post('chat/stream')
  @UsePipes(new ZodValidation(AgentChatVali))
  async chatStream(
    @Body() body: import('zod').infer<typeof AgentChatVali>,
    @Res() reply: FastifyReply
  ) {
    const abortController = new AbortController()
    reply.raw.once('close', () => abortController.abort())

    const upstream = await this.agentService.chatStream(
      body,
      abortController.signal
    )
    reply.hijack()
    reply.raw.writeHead(upstream.status, {
      'Content-Type':
        upstream.headers.get('content-type') ||
        'text/event-stream; charset=utf-8',
      'Cache-Control': 'no-cache, no-transform',
      Connection: 'keep-alive',
      'X-Accel-Buffering': 'no'
    })

    const stream = Readable.fromWeb(upstream.body as any)
    stream.on('error', (error) => {
      abortController.abort()
      reply.raw.destroy(error)
    })
    stream.pipe(reply.raw)
  }

  @Post('search')
  @UsePipes(new ZodValidation(AgentSearchVali))
  async search(@Body() body: import('zod').infer<typeof AgentSearchVali>) {
    const data = await this.agentService.search(body)
    return { code: '1', data, msg: '知识库检索成功' }
  }

  @Post('documents/ingest-text')
  @UsePipes(new ZodValidation(AgentIngestTextVali))
  async ingestText(
    @Body() body: import('zod').infer<typeof AgentIngestTextVali>
  ) {
    const data = await this.agentService.ingestText(body)
    return { code: '1', data, msg: '知识文本入库成功' }
  }

  @Post('documents/ingest')
  async ingestFile(@Request() request: any) {
    const { fields, file } = await this.readMultipart(request)
    const parsed = AgentFileFieldsVali.safeParse(fields)
    if (!parsed.success) {
      throw new BadRequestException(
        parsed.error.issues.map((item) => item.message)
      )
    }
    const data = await this.agentService.ingestFile(parsed.data, file)
    return { code: '1', data, msg: '文件解析并入库成功' }
  }

  @Post('documents/analyze')
  async analyzeFile(@Request() request: any) {
    const { file } = await this.readMultipart(request, false)
    const data = await this.agentService.analyzeFile(file)
    return { code: '1', data, msg: '文件解析成功' }
  }

  @Post('documents/delete')
  @UsePipes(new ZodValidation(AgentDeleteVali))
  async deleteDocument(
    @Body() body: import('zod').infer<typeof AgentDeleteVali>
  ) {
    const data = await this.agentService.deleteDocument(body)
    return { code: '1', data, msg: '知识文档删除成功' }
  }

  private async readMultipart(
    request: any,
    includeFields = true
  ): Promise<{ fields: Record<string, string>; file: AgentUploadedFile }> {
    const fields: Record<string, string> = {}
    let file: AgentUploadedFile | null = null
    const parts = request.parts({
      limits: {
        files: 1,
        fields: 12,
        parts: 13,
        fileSize: this.maxFileSize
      }
    })

    for await (const part of parts) {
      if (part.type === 'file') {
        if (file) {
          throw new BadRequestException('一次只能上传一个文件')
        }
        const buffer = await part.toBuffer()
        file = {
          buffer,
          fileName: part.filename || 'upload.bin',
          contentType: part.mimetype || 'application/octet-stream'
        }
      } else if (includeFields) {
        fields[part.fieldname] = String(part.value)
      }
    }

    if (!file) {
      throw new BadRequestException('file不能为空')
    }
    return { fields, file }
  }
}
