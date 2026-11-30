<template>
  <aside class="sidebar">
    <div class="brand">
      <div class="brand-mark">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path
            d="M12 3c2.4 3.1 3.8 5 5.5 7.1A9 9 0 1 1 4.8 5.5C6.5 4.1 8.5 3.4 12 3Z"
            fill="currentColor"
          />
          <circle cx="12" cy="13" r="2.3" fill="#fff" />
        </svg>
      </div>
      <span class="brand-name">Chant 知识助手</span>
    </div>

    <button class="new-chat" @click="$emit('new')">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path
          d="M12 5v14M5 12h14"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
        />
      </svg>
      开启新对话
    </button>

    <label class="search">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <circle
          cx="11"
          cy="11"
          r="7"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        />
        <path
          d="m16.2 16.2 4 4"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
        />
      </svg>
      <input v-model="keyword" type="text" placeholder="搜索对话" />
    </label>

    <div class="conversations">
      <template v-for="group in groups" :key="group">
        <div v-if="grouped[group].length" class="group-label">{{ group }}</div>
        <button
          v-for="item in grouped[group]"
          :key="item.id"
          class="conversation"
          :class="{ active: item.id === activeId }"
          @click="$emit('select', item.id)"
        >
          <svg class="chat-icon" viewBox="0 0 24 24" aria-hidden="true">
            <path
              d="M5 5.5A2.5 2.5 0 0 1 7.5 3h9A2.5 2.5 0 0 1 19 5.5V14a2.5 2.5 0 0 1-2.5 2.5H9l-4 4V5.5Z"
              fill="none"
              stroke="currentColor"
              stroke-width="1.7"
              stroke-linejoin="round"
            />
          </svg>
          <span class="conversation-title">{{ item.title }}</span>
          <span class="conversation-time">{{ item.time }}</span>
        </button>
      </template>
    </div>

    <div class="sidebar-footer">
      <div class="profile">
        <span class="avatar">C</span>
        <span class="profile-name">Chant 用户</span>
      </div>
      <button class="icon-button" title="设置">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <circle
            cx="12"
            cy="12"
            r="3"
            fill="none"
            stroke="currentColor"
            stroke-width="1.8"
          />
          <path
            d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M18.7 5.3l-2.1 2.1M7.4 16.6l-2.1 2.1"
            stroke="currentColor"
            stroke-width="1.8"
            stroke-linecap="round"
          />
        </svg>
      </button>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import type { Conversation } from '@/types/chat'

const props = defineProps<{
  conversations: Conversation[]
  activeId: string | null
}>()

defineEmits<{
  new: []
  select: [id: string]
}>()

const keyword = ref('')

const groups = ['今天', '近7天', '更早'] as const

const filtered = computed(() => {
  const word = keyword.value.trim().toLowerCase()
  if (!word) {
    return props.conversations
  }
  return props.conversations.filter((item) =>
    item.title.toLowerCase().includes(word)
  )
})

const grouped = computed(() => {
  return groups.reduce<Record<string, Conversation[]>>((acc, group) => {
    acc[group] = filtered.value.filter((item) => item.group === group)
    return acc
  }, {})
})
</script>

<style scoped lang="scss">
.sidebar {
  display: flex;
  flex-direction: column;
  width: 260px;
  min-width: 260px;
  height: 100%;
  padding: 12px;
  background: var(--ds-sidebar);
  border-right: 1px solid var(--ds-border);
}

.brand {
  display: flex;
  align-items: center;
  gap: 9px;
  height: 40px;
  padding: 0 6px;
}

.brand-mark {
  display: grid;
  width: 30px;
  height: 30px;
  color: var(--ds-accent);
  place-items: center;
}

.brand-mark svg {
  width: 30px;
  height: 30px;
}

.brand-name {
  color: var(--ds-text-strong);
  font-size: 17px;
  font-weight: 700;
  letter-spacing: -0.2px;
}

.new-chat {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  width: 100%;
  height: 42px;
  margin: 12px 0 10px;
  color: var(--ds-accent);
  font-size: 14px;
  font-weight: 600;
  background: var(--ds-surface);
  border: 1px solid var(--ds-border);
  border-radius: 10px;
  transition:
    background 0.16s ease,
    border-color 0.16s ease;
}

.new-chat:hover {
  background: var(--ds-accent-soft);
  border-color: rgba(77, 107, 254, 0.35);
}

.new-chat svg {
  width: 17px;
  height: 17px;
}

.search {
  display: flex;
  align-items: center;
  gap: 7px;
  height: 36px;
  padding: 0 10px;
  color: var(--ds-muted);
  background: transparent;
  border: 1px solid transparent;
  border-radius: 9px;
}

.search:focus-within {
  background: var(--ds-surface);
  border-color: var(--ds-border);
}

.search svg {
  width: 16px;
  height: 16px;
}

.search input {
  width: 100%;
  color: var(--ds-text);
  background: transparent;
  border: 0;
  outline: 0;
}

.search input::placeholder {
  color: var(--ds-muted-light);
}

.conversations {
  flex: 1;
  margin-top: 8px;
  overflow: auto;
}

.group-label {
  margin: 8px 8px 4px;
  color: var(--ds-muted-light);
  font-size: 12px;
}

.conversation {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  height: 40px;
  padding: 0 8px;
  color: var(--ds-text);
  text-align: left;
  background: transparent;
  border-radius: 9px;
}

.conversation:hover {
  background: var(--ds-sidebar-hover);
}

.conversation.active {
  color: var(--ds-accent);
  background: var(--ds-surface);
}

.chat-icon {
  width: 16px;
  height: 16px;
  flex: none;
}

.conversation-title {
  flex: 1;
  overflow: hidden;
  font-size: 14px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.conversation-time {
  color: var(--ds-muted-light);
  font-size: 12px;
}

.sidebar-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 6px 2px;
  border-top: 1px solid var(--ds-border);
}

.profile {
  display: flex;
  align-items: center;
  gap: 9px;
}

.avatar {
  display: grid;
  width: 30px;
  height: 30px;
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  background: linear-gradient(135deg, #4d6bfe, #7c5cff);
  border-radius: 50%;
  place-items: center;
}

.profile-name {
  color: var(--ds-text);
  font-size: 14px;
  font-weight: 600;
}

.icon-button {
  display: grid;
  width: 32px;
  height: 32px;
  color: var(--ds-muted);
  background: transparent;
  border-radius: 8px;
  place-items: center;
}

.icon-button:hover {
  color: var(--ds-text);
  background: var(--ds-sidebar-hover);
}

.icon-button svg {
  width: 18px;
  height: 18px;
}
</style>
