<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  icon: Component
  title: string
  count?: number
  iconClass?: string
}>()
</script>

<template>
  <section class="card min-w-0 overflow-hidden">
    <header class="section-header">
      <div class="flex min-w-0 items-center gap-2">
        <component :is="icon" :size="17" class="shrink-0" :class="iconClass ?? 'text-brand'" />
        <h2 class="min-w-0 break-words text-sm font-medium text-zinc-200 sm:text-base">{{ title }}</h2>
      </div>
      <span v-if="count !== undefined" class="shrink-0 rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-500">
        {{ count }}
      </span>
    </header>
    <div class="section-body">
      <slot />
      <p v-if="$slots.empty" class="py-8 text-center text-sm text-zinc-600">
        <slot name="empty" />
      </p>
    </div>
  </section>
</template>
