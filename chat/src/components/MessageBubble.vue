<template>
  <article class="message" :class="message.role">
    <div v-if="message.role === 'assistant'" class="avatar" aria-hidden="true">
      <svg viewBox="0 0 24 24">
        <path
          d="M12 3c2.4 3.1 3.8 5 5.5 7.1A9 9 0 1 1 4.8 5.5C6.5 4.1 8.5 3.4 12 3Z"
          fill="currentColor"
        />
        <circle cx="12" cy="13" r="2.3" fill="#fff" />
      </svg>
    </div>
    <div class="body">
      <div class="content">{{ message.content }}</div>
      <div v-if="message.sources?.length" class="sources">
        <span
          v-for="source in message.sources"
          :key="source.chunk_id"
          class="source"
          :title="source.document_id"
        >
          [{{ source.index }}] {{ source.file_name }}
          <template v-if="source.page_number"
            >· 第 {{ source.page_number }} 页</template
          >
        </span>
      </div>
      <div class="time">{{ message.time }}</div>
    </div>
  </article>
</template>

<script setup lang="ts">
import type { ChatMessage } from '@/types/chat'

defineProps<{
  message: ChatMessage
}>()
</script>

<style scoped lang="scss">
.message {
  display: flex;
  gap: 14px;
  padding: 20px 0;
  border-bottom: 1px solid var(--ds-border);
}

.message.user {
  justify-content: flex-end;
  border-bottom-color: transparent;
}

.message.user .body {
  max-width: 680px;
  color: #fff;
}

.message.user .content {
  padding: 12px 16px;
  background: var(--ds-accent);
  border-radius: 16px 4px 16px 16px;
}

.message.user .time {
  text-align: right;
}

.avatar {
  display: grid;
  flex: none;
  width: 34px;
  height: 34px;
  color: var(--ds-accent);
  background: var(--ds-accent-soft);
  border-radius: 50%;
  place-items: center;
}

.avatar svg {
  width: 26px;
  height: 26px;
}

.body {
  width: min(680px, calc(100% - 48px));
}

.content {
  color: var(--ds-text);
  font-size: 15px;
  line-height: 1.75;
  white-space: pre-wrap;
}

.sources {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 12px;
}

.source {
  max-width: 100%;
  padding: 4px 8px;
  overflow: hidden;
  color: var(--ds-muted);
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
  background: var(--ds-bg);
  border: 1px solid var(--ds-border);
  border-radius: 6px;
}

.time {
  margin-top: 8px;
  color: var(--ds-muted-light);
  font-size: 12px;
}
</style>
