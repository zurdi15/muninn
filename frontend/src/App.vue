<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { CalendarDays, Inbox, Plus, Send, Sparkles, X } from 'lucide-vue-next'
import { api, type Item, type ItemType, type Dashboard } from './lib/api'
import ItemCard from './components/ItemCard.vue'
import RadarCard from './components/RadarCard.vue'
import RavenMark from './components/RavenMark.vue'

const data = ref<Dashboard | null>(null)
const loading = ref(true)
const error = ref('')
const showModal = ref(false)
const selected = ref<Item | null>(null)
const notice = ref('')
const form = ref<{ title: string; kind: ItemType; description: string; expiration_date: string }>({ title: '', kind: 'pending', description: '', expiration_date: '' })
const load = async () => { try { data.value = await api.dashboard() } catch (e) { error.value = e instanceof Error ? e.message : 'No se pudo cargar Munnin' } finally { loading.value = false } }
onMounted(load)
const radar = computed(() => data.value?.radar ?? [])
const submit = async () => { if (!form.value.title.trim()) return; await api.createItem({ ...form.value, expiration_date: form.value.expiration_date || null }); showModal.value = false; form.value = { title: '', kind: 'pending', description: '', expiration_date: '' }; await load() }
const remove = async (id: number) => { await api.deleteItem(id); await load() }
const assign = (item: Item) => { selected.value = item; form.value.title = item.title; form.value.expiration_date = ''; form.value.kind = item.kind }
const assignTo = async (date: string) => { if (selected.value) { await api.assignItem(selected.value.id, date); selected.value = null; await load() } }
const testTelegram = async () => { try { const result = await api.testNotification(); notice.value = result.message } catch { notice.value = 'No se pudo contactar con Telegram' } setTimeout(() => notice.value = '', 6000) }
const upcoming = computed(() => radar.value.slice(0, 6))
</script>
<template>
  <div class="min-h-screen">
    <header class="sticky top-0 z-10 border-b border-line/80 bg-ink/90 backdrop-blur">
      <div class="mx-auto flex h-16 max-w-[1500px] items-center justify-between px-6">
        <div class="flex items-center gap-3"><div class="flex h-8 w-8 items-center justify-center rounded-lg bg-emerald/10 text-emerald"><RavenMark :size="21" /></div><div><h1 class="text-sm font-semibold tracking-tight text-zinc-100">Munnin</h1><p class="text-[11px] text-zinc-600">Tu radar personal</p></div></div>
        <div class="flex items-center gap-2"><button class="btn hidden sm:inline-flex" @click="testTelegram"><Send :size="15" /> Probar Telegram</button><button class="btn btn-primary" @click="showModal = true"><Plus :size="16" /> Nuevo</button></div>
      </div>
    </header>
    <main class="mx-auto max-w-[1500px] px-6 py-8">
      <div v-if="notice" class="mb-5 rounded-lg border border-emerald/20 bg-emerald/10 px-4 py-3 text-sm text-emerald">{{ notice }}</div>
      <div v-if="error" class="mb-5 rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-300">{{ error }}</div>
      <div class="mb-8 flex items-end justify-between"><div><p class="mb-2 text-xs font-medium uppercase tracking-[0.18em] text-emerald">Vista general</p><h2 class="text-2xl font-semibold tracking-tight text-zinc-100">Siempre un paso por delante.</h2><p class="mt-2 text-sm text-zinc-500">Próximos hitos y todo lo que aún está por hacer.</p></div><div class="hidden items-center gap-2 text-xs text-zinc-600 sm:flex"><span class="h-2 w-2 rounded-full bg-emerald"></span> Madrid · {{ new Date().toLocaleDateString('es-ES', { month: 'long', year: 'numeric' }) }}</div></div>
      <div v-if="loading" class="grid gap-6 lg:grid-cols-[1.4fr_1fr]"><div class="card h-[600px] animate-pulse bg-zinc-900/50"></div><div class="card h-[600px] animate-pulse bg-zinc-900/50"></div></div>
      <div v-else class="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <section class="card overflow-hidden"><div class="flex items-center justify-between border-b border-line px-5 py-4"><div class="flex items-center gap-2"><CalendarDays :size="17" class="text-emerald" /><h2 class="font-medium text-zinc-200">Radar · próximos 6 meses</h2></div><span class="text-xs text-zinc-600">{{ upcoming.length }} hitos</span></div><div class="px-5"><RadarCard v-for="event in upcoming" :key="event.id" :event="event" /><p v-if="!upcoming.length" class="py-16 text-center text-sm text-zinc-600">No hay hitos próximos.</p></div></section>
        <div class="space-y-6">
          <section class="card overflow-hidden"><div class="flex items-center justify-between border-b border-line px-5 py-4"><div class="flex items-center gap-2"><Inbox :size="17" class="text-blue-400" /><h2 class="font-medium text-zinc-200">Pendientes / bonos</h2></div><span class="rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-500">{{ data?.pending.length }}</span></div><div class="px-5"><ItemCard v-for="item in data?.pending" :key="item.id" :item="item" @delete="remove" @assign="assign" /><p v-if="!data?.pending.length" class="py-8 text-center text-sm text-zinc-600">Inbox despejado.</p></div></section>
          <section class="card overflow-hidden"><div class="flex items-center justify-between border-b border-line px-5 py-4"><div class="flex items-center gap-2"><Sparkles :size="17" class="text-slate-400" /><h2 class="font-medium text-zinc-200">Banco de ideas</h2></div><span class="rounded-full bg-zinc-800 px-2 py-0.5 text-xs text-zinc-500">{{ data?.ideas.length }}</span></div><div class="px-5"><ItemCard v-for="item in data?.ideas" :key="item.id" :item="item" @delete="remove" @assign="assign" /><p v-if="!data?.ideas.length" class="py-8 text-center text-sm text-zinc-600">Añade una idea cuando aparezca.</p></div></section>
        </div>
      </div>
    </main>
    <div v-if="showModal || selected" class="fixed inset-0 z-20 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm" @click.self="showModal = false; selected = null">
      <div class="card w-full max-w-md p-5"><div class="mb-5 flex items-center justify-between"><h2 class="font-medium text-zinc-100">{{ selected ? 'Asignar plan' : 'Añadir al radar' }}</h2><button class="text-zinc-500 hover:text-zinc-200" @click="showModal = false; selected = null"><X :size="18" /></button></div>
        <template v-if="selected"><p class="mb-4 text-sm text-zinc-400">{{ selected.title }}</p><div class="space-y-2"><button v-for="event in upcoming" :key="event.id" class="flex w-full items-center justify-between rounded-lg border border-line px-3 py-3 text-left text-sm hover:border-emerald/50 hover:bg-emerald/5" @click="assignTo(event.date)"><span>{{ event.name }}</span><span class="text-xs text-zinc-600">{{ event.date }}</span></button></div></template>
        <form v-else class="space-y-4" @submit.prevent="submit"><input v-model="form.title" autofocus placeholder="¿Qué quieres recordar?" class="w-full rounded-lg border border-line bg-zinc-900 px-3 py-2.5 text-sm text-zinc-200 outline-none focus:border-blue-500/60" /><textarea v-model="form.description" placeholder="Nota opcional" rows="2" class="w-full resize-none rounded-lg border border-line bg-zinc-900 px-3 py-2.5 text-sm text-zinc-200 outline-none focus:border-blue-500/60"></textarea><div class="grid grid-cols-2 gap-3"><label class="text-xs text-zinc-500">Tipo<select v-model="form.kind" class="mt-1 w-full rounded-lg border border-line bg-zinc-900 px-3 py-2 text-sm text-zinc-200"><option value="pending">Pendiente / bono</option><option value="idea">Idea</option><option value="event">Fecha clave</option></select></label><label class="text-xs text-zinc-500">Caducidad<input v-model="form.expiration_date" type="date" class="mt-1 w-full rounded-lg border border-line bg-zinc-900 px-3 py-2 text-sm text-zinc-200" /></label></div><button class="btn btn-primary w-full justify-center" type="submit"><Plus :size="16" /> Guardar en Munnin</button></form>
      </div>
    </div>
  </div>
</template>
