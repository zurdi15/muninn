<script setup lang="ts">
import { Plus, Send } from 'lucide-vue-next'

defineEmits<{
  newItem: []
  testTelegram: []
}>()
</script>

<template>
  <header class="sticky top-0 z-10 border-b border-line/80 bg-ink/90 backdrop-blur">
    <div class="page-shell flex min-h-14 items-center justify-between gap-3 py-2 sm:min-h-16 sm:py-0">
      <div class="flex min-w-0 items-center gap-2 sm:gap-3">
        <div class="h-8 w-8 shrink-0 overflow-hidden rounded-lg border border-orange-500/30 bg-zinc-900 sm:h-9 sm:w-9">
          <img src="/munnin-logo.png" alt="" class="h-full w-full object-cover" />
        </div>
        <div class="min-w-0">
          <h1 class="text-sm font-semibold tracking-tight text-zinc-100">Munnin</h1>
          <p class="hidden text-[11px] text-zinc-600 sm:block">Tu memoria personal</p>
        </div>
      </div>

      <div class="flex shrink-0 items-center gap-2">
        <button class="btn touch-target" type="button" aria-label="Probar Telegram" @click="$emit('testTelegram')">
          <Send :size="15" />
          <span class="hidden sm:inline">Probar Telegram</span>
        </button>
        <button class="btn btn-primary touch-target px-2.5 sm:px-3" type="button" @click="$emit('newItem')">
          <Plus :size="16" />
          <span>Nuevo</span>
        </button>
      </div>
    </div>
  </header>
</template>
