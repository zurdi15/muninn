<script setup lang="ts">
import { computed } from 'vue'
import { LogOut, Plus, Send, UserRound } from '@lucide/vue'
import { AuAvatar, AuButton, AuMenu, AuPageHeader, type AuMenuEntry } from 'audhumla'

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
  <AuPageHeader title="Muninn" caption="Tu memoria personal" inner-class="mx-auto w-full max-w-7xl px-3 sm:px-6 lg:px-6">
    <template #leading>
      <img src="/icon-192.png" alt="" class="size-9 shrink-0" />
    </template>
    <template #actions>
      <div class="flex items-center gap-2">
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
    </template>
  </AuPageHeader>
</template>
