<script setup lang="ts">
import { LogOut, Plus, Send } from '@lucide/vue'
import { AuButton, AuIconButton } from 'audhumla'

defineProps<{ canLogout?: boolean }>()

defineEmits<{
  newItem: []
  testTelegram: []
  logout: []
}>()
</script>

<template>
  <header class="sticky top-0 z-sticky border-b border-line bg-canvas/90 backdrop-blur">
    <div class="mx-auto flex w-full max-w-7xl items-center justify-between gap-3 px-3 py-2.5 sm:px-6">
      <div class="flex min-w-0 items-center gap-2 sm:gap-3">
        <img src="/icon-192.png" alt="" class="size-9 shrink-0" />
        <div class="min-w-0">
          <h1 class="font-display text-sm font-semibold text-ink-strong">Munnin</h1>
          <p class="hidden text-2xs text-ink-faint sm:block">Tu memoria personal</p>
        </div>
      </div>

      <div class="flex shrink-0 items-center gap-2">
        <AuIconButton :icon="Send" label="Probar Telegram" @click="$emit('testTelegram')" />
        <AuButton variant="primary" :icon="Plus" @click="$emit('newItem')">Nuevo</AuButton>
        <AuIconButton v-if="canLogout" :icon="LogOut" label="Cerrar sesión" @click="$emit('logout')" />
      </div>
    </div>
  </header>
</template>
