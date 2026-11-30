<template>
  <div class="chat-layout">
    <app-sidebar
      :conversations="conversations"
      :active-id="activeId"
      @new="newChat"
      @select="selectChat"
    />

    <main class="chat-main">
      <header class="chat-header">
        <div class="model">
          <span class="model-dot"></span>
          <span>{{ activeConversation?.title || 'Chant 知识助手' }}</span>
        </div>
        <div class="header-actions">
          <button class="header-button" title="分享">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path
                d="M4 12v7h16v-7M12 3v13M8 8l4-5 4 5"
                fill="none"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </button>
          <button class="header-button" title="更多">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="5" r="1.5" fill="currentColor" />
              <circle cx="12" cy="12" r="1.5" fill="currentColor" />
              <circle cx="12" cy="19" r="1.5" fill="currentColor" />
            </svg>
          </button>
        </div>
      </header>

      <section v-if="showWelcome" class="welcome">
        <div class="welcome-mark">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path
              d="M12 3c2.4 3.1 3.8 5 5.5 7.1A9 9 0 1 1 4.8 5.5C6.5 4.1 8.5 3.4 12 3Z"
              fill="currentColor"
            />
            <circle cx="12" cy="13" r="2.3" fill="#fff" />
          </svg>
        </div>
        <h1>我是 Chant 知识助手</h1>
        <p>我会检索企业知识库，并基于资料给出可追溯的回答。</p>
        <div class="suggestions">
          <button
            v-for="item in suggestions"
            :key="item.id"
            class="suggestion"
            @click="quickAsk(item)"
          >
            <span class="suggestion-icon" :class="item.icon">{{
              iconText(item.icon)
            }}</span>
            <span class="suggestion-copy">
              <strong>{{ item.title }}</strong>
              <small>{{ item.description }}</small>
            </span>
          </button>
        </div>
      </section>

      <message-list
        v-else
        :messages="activeConversation?.messages || []"
        :typing="typing"
      />

      <chat-composer :placeholder="placeholder" @send="send" />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import type {
  AgentSource,
  ChatMessage,
  Conversation,
  Suggestion
} from '@/types/chat'
import { streamAgentChat } from '@/api/agent'
import { initialConversations, suggestions } from '@/data'
import AppSidebar from '@/components/AppSidebar.vue'
import ChatComposer from '@/components/ChatComposer.vue'
import MessageList from '@/components/MessageList.vue'

const conversations = ref<Conversation[]>(
  initialConversations.map((item) => ({
    ...item,
    messages: [...item.messages]
  }))
)
const activeId = ref<string | null>(null)
const typing = ref(false)
let sequence = 100
let activeRequest: AbortController | null = null

const activeConversation = computed(() => {
  return conversations.value.find((item) => item.id === activeId.value) || null
})

const showWelcome = computed(() => !activeConversation.value)
const placeholder = computed(() =>
  showWelcome.value
    ? '向知识库提问'
    : `继续向 ${activeConversation.value?.title || 'Chant 知识助手'} 提问`
)

function newChat() {
  activeRequest?.abort()
  activeRequest = null
  typing.value = false
  activeId.value = null
}

function selectChat(id: string) {
  activeId.value = id
}

function quickAsk(item: Suggestion) {
  const conversation: Conversation = {
    id: `c${sequence++}`,
    title: item.title,
    time: '刚刚',
    group: '今天',
    messages: [
      {
        id: `m${sequence++}`,
        role: 'user',
        content: item.description,
        time: now()
      }
    ]
  }
  conversations.value.unshift(conversation)
  activeId.value = conversation.id
  reply(conversation)
}

function send(content: string) {
  if (!activeConversation.value) {
    const conversation: Conversation = {
      id: `c${sequence++}`,
      title: content.slice(0, 18),
      time: '刚刚',
      group: '今天',
      messages: []
    }
    conversations.value.unshift(conversation)
    activeId.value = conversation.id
  }

  const conversation = activeConversation.value
  if (!conversation) {
    return
  }
  conversation.messages.push({
    id: `m${sequence++}`,
    role: 'user',
    content,
    time: now()
  })
  conversation.title = content.slice(0, 18)
  reply(conversation)
}

