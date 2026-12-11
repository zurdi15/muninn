<script setup lang="ts">
import { AuSkeleton } from 'audhumla'
</script>

<template>
  <div class="grid gap-4 lg:grid-cols-2 lg:gap-6" aria-busy="true">
    <AuSkeleton class="h-96 rounded-card" />
    <AuSkeleton class="h-96 rounded-card" />
  </div>
</template>
