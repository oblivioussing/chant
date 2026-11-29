<template>
  <div class="chant-form-footer">
    <div>
      <slot></slot>
      <template v-if="!$slots.default">
        <!-- 关闭 -->
        <el-button @click="onClose">{{ gt('button.close') }}</el-button>
        <!-- 保存 -->
        <el-button
          v-if="vModel.pageType !== 'detail'"
          :loading="vModel.loading"
          type="primary"
          @click="emits('save')">
          {{ gt('button.save') }}
        </el-button>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { type ModelRef } from 'vue'
import { useI18n } from 'vue-i18n'
import type { PageType } from '@chant'

// type
type ModelValue = {
  loading: boolean
  pageType: PageType
}
// emits
const emits = defineEmits(['close', 'save'])
// model
const vModel = defineModel() as ModelRef<ModelValue>
// use
const { t: gt } = useI18n({ useScope: 'global' })
// 关闭
function onClose() {
  emits('close')
}
</script>

<style scoped lang="scss">
.chant-form-footer {
  display: flex;
  justify-content: flex-end;
  margin-right: 5px;
  margin-top: 5px;
  :deep(.el-button + .el-button) {
    margin-left: 8px;
  }
}
</style>
