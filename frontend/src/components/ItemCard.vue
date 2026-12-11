<script setup lang="ts">
import { computed } from 'vue'
import { CalendarClock, Gift, Lightbulb, Trash2 } from '@lucide/vue'
import { AuIcon, AuIconButton } from 'audhumla'
import type { Item } from '../lib/api'

const props = defineProps<{ item: Item }>()
const emit = defineEmits<{ delete: [id: number]; assign: [item: Item] }>()

const SOON_MS = 45 * 86_400_000
const expiresSoon = computed(() => !!props.item.expiration_date && new Date(props.item.expiration_date).getTime() < Date.now() + SOON_MS)
const expiry = computed(() => props.item.expiration_date && new Date(props.item.expiration_date).toLocaleDateString('es-ES', { day: 'numeric', month: 'short' }))
</script>

<template>
  <div class="group flex min-w-0 items-start gap-3 border-b border-line py-3.5 last:border-0">
    <div class="mt-0.5 shrink-0 rounded-ctl bg-surface-raised p-1.5 text-ink-muted">
      <AuIcon :icon="item.kind === 'idea' ? Lightbulb : Gift" size="sm" />
    </div>
    <div class="min-w-0 flex-1">
      <p class="break-words text-sm font-medium text-ink">{{ item.title }}</p>
      <p v-if="item.description" class="mt-1 break-words text-xs text-ink-muted">{{ item.description }}</p>
      <p v-if="expiry" class="mt-1 text-xs" :class="expiresSoon ? 'text-accent-hover' : 'text-ink-muted'">Caduca {{ expiry }}</p>
    </div>
    <div class="flex shrink-0 gap-1 transition sm:opacity-0 sm:group-focus-within:opacity-100 sm:group-hover:opacity-100">
      <AuIconButton v-if="item.kind !== 'idea'" :icon="CalendarClock" label="Asignar a fecha" size="sm" @click="emit('assign', item)" />
      <AuIconButton :icon="Trash2" label="Eliminar" tone="danger" size="sm" @click="emit('delete', item.id)" />
    </div>
  </div>
</template>
