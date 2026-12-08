<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import { X } from 'lucide-vue-next'

const props = defineProps<{
  open: boolean
  title: string
}>()

const emit = defineEmits<{
  close: []
}>()

const panel = ref<HTMLElement | null>(null)

watch(
  () => props.open,
  async (open) => {
    if (open) {
      await nextTick()
      panel.value?.focus()
    }
  },
)
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-20 flex items-end justify-center bg-black/70 p-2 backdrop-blur-sm sm:items-center sm:p-4"
      role="presentation"
      @click.self="$emit('close')"
    >
      <section
        ref="panel"
        class="card max-h-[calc(100dvh-1rem)] w-full max-w-md overflow-y-auto rounded-b-none p-4 outline-none sm:max-h-[calc(100dvh-2rem)] sm:rounded-xl sm:p-5"
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
        tabindex="-1"
        @keydown.esc="$emit('close')"
      >
        <div class="mb-5 flex items-start justify-between gap-3">
          <h2 id="modal-title" class="min-w-0 break-words font-medium text-zinc-100">{{ title }}</h2>
          <button
            class="touch-target shrink-0 rounded-lg text-zinc-500 hover:bg-zinc-800 hover:text-zinc-200"
            type="button"
            aria-label="Cerrar"
            @click="$emit('close')"
          >
            <X :size="18" />
          </button>
        </div>
        <slot />
      </section>
    </div>
  </Teleport>
</template>
