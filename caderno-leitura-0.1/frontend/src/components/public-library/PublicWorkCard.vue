<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import type { WorkCardData } from '../../types/publicLibrary'
import { languageName, plural } from '../../utils/libraryFormat'

const props = defineProps<{ work: WorkCardData }>()

const facts = computed(() => [
  languageName(props.work.language),
  ...(props.work.year ? [String(props.work.year)] : []),
  ...(props.work.pages ? [plural(props.work.pages, 'página', 'páginas')] : []),
].join(' · '))
</script>

<template>
  <RouterLink :to="`/biblioteca/obra/${work.slug}`" class="publib-card">
    <span class="publib-card-title" :lang="work.language">{{ work.title }}</span>
    <span v-if="work.subtitle" class="publib-card-subtitle" :lang="work.language">{{ work.subtitle }}</span>
    <span v-if="work.authors.length" class="publib-card-author">{{ work.authors.join(', ') }}</span>
    <span class="publib-card-facts">{{ facts }}</span>
  </RouterLink>
</template>

<style scoped>
.publib-card {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 0;
  height: 100%;
  padding: 1rem;
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card, 10px);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.publib-card:hover {
  border-color: var(--color-accent);
}

.publib-card-title {
  font-size: 1.0625rem;
  font-weight: 650;
  line-height: 1.3;
}

.publib-card-subtitle,
.publib-card-facts {
  font-size: 0.875rem;
  color: var(--color-muted);
}

.publib-card-author {
  font-size: 0.9375rem;
}

.publib-card-facts {
  margin-top: auto;
  padding-top: 0.35rem;
}
</style>
