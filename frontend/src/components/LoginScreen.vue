<script setup lang="ts">
import { LogIn } from '@lucide/vue'
import { AuButton, AuLoginScreen } from 'audhumla'
</script>

<template>
  <AuLoginScreen title="Muninn" description="Tu memoria personal" logo="/icon-192.png">
    <AuButton as="a" href="/api/auth/login" variant="primary" size="lg" block :icon="LogIn">SSO</AuButton>
  </AuLoginScreen>
</template>
