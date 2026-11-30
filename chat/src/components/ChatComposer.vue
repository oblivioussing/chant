<template>
  <div class="composer">
    <div class="composer-box">
      <textarea
        v-model="text"
        :placeholder="placeholder"
        rows="1"
        @keydown.enter.exact.prevent="submit"
      ></textarea>
      <div class="composer-toolbar">
        <div class="tools">
          <span class="knowledge-mode">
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
            知识库检索
          </span>
        </div>
        <button class="send" :disabled="!text.trim()" @click="submit">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="m5 12 14-7-5 14-2.5-5.5L5 12Z" fill="currentColor" />
          </svg>
        </button>
      </div>
    </div>
    <p class="disclaimer">内容由 AI 生成，请仔细甄别</p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const props = withDefaults(
  defineProps<{
    placeholder?: string
  }>(),
  {
    placeholder: '向知识库提问'
  }
)

const emit = defineEmits<{
  send: [content: string]
}>()

const text = ref('')
function submit() {
  const content = text.value.trim()
  if (!content) {
    return
  }
  emit('send', content)
  text.value = ''
}
</script>

<style scoped lang="scss">
.composer {
  padding: 0 32px 22px;
}

.composer-box {
  max-width: 780px;
  margin: 0 auto;
  padding: 14px 14px 10px;
  background: var(--ds-surface);
  border: 1px solid var(--ds-border);
  border-radius: var(--ds-radius);
  box-shadow: var(--ds-shadow);
}

textarea {
  display: block;
  width: 100%;
  max-height: 160px;
  min-height: 28px;
  padding: 4px 4px 10px;
  color: var(--ds-text);
  font-size: 15px;
  line-height: 1.6;
  background: transparent;
  border: 0;
  outline: 0;
}

textarea::placeholder {
  color: var(--ds-muted-light);
}

.composer-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tools {
  display: flex;
  gap: 6px;
}

.knowledge-mode {
  display: flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 10px;
  color: var(--ds-accent);
  font-size: 13px;
  background: var(--ds-accent-soft);
  border-radius: 8px;
}

.knowledge-mode svg {
  width: 16px;
  height: 16px;
}

.send {
  display: grid;
  width: 34px;
  height: 34px;
  color: #fff;
  background: var(--ds-accent);
  border-radius: 9px;
  place-items: center;
}

.send:hover {
  background: var(--ds-accent-hover);
}

.send:disabled {
  cursor: default;
  background: #d7dbe2;
}

.send svg {
  width: 18px;
  height: 18px;
}

.disclaimer {
  margin: 10px 0 0;
  color: var(--ds-muted-light);
  font-size: 12px;
  text-align: center;
}
</style>
