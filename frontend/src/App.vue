<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { CalendarDays, Inbox, Sparkles } from 'lucide-vue-next'
import { api, type Item, type ItemType, type Dashboard } from './lib/api'
import AppHeader from './components/AppHeader.vue'
import AppModal from './components/AppModal.vue'
import DashboardSkeleton from './components/DashboardSkeleton.vue'
import ItemCard from './components/ItemCard.vue'
import MemoryCard from './components/MemoryCard.vue'
import SectionCard from './components/SectionCard.vue'

const data = ref<Dashboard | null>(null)
const loading = ref(true)
const error = ref('')
const showModal = ref(false)
const selected = ref<Item | null>(null)
const notice = ref('')
const emptyForm = () => ({ title: '', kind: 'pending' as ItemType, description: '', expiration_date: '' })
const form = ref(emptyForm())
const load = async () => { try { data.value = await api.dashboard() } catch (e) { error.value = e instanceof Error ? e.message : 'No se pudo cargar Munnin' } finally { loading.value = false } }
onMounted(load)
const memory = computed(() => data.value?.memory ?? [])
const modalOpen = computed(() => showModal.value || selected.value !== null)
const closeModal = () => { showModal.value = false; selected.value = null }
const submit = async () => { if (!form.value.title.trim()) return; await api.createItem({ ...form.value, expiration_date: form.value.expiration_date || null }); closeModal(); form.value = emptyForm(); await load() }
const remove = async (id: number) => { await api.deleteItem(id); await load() }
const assign = (item: Item) => { selected.value = item; form.value.title = item.title; form.value.expiration_date = ''; form.value.kind = item.kind }
const assignTo = async (date: string) => { if (selected.value) { await api.assignItem(selected.value.id, date); closeModal(); await load() } }
const testTelegram = async () => { try { const result = await api.testNotification(); notice.value = result.message } catch { notice.value = 'No se pudo contactar con Telegram' } setTimeout(() => notice.value = '', 6000) }
const upcoming = computed(() => memory.value.slice(0, 6))
</script>
<template>
  <div class="min-h-screen overflow-x-hidden">
    <AppHeader @new-item="showModal = true" @test-telegram="testTelegram" />
    <main class="page-shell py-4 sm:py-8">
      <div v-if="notice" class="mb-5 rounded-lg border border-brand/30 bg-brand/10 px-4 py-3 text-sm text-brand-soft">{{ notice }}</div>
      <div v-if="error" class="mb-5 rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-300">{{ error }}</div>
      <div class="mb-5 flex min-h-5 items-center justify-end sm:mb-8"><div class="hidden items-center gap-2 text-xs text-zinc-600 sm:flex"><span class="h-2 w-2 rounded-full bg-brand"></span> Madrid · {{ new Date().toLocaleDateString('es-ES', { month: 'long', year: 'numeric' }) }}</div></div>
      <DashboardSkeleton v-if="loading" />
      <div v-else class="grid gap-4 lg:grid-cols-[minmax(0,1.4fr)_minmax(18rem,1fr)] lg:gap-6">
        <SectionCard :icon="CalendarDays" title="Memoria · próximos 6 meses" :count="upcoming.length">
          <MemoryCard v-for="event in upcoming" :key="event.id" :event="event" />
          <template #empty v-if="!upcoming.length">No hay hitos próximos.</template>
        </SectionCard>
        <div class="space-y-6">
          <SectionCard :icon="Inbox" icon-class="text-brand-soft" title="Pendientes / bonos" :count="data?.pending.length ?? 0">
            <ItemCard v-for="item in data?.pending" :key="item.id" :item="item" @delete="remove" @assign="assign" />
            <template #empty v-if="!data?.pending.length">Inbox despejado.</template>
          </SectionCard>
          <SectionCard :icon="Sparkles" icon-class="text-brand-soft" title="Banco de ideas" :count="data?.ideas.length ?? 0">
            <ItemCard v-for="item in data?.ideas" :key="item.id" :item="item" @delete="remove" @assign="assign" />
            <template #empty v-if="!data?.ideas.length">Añade una idea cuando aparezca.</template>
          </SectionCard>
        </div>
      </div>
    </main>
    <AppModal :open="modalOpen" :title="selected ? 'Asignar plan' : 'Añadir a memoria'" @close="closeModal">
      <template v-if="selected">
        <p class="mb-4 break-words text-sm text-zinc-400">{{ selected.title }}</p>
        <div class="space-y-2">
          <button
            v-for="event in upcoming"
            :key="event.id"
            class="flex min-h-12 w-full min-w-0 items-center justify-between gap-3 rounded-lg border border-line px-3 py-3 text-left text-sm hover:border-brand/50 hover:bg-brand/5"
            type="button"
            @click="assignTo(event.date)"
          >
            <span class="min-w-0 break-words">{{ event.name }}</span>
            <span class="shrink-0 text-xs text-zinc-600">{{ event.date }}</span>
          </button>
        </div>
      </template>
      <form v-else class="space-y-4" @submit.prevent="submit">
        <label class="field-label">
          <span>Qué quieres recordar</span>
          <input v-model="form.title" autofocus placeholder="Ej. renovar el bono" class="field-control" required />
        </label>
        <label class="field-label">
          <span>Nota opcional</span>
          <textarea v-model="form.description" placeholder="Añade contexto para tu yo futuro" rows="3" class="field-control min-h-24 resize-y"></textarea>
        </label>
        <div class="grid gap-3 sm:grid-cols-2">
          <label class="field-label">
            <span>Tipo</span>
            <select v-model="form.kind" class="field-control">
              <option value="pending">Pendiente / bono</option>
              <option value="idea">Idea</option>
              <option value="event">Fecha clave</option>
            </select>
          </label>
          <label class="field-label">
            <span>Caducidad</span>
            <input v-model="form.expiration_date" type="date" class="field-control" />
          </label>
        </div>
        <button class="btn btn-primary touch-target w-full justify-center" type="submit">Guardar en Munnin</button>
      </form>
    </AppModal>
  </div>
</template>
