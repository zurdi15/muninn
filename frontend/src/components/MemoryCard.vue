<script setup lang="ts">
import { CalendarDays, Check, Clock3 } from '@lucide/vue'
import { AuChip, AuIcon } from 'audhumla'
import type { MemoryEvent } from '../lib/api'

defineProps<{ event: MemoryEvent }>()
const formatDate = (date: string) => new Date(`${date}T12:00:00`).toLocaleDateString('es-ES', { weekday: 'short', day: 'numeric', month: 'short' })
</script>

<template>
  <article class="relative border-b border-line py-4 pl-5 last:border-0">
    <div class="absolute left-0 top-5 size-2 rounded-pill" :class="event.bridge_days > 2 ? 'bg-accent' : 'bg-line-strong'"></div>
    <div class="flex flex-wrap items-center gap-2">
      <h3 class="break-words text-sm font-medium text-ink">{{ event.name }}</h3>
      <AuChip v-if="event.bridge_days > 2" tone="accent" size="sm">{{ event.bridge_days }} días libres</AuChip>
    </div>
    <p class="mt-1 flex flex-wrap items-center gap-1.5 text-xs text-ink-muted">
      <AuIcon :icon="CalendarDays" size="sm" /> {{ formatDate(event.date) }}
      <span class="text-ink-faint">·</span>
      <AuIcon :icon="Clock3" size="sm" /> {{ event.days_until <= 0 ? 'hoy' : `en ${event.days_until} días` }}
    </p>
    <div v-if="event.assigned_items.length" class="mt-3 space-y-1">
      <p v-for="item in event.assigned_items" :key="item.id" class="flex min-w-0 items-start gap-1.5 text-xs text-ink-muted">
        <AuIcon :icon="Check" size="sm" class="shrink-0 text-accent" />
        <span class="break-words">{{ item.title }}</span>
      </p>
    </div>
    <p v-else class="mt-3 text-xs text-ink-faint">Sin plan asignado</p>
  </article>
</template>
