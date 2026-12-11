<script setup lang="ts">
import type { Component } from 'vue'
import { AuCard, AuIcon, AuSectionHeading } from 'audhumla'

defineProps<{
  icon: Component
  title: string
  count?: number
}>()
</script>

<template>
  <AuCard padding="none" class="min-w-0">
    <header class="flex min-w-0 items-center gap-2 border-b border-line px-4 py-3.5 sm:px-5">
      <AuIcon :icon="icon" class="shrink-0 text-accent" />
      <AuSectionHeading :title="title" :count="count" class="min-w-0 flex-1" />
    </header>
    <div class="min-w-0 px-4 sm:px-5">
      <slot />
    </div>
  </AuCard>
</template>
