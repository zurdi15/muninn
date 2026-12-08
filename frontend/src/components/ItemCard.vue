<script setup lang="ts">
import { CalendarClock, Gift, Lightbulb, Trash2 } from 'lucide-vue-next'
import type { Item } from '../lib/api'
defineProps<{ item: Item }>()
const emit = defineEmits<{ delete: [id: number]; assign: [item: Item] }>()
</script>
<template>
  <div class="group flex min-w-0 items-start gap-2.5 border-b border-line/70 py-3.5 last:border-0 sm:gap-3 sm:py-4">
    <div class="mt-0.5 shrink-0 rounded-md bg-zinc-800 p-1.5 text-zinc-400">
      <Lightbulb v-if="item.kind === 'idea'" :size="15" />
      <Gift v-else :size="15" />
    </div>
    <div class="min-w-0 flex-1">
      <p class="break-words text-sm font-medium text-zinc-200">{{ item.title }}</p>
      <p v-if="item.description" class="mt-1 break-words text-xs text-zinc-500">{{ item.description }}</p>
      <p v-if="item.expiration_date" class="mt-1 text-xs" :class="new Date(item.expiration_date) < new Date(Date.now() + 45*86400000) ? 'text-brand-soft' : 'text-zinc-500'">
        Caduca {{ new Date(item.expiration_date).toLocaleDateString('es-ES', { day: 'numeric', month: 'short' }) }}
      </p>
    </div>
    <div class="flex shrink-0 gap-1 opacity-100 transition sm:opacity-0 sm:group-hover:opacity-100">
      <button v-if="item.kind !== 'idea'" class="touch-target rounded-lg text-zinc-500 hover:bg-zinc-800 hover:text-zinc-200" type="button" title="Asignar a fecha" @click="emit('assign', item)"><CalendarClock :size="15" /></button>
      <button class="touch-target rounded-lg text-zinc-500 hover:bg-red-500/10 hover:text-red-300" type="button" title="Eliminar" @click="emit('delete', item.id)"><Trash2 :size="15" /></button>
    </div>
  </div>
</template>
