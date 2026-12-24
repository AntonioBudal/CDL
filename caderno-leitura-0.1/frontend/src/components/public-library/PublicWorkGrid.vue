<script setup lang="ts">
import type { WorkCardData } from '../../types/publicLibrary'
import PublicWorkCard from './PublicWorkCard.vue'

defineProps<{ works: WorkCardData[] }>()
</script>

<template>
  <ul class="publib-grid">
    <li v-for="work in works" :key="work.id"><PublicWorkCard :work="work" /></li>
  </ul>
</template>

<style scoped>
.publib-grid {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 9.5rem), 1fr));
  gap: 0.75rem;
}

.publib-grid > li {
  min-width: 0;
}
</style>
