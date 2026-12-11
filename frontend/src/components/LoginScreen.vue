<script setup lang="ts">
import { LogIn } from '@lucide/vue'
import { AuButton, AuCard } from 'audhumla'
</script>

<template>
  <main class="flex min-h-dvh items-center justify-center px-4">
    <AuCard padding="lg" class="w-full max-w-sm text-center">
      <img src="/icon-192.png" alt="" class="mx-auto size-16" />
      <h1 class="mt-4 font-display text-lg font-semibold text-ink-strong">Munnin</h1>
      <p class="mt-1 text-sm text-ink-muted">Tu memoria personal</p>
      <AuButton as="a" href="/api/auth/login" variant="primary" size="lg" block :icon="LogIn" class="mt-6">SSO</AuButton>
    </AuCard>
  </main>
</template>
