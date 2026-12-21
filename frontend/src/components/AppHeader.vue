<script setup lang="ts">
import { computed } from 'vue'
import { LogOut, Plus, Send, UserRound } from '@lucide/vue'
import { AuAvatar, AuButton, AuMenu, type AuMenuEntry } from 'audhumla'

const props = defineProps<{ user?: string | null }>()

const emit = defineEmits<{
  newItem: []
  testNotification: []
  logout: []
}>()

const entries = computed<AuMenuEntry[]>(() => [
  { label: 'Probar aviso', icon: Send, onSelect: () => emit('testNotification') },
  ...(props.user
    ? ([{ type: 'separator' }, { label: 'Cerrar sesión', icon: LogOut, onSelect: () => emit('logout') }] satisfies AuMenuEntry[])
    : []),
])
</script>

<template>
  <header class="sticky top-0 z-sticky border-b border-line bg-canvas/90 backdrop-blur">
    <div class="mx-auto flex w-full max-w-7xl items-center justify-between gap-3 px-3 py-2.5 sm:px-6">
      <div class="flex min-w-0 items-center gap-2 sm:gap-3">
        <img src="/icon-192.png" alt="" class="size-9 shrink-0" />
        <div class="min-w-0">
          <h1 class="font-display text-sm font-semibold text-ink-strong">Muninn</h1>
          <p class="hidden text-2xs text-ink-faint sm:block">Tu memoria personal</p>
        </div>
      </div>

      <div class="flex shrink-0 items-center gap-2">
        <AuButton variant="primary" :icon="Plus" @click="$emit('newItem')">Nuevo</AuButton>
        <AuMenu :items="entries" :title="user ?? 'Menú'">
          <template #trigger>
            <button type="button" aria-label="Menú de usuario" class="cursor-pointer rounded-pill">
              <AuAvatar v-if="user" :name="user" size="lg" />
              <AuAvatar v-else name="Menú" size="lg"><UserRound class="size-4" /></AuAvatar>
            </button>
          </template>
        </AuMenu>
      </div>
    </div>
  </header>
</template>
