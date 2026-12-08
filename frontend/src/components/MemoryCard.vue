<script setup lang="ts">
import { ArrowRight, CalendarDays, Check, Clock3 } from 'lucide-vue-next'
import type { MemoryEvent } from '../lib/api'
defineProps<{ event: MemoryEvent }>()
const formatDate = (date: string) => new Date(`${date}T12:00:00`).toLocaleDateString('es-ES', { weekday: 'short', day: 'numeric', month: 'short' })
</script>
<template>
  <article class="relative border-b border-line/70 py-4 last:border-0">
    <div class="absolute left-0 top-5 h-2 w-2 rounded-full" :class="event.bridge_days > 2 ? 'bg-brand' : 'bg-brand-soft'"></div>
    <div class="ml-5 flex min-w-0 items-start justify-between gap-2 sm:gap-4">
      <div class="min-w-0">
        <div class="flex flex-wrap items-center gap-2">
          <h3 class="break-words font-medium text-zinc-200">{{ event.name }}</h3>
          <span v-if="event.bridge_days > 2" class="rounded-full bg-brand/10 px-2 py-0.5 text-[11px] font-medium text-brand-soft">{{ event.bridge_days }} días libres</span>
        </div>
        <p class="mt-1 flex items-center gap-1.5 text-xs text-zinc-500"><CalendarDays :size="13" /> {{ formatDate(event.date) }} <span class="text-zinc-700">·</span> <Clock3 :size="13" /> {{ event.days_until <= 0 ? 'hoy' : `en ${event.days_until} días` }}</p>
        <div v-if="event.assigned_items.length" class="mt-3 space-y-1">
          <p v-for="item in event.assigned_items" :key="item.id" class="flex items-center gap-1.5 text-xs text-zinc-400"><Check :size="13" class="text-brand" />{{ item.title }}</p>
        </div>
        <p v-else class="mt-3 text-xs text-zinc-600">Sin plan asignado</p>
      </div>
      <ArrowRight :size="16" class="mt-1 hidden shrink-0 text-zinc-700 sm:block" />
    </div>
  </article>
</template>
