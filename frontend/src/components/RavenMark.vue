<script setup lang="ts">
withDefaults(defineProps<{ size?: number }>(), { size: 22 })
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 32 32" fill="none" aria-hidden="true">
    <path d="M25.8 5.2c-4.8-.2-8.3 1.2-10.6 4.1-1.6 2-2.2 4.3-2.1 6.7l-4.7-2.3 2.1 4.6-5.3 1.1 6.2 2.1c1.8 4 5.2 6.1 10.1 6.1-1.3-1.3-2-2.7-2-4.3 0-2.5 1.4-4.6 4.1-6.2 2.8-1.7 3.9-4.8 2.2-11.9Z" fill="currentColor"/>
    <path d="M10.5 22.1 6 25.9M14.2 24.9l-1.1 4.6M18.5 23.8l3.3 4.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="square"/>
    <circle cx="21.4" cy="10.8" r="1.2" fill="#09090B"/>
  </svg>
</template>
