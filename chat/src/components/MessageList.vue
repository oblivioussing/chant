<template>
  <div ref="listRef" class="message-list">
    <div class="message-list-inner">
      <message-bubble
        v-for="message in messages"
        :key="message.id"
        :message="message"
      />
      <div v-if="typing" class="typing">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import type { ChatMessage } from '@/types/chat'
import MessageBubble from './MessageBubble.vue'

const props = defineProps<{
  messages: ChatMessage[]
  typing: boolean
}>()

const listRef = ref<HTMLElement>()

watch(
  () => [
    props.messages.length,
    props.typing,
    props.messages.length
      ? props.messages[props.messages.length - 1].content.length
      : 0
  ],
  async () => {
    await nextTick()
    listRef.value?.scrollTo({
      top: listRef.value.scrollHeight,
      behavior: 'smooth'
    })
  }
)
</script>

<style scoped lang="scss">
.message-list {
  flex: 1;
  overflow: auto;
  padding: 0 32px;
}

.message-list-inner {
  max-width: 780px;
  margin: 0 auto;
  padding-bottom: 24px;
}

.typing {
  display: flex;
  gap: 5px;
  padding: 22px 0 0 48px;
}

.typing span {
  width: 7px;
  height: 7px;
  background: var(--ds-muted-light);
  border-radius: 50%;
  animation: blink 1.2s infinite ease-in-out;
}

.typing span:nth-child(2) {
  animation-delay: 0.15s;
}

.typing span:nth-child(3) {
  animation-delay: 0.3s;
}

@keyframes blink {
  0%,
  70%,
  100% {
    opacity: 0.35;
    transform: translateY(0);
  }
  35% {
    opacity: 1;
    transform: translateY(-3px);
  }
}
</style>
