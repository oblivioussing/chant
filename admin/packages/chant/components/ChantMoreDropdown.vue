<template>
  <el-dropdown>
    <el-icon class="dropdown"><More /></el-icon>
    <template #dropdown>
      <el-dropdown-menu>
        <slot></slot>
      </el-dropdown-menu>
    </template>
  </el-dropdown>
</template>

<script setup lang="ts">
import { More } from '@element-plus/icons-vue'
</script>

<style lang="scss">
.dropdown {
  border: none;
  color: var(--main-color);
  cursor: pointer;
  margin-left: 5px;
  outline: none;
  box-shadow: none;
  &:focus,
  &:focus-visible {
    border: none;
    outline: none;
    box-shadow: none;
  }
}
</style>