async function reply(conversation: Conversation) {
  const question = [...conversation.messages]
    .reverse()
    .find((item) => item.role === 'user')?.content
  if (!question) {
    return
  }

  activeRequest?.abort()
  const controller = new AbortController()
  activeRequest = controller
  const history = conversation.messages
    .slice(0, -1)
    .map((item) => ({ role: item.role, content: item.content }))

  typing.value = true
  let assistant: ChatMessage | null = null
  let sources: AgentSource[] = []

  function ensureAssistant() {
    if (!assistant) {
      assistant = {
        id: `m${sequence++}`,
        role: 'assistant',
        content: '',
        time: now()
      }
      conversation.messages.push(assistant)
    }
    return assistant
  }

  try {
    await streamAgentChat(
      {
        question,
        history
      },
      {
        onSources(items) {
          sources = items
          if (assistant) {
            assistant.sources = sources
          }
        },
        onDelta(content) {
          typing.value = false
          const message = ensureAssistant()
          message.content += content
          message.sources = sources
        },
        onDone() {
          ensureAssistant()
        }
      },
      controller.signal
    )
    if (!assistant) {
      const message = ensureAssistant()
      message.content = '当前没有生成可展示的回答，请稍后重试。'
    }
  } catch (error) {
    if (controller.signal.aborted) {
      return
    }
    const message = ensureAssistant()
    message.content = `请求知识库失败：${error instanceof Error ? error.message : '未知错误'}`
  } finally {
    if (activeRequest === controller) {
      activeRequest = null
      typing.value = false
    }
  }
}

function iconText(icon: string) {
  const map: Record<string, string> = {
    search: '⌕',
    chat: '✦',
    code: '⌘',
    book: '▤'
  }
  return map[icon] || '·'
}

function now() {
  return new Date().toTimeString().slice(0, 5)
}
</script>

<style scoped lang="scss">
.chat-layout {
  display: flex;
  height: 100%;
}

.chat-main {
  display: flex;
  flex: 1;
  min-width: 0;
  flex-direction: column;
  background: var(--ds-bg);
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 56px;
  padding: 0 20px;
  background: var(--ds-surface);
  border-bottom: 1px solid var(--ds-border);
}

.model {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--ds-text-strong);
  font-size: 15px;
  font-weight: 600;
}

.model-dot {
  width: 9px;
  height: 9px;
  background: var(--ds-accent);
  border-radius: 50%;
  box-shadow: 0 0 0 4px var(--ds-accent-soft);
}

.header-actions {
  display: flex;
  gap: 4px;
}

.header-button {
  display: grid;
  width: 34px;
  height: 34px;
  color: var(--ds-muted);
  background: transparent;
  border-radius: 8px;
  place-items: center;
}

.header-button:hover {
  color: var(--ds-text);
  background: var(--ds-bg);
}

.header-button svg {
  width: 19px;
  height: 19px;
}

.welcome {
  flex: 1;
  overflow: auto;
  padding: 64px 32px 24px;
  text-align: center;
}

.welcome-mark {
  display: grid;
  width: 54px;
  height: 54px;
  margin: 0 auto 22px;
  color: var(--ds-accent);
  background: var(--ds-accent-soft);
  border-radius: 18px;
  place-items: center;
}

.welcome-mark svg {
  width: 40px;
  height: 40px;
}

.welcome h1 {
  margin: 0;
  color: var(--ds-text-strong);
  font-size: 26px;
  letter-spacing: -0.4px;
}

.welcome p {
  margin: 12px 0 34px;
  color: var(--ds-muted);
  font-size: 15px;
}

.suggestions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  max-width: 720px;
  margin: 0 auto;
  text-align: left;
}

.suggestion {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
  color: var(--ds-text);
  background: var(--ds-surface);
  border: 1px solid var(--ds-border);
  border-radius: 12px;
}

.suggestion:hover {
  border-color: rgba(77, 107, 254, 0.35);
  box-shadow: var(--ds-shadow);
}

.suggestion-icon {
  display: grid;
  width: 36px;
  height: 36px;
  color: var(--ds-accent);
  font-size: 18px;
  font-weight: 700;
  background: var(--ds-accent-soft);
  border-radius: 10px;
  place-items: center;
}

.suggestion-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.suggestion-copy strong {
  color: var(--ds-text-strong);
  font-size: 14px;
}

.suggestion-copy small {
  color: var(--ds-muted);
  font-size: 12px;
}

@media (max-width: 760px) {
  .suggestions {
    grid-template-columns: 1fr;
  }
}
</style>
