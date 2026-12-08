<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { CalendarDays, Inbox, Plus, Send, Sparkles, X } from 'lucide-vue-next'
import { api, type Item, type ItemType, type Dashboard } from './lib/api'
import ItemCard from './components/ItemCard.vue'
import MemoryCard from './components/MemoryCard.vue'

const data = ref<Dashboard | null>(null)
const loading = ref(true)
const error = ref('')
const showModal = ref(false)
const selected = ref<Item | null>(null)
const notice = ref('')
const form = ref<{ title: string; kind: ItemType; description: string; expiration_date: string }>({ title: '', kind: 'pending', description: '', expiration_date: '' })
const load = async () => { try { data.value = await api.dashboard() } catch (e) { error.value = e instanceof Error ? e.message : 'No se pudo cargar Munnin' } finally { loading.value = false } }
onMounted(load)
const memory = computed(() => data.value?.memory ?? [])
const submit = async () => { if (!form.value.title.trim()) return; await api.createItem({ ...form.value, expiration_date: form.value.expiration_date || null }); showModal.value = false; form.value = { title: '', kind: 'pending', description: '', expiration_date: '' }; await load() }
const remove = async (id: number) => { await api.deleteItem(id); await load() }
const assign = (item: Item) => { selected.value = item; form.value.title = item.title; form.value.expiration_date = ''; form.value.kind = item.kind }
const assignTo = async (date: string) => { if (selected.value) { await api.assignItem(selected.value.id, date); selected.value = null; await load() } }
const testTelegram = async () => { try { const result = await api.testNotification(); notice.value = result.message } catch { notice.value = 'No se pudo contactar con Telegram' } setTimeout(() => notice.value = '', 6000) }
const upcoming = computed(() => memory.value.slice(0, 6))
</script>
<template>
  <div class="min-h-screen">
    <header class="sticky top-0 z-10 border-b border-line/80 bg-ink/90 backdrop-blur">
      <div class="mx-auto flex h-14 max-w-[1500px] items-center justify-between px-3 sm:h-16 sm:px-6">
        <div class="flex min-w-0 items-center gap-2 sm:gap-3"><div class="h-8 w-8 shrink-0 overflow-hidden rounded-lg border border-orange-500/30 bg-zinc-900 sm:h-9 sm:w-9"><img src="/munnin-logo.png" alt="" class="h-full w-full object-cover" /></div><div class="min-w-0"><h1 class="text-sm font-semibold tracking-tight text-zinc-100">Munnin</h1><p class="hidden text-[11px] text-zinc-600 sm:block">Tu memoria personal</p></div></div>
        <div class="flex shrink-0 items-center gap-2"><button class="btn hidden sm:inline-flex" @click="testTelegram"><Send :size="15" /> Probar Telegram</button><button class="btn btn-primary px-2.5 sm:px-3" @click="showModal = true"><Plus :size="16" /><span>Nuevo</span></button></div>
      </div>
    </header>
    <main class="mx-auto max-w-[1500px] px-3 py-4 sm:px-6 sm:py-8">
      <div v-if="notice" class="mb-5 rounded-lg border border-brand/30 bg-brand/10 px-4 py-3 text-sm text-brand-soft">{{ notice }}</div>
      <div v-if="error" class="mb-5 rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-300">{{ error }}</div>
      <div class="mb-5 flex items-end justify-end sm:mb-8"><div class="hidden items-center gap-2 text-xs text-zinc-600 sm:flex"><span class="h-2 w-2 rounded-full bg-brand"></span> Madrid · {{ new Date().toLocaleDateString('es-ES', { month: 'long', year: 'numeric' }) }}</div></div>
      <div v-if="loading" class="grid gap-4 lg:grid-cols-[1.4fr_1fr] lg:gap-6"><div class="card h-[500px] animate-pulse bg-zinc-900/50 sm:h-[600px]"></div><div class="card h-[500px] animate-pulse bg-zinc-900/50 sm:h-[600px]"></div></div>
      <div v-else class="grid gap-4 lg:grid-cols-[1.4fr_1fr] lg:gap-6">
        <section class="card overflow-hidden"><div class="flex min-w-0 items-center justify-between gap-3 border-b border-line px-4 py-3.5 sm:px-5 sm:py-4"><div class="flex min-w-0 items-center gap-2"><CalendarDays :size="17" class="shrink-0 text-brand" /><h2 class="truncate text-sm font-medium text-zinc-200 sm:text-base">Memoria · próximos 6 meses</h2></div><span class="shrink-0 text-xs text-zinc-600">{{ upcoming.length }} hitos</span></div><div class="px-4 sm:px-5"><MemoryCard v-for="event in upcoming" :key="event.id" :event="event" /><p v-if="!upcoming.length" class="py-16 text-center text-sm text-zinc-600">No hay hitos próximos.</p></div></section>
        <div class="space-y-6">
          <section class="card overflow-hidden"><div class="flex min-w-0 items-center justify-between gap-3 border-b border-line px-4 py-3.5 sm:px-5 sm:py-4"><div class="flex min-w-0 items-center gap-2"><Inbox :size="17" class="shrink-0 text-brand-soft" /><h2 class="truncate text-sm font-medium text-zinc-200 sm:text-base">Pendientes / bonos</h2></div><span class="shrink-0 rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-500">{{ data?.pending.length }}</span></div><div class="px-4 sm:px-5"><ItemCard v-for="item in data?.pending" :key="item.id" :item="item" @delete="remove" @assign="assign" /><p v-if="!data?.pending.length" class="py-8 text-center text-sm text-zinc-600">Inbox despejado.</p></div></section>
          <section class="card overflow-hidden"><div class="flex min-w-0 items-center justify-between gap-3 border-b border-line px-4 py-3.5 sm:px-5 sm:py-4"><div class="flex min-w-0 items-center gap-2"><Sparkles :size="17" class="shrink-0 text-brand-soft" /><h2 class="truncate text-sm font-medium text-zinc-200 sm:text-base">Banco de ideas</h2></div><span class="shrink-0 rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-500">{{ data?.ideas.length }}</span></div><div class="px-4 sm:px-5"><ItemCard v-for="item in data?.ideas" :key="item.id" :item="item" @delete="remove" @assign="assign" /><p v-if="!data?.ideas.length" class="py-8 text-center text-sm text-zinc-600">Añade una idea cuando aparezca.</p></div></section>
        </div>
      </div>
    </main>
    <div v-if="showModal || selected" class="fixed inset-0 z-20 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm" @click.self="showModal = false; selected = null">
      <div class="card max-h-[calc(100dvh-2rem)] w-full max-w-md overflow-y-auto p-4 sm:p-5"><div class="mb-5 flex items-center justify-between gap-3"><h2 class="font-medium text-zinc-100">{{ selected ? 'Asignar plan' : 'Añadir a memoria' }}</h2><button class="shrink-0 rounded p-1 text-zinc-500 hover:text-zinc-200" @click="showModal = false; selected = null"><X :size="18" /></button></div>
        <template v-if="selected"><p class="mb-4 text-sm text-zinc-400">{{ selected.title }}</p><div class="space-y-2"><button v-for="event in upcoming" :key="event.id" class="flex w-full items-center justify-between rounded-lg border border-line px-3 py-3 text-left text-sm hover:border-brand/50 hover:bg-brand/5" @click="assignTo(event.date)"><span>{{ event.name }}</span><span class="text-xs text-zinc-600">{{ event.date }}</span></button></div></template>
        <form v-else class="space-y-4" @submit.prevent="submit"><input v-model="form.title" autofocus placeholder="¿Qué quieres recordar?" class="min-h-11 w-full rounded-lg border border-line bg-zinc-900 px-3 py-2.5 text-sm text-zinc-200 outline-none focus:border-brand/60" /><textarea v-model="form.description" placeholder="Nota opcional" rows="2" class="w-full resize-none rounded-lg border border-line bg-zinc-900 px-3 py-2.5 text-sm text-zinc-200 outline-none focus:border-brand/60"></textarea><div class="grid gap-3 sm:grid-cols-2"><label class="text-xs text-zinc-500">Tipo<select v-model="form.kind" class="mt-1 min-h-11 w-full rounded-lg border border-line bg-zinc-900 px-3 py-2 text-sm text-zinc-200"><option value="pending">Pendiente / bono</option><option value="idea">Idea</option><option value="event">Fecha clave</option></select></label><label class="text-xs text-zinc-500">Caducidad<input v-model="form.expiration_date" type="date" class="mt-1 min-h-11 w-full rounded-lg border border-line bg-zinc-900 px-3 py-2 text-sm text-zinc-200" /></label></div><button class="btn btn-primary min-h-11 w-full justify-center" type="submit"><Plus :size="16" /> Guardar en Munnin</button></form>
      </div>
    </div>
  </div>
</template>
