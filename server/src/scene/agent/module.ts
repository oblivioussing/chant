import { Module } from '@nestjs/common'
import { AgentClient } from './client'
import { AgentController } from './controller'
import { AgentService } from './service'

@Module({
  controllers: [AgentController],
  exports: [AgentService],
  imports: [],
  providers: [AgentClient, AgentService]
})
export class AgentModule {}
