import type { Conversation, Suggestion } from '@/types/chat'

export const suggestions: Suggestion[] = [
  {
    id: '1',
    icon: 'search',
    title: '业务查询',
    description: '最近有哪些待处理的业务事项？'
  },
  {
    id: '2',
    icon: 'chat',
    title: '文档问答',
    description: '请总结当前知识库中的重点规则。'
  },
  {
    id: '3',
    icon: 'code',
    title: '数据分析',
    description: '帮我梳理本月交易和提成数据。'
  },
  {
    id: '4',
    icon: 'book',
    title: '流程说明',
    description: '请说明销售提成的计算规则。'
  }
]

export const initialConversations: Conversation[] = []
