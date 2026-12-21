<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { CalendarDays, Inbox, Sparkles } from '@lucide/vue'
import { AuAlert, AuButton, AuDialog, AuEmptyState, AuField, AuInput, AuSelect, AuSpinner, AuTextarea, AuToaster, provideAudhumlaLocale, toast, useDocumentTitle } from 'audhumla'
import { api, UnauthorizedError, type Item, type ItemType, type Dashboard, type Session } from './lib/api'
import AppHeader from './components/AppHeader.vue'
import DashboardSkeleton from './components/DashboardSkeleton.vue'
import ItemCard from './components/ItemCard.vue'
import LoginScreen from './components/LoginScreen.vue'
import MemoryCard from './components/MemoryCard.vue'
import SectionCard from './components/SectionCard.vue'

provideAudhumlaLocale(() => 'es')

const KINDS: { value: ItemType; label: string }[] = [
  { value: 'pending', label: 'Pendiente / bono' },
  { value: 'idea', label: 'Idea' },
  { value: 'event', label: 'Fecha clave' },
]

const data = ref<Dashboard | null>(null)
const loading = ref(true)
const error = ref('')
const showModal = ref(false)
const selected = ref<Item | null>(null)
const session = ref<Session | null>(null)
const signedOut = ref(false)
const checkingSession = ref(true)
const emptyForm = () => ({ title: '', kind: 'pending' as ItemType, description: '', expiration_date: '' })
const form = ref(emptyForm())
useDocumentTitle(() => (checkingSession.value ? null : signedOut.value ? 'Login' : 'Home'), 'Muninn')

const upcoming = computed(() => data.value?.memory.slice(0, 6) ?? [])
const modalOpen = computed({
  get: () => showModal.value || selected.value !== null,
  set: (open) => { if (!open) closeModal() },
})

const load = async () => {
  try {
    data.value = await api.dashboard()
  } catch (e) {
    if (e instanceof UnauthorizedError) signedOut.value = true
    else error.value = e instanceof Error ? e.message : 'No se pudo cargar Muninn'
  } finally {
    loading.value = false
  }
}
const start = async () => {
  try {
    session.value = await api.session()
  } catch {
    session.value = null
  }
  signedOut.value = !!session.value?.enabled && !session.value.user
  checkingSession.value = false
  if (!signedOut.value) await load()
}
onMounted(start)

const logout = async () => {
  const { redirect } = await api.logout()
  if (redirect) {
    checkingSession.value = true
    window.location.assign(redirect)
  } else {
    signedOut.value = true
  }
}
const closeModal = () => { showModal.value = false; selected.value = null }
const submit = async () => {
  if (!form.value.title.trim()) return
  await api.createItem({ ...form.value, expiration_date: form.value.expiration_date || null })
  closeModal()
  form.value = emptyForm()
  await load()
}
const remove = async (id: number) => { await api.deleteItem(id); await load() }
const assign = (item: Item) => { selected.value = item }
const assignTo = async (date: string) => {
  if (!selected.value) return
  await api.assignItem(selected.value.id, date)
  closeModal()
  await load()
}
const testNotification = async () => {
  try {
    toast((await api.testNotification()).message)
  } catch {
    toast.danger('No se pudo enviar el aviso')
  }
}
</script>

<template>
  <div v-if="checkingSession" class="grid min-h-dvh place-items-center text-accent">
    <AuSpinner size="lg" />
  </div>
  <LoginScreen v-else-if="signedOut" />
  <div v-else class="min-h-dvh overflow-x-hidden">
    <AppHeader :user="session?.user" @new-item="showModal = true" @test-notification="testNotification" @logout="logout" />
    <main class="mx-auto w-full max-w-7xl px-3 py-4 sm:px-6 sm:py-8">
      <AuAlert v-if="error" tone="danger" class="mb-5">{{ error }}</AuAlert>
      <DashboardSkeleton v-if="loading" />
      <div v-else class="grid items-start gap-4 lg:grid-cols-5 lg:gap-6">
        <SectionCard :icon="CalendarDays" title="Memoria · próximos 6 meses" :count="upcoming.length" class="lg:col-span-3">
          <MemoryCard v-for="event in upcoming" :key="event.id" :event="event" />
          <AuEmptyState v-if="!upcoming.length" title="No hay hitos próximos" class="py-8" />
        </SectionCard>
        <div class="min-w-0 space-y-4 lg:col-span-2 lg:space-y-6">
          <SectionCard :icon="Inbox" title="Pendientes / bonos" :count="data?.pending.length ?? 0">
            <ItemCard v-for="item in data?.pending" :key="item.id" :item="item" @delete="remove" @assign="assign" />
            <AuEmptyState v-if="!data?.pending.length" title="Inbox despejado" class="py-8" />
          </SectionCard>
          <SectionCard :icon="Sparkles" title="Banco de ideas" :count="data?.ideas.length ?? 0">
            <ItemCard v-for="item in data?.ideas" :key="item.id" :item="item" @delete="remove" @assign="assign" />
            <AuEmptyState v-if="!data?.ideas.length" title="Añade una idea cuando aparezca" class="py-8" />
          </SectionCard>
        </div>
      </div>
    </main>

    <AuDialog v-model:open="modalOpen" :title="selected ? 'Asignar plan' : 'Añadir a memoria'">
      <template v-if="selected">
        <p class="mb-4 break-words text-sm text-ink-muted">{{ selected.title }}</p>
        <div class="space-y-2">
          <AuButton v-for="event in upcoming" :key="event.id" block class="justify-between" @click="assignTo(event.date)">
            <span class="min-w-0 truncate">{{ event.name }}</span>
            <span class="shrink-0 text-xs text-ink-muted">{{ event.date }}</span>
          </AuButton>
        </div>
      </template>
      <form v-else class="space-y-4" @submit.prevent="submit">
        <AuField label="Qué quieres recordar" required>
          <AuInput v-model="form.title" autofocus placeholder="Ej. renovar el bono" />
        </AuField>
        <AuField label="Nota opcional">
          <AuTextarea v-model="form.description" placeholder="Añade contexto para tu yo futuro" rows="3" />
        </AuField>
        <div class="grid gap-3 sm:grid-cols-2">
          <AuField label="Tipo">
            <AuSelect v-model="form.kind" :items="KINDS" />
          </AuField>
          <AuField label="Caducidad">
            <AuInput v-model="form.expiration_date" type="date" />
          </AuField>
        </div>
        <AuButton type="submit" variant="primary" block>Guardar en Muninn</AuButton>
      </form>
    </AuDialog>
    <AuToaster />
  </div>
</template>
