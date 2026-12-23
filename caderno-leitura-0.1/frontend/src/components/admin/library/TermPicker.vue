<script setup lang="ts">
/** Escolhe termos do vocabulário pelo nome ou por qualquer sinônimo. */
import { computed, ref } from 'vue'
import type { AdminTerm } from '../../../types/publicLibrary'
import { FILTER_LABELS } from '../../../utils/libraryFilters'
import { normalizeText } from '../../../utils/libraryAdmin'
import Icon from '../../ui/Icon.vue'

const props = defineProps<{ terms: AdminTerm[]; label: string; inputId: string; single?: boolean }>()
const model = defineModel<number[]>({ required: true })
const query = ref('')

const byId = computed(() => new Map(props.terms.map((t) => [t.id, t])))
const index = computed(() => props.terms.filter((t) => t.is_active).map((term) => ({
  term, names: [...Object.values(term.names), ...Object.values(term.synonyms).flat()].map(normalizeText),
})))
const matches = computed(() => {
  const needle = normalizeText(query.value)
  if (needle.length < 2) return []
  return index.value.filter((i) => !model.value.includes(i.term.id) && i.names.some((n) => n.includes(needle)))
    .sort((a, b) => Number(b.names.some((n) => n.startsWith(needle))) - Number(a.names.some((n) => n.startsWith(needle))))
    .slice(0, 12).map((i) => i.term)
})

function add(id: number) {
  model.value = props.single ? [id] : [...model.value, id]
  query.value = ''
}

function addFirst() {
  if (matches.value[0]) add(matches.value[0].id)
}
</script>

<template>
  <div class="field">
    <label :for="inputId">{{ label }}</label>
    <ul v-if="model.length" class="adlib-tags">
      <li v-for="id in model" :key="id">
        <button type="button" class="secondary adlib-tag" :aria-label="`Tirar ${byId.get(id)?.label ?? id}`" @click="model = model.filter((x) => x !== id)">
          {{ byId.get(id)?.label ?? id }} <Icon name="x" :size="14" />
        </button>
      </li>
    </ul>
    <input :id="inputId" v-model="query" type="search" autocomplete="off" placeholder="Digite um nome ou sinônimo" @keydown.enter.prevent="addFirst" />
    <ul v-if="matches.length" class="adlib-tags" aria-label="Termos encontrados">
      <li v-for="term in matches" :key="term.id">
        <button type="button" class="quiet adlib-tag" @click="add(term.id)">{{ term.label }} ({{ FILTER_LABELS[term.kind] }})</button>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.adlib-tags {
  list-style: none;
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin: 0.4rem 0;
  padding: 0;
}

.adlib-tag {
  min-height: 44px;
  padding: 0.25rem 0.75rem;
  font-size: 0.875rem;
  font-weight: 500;
  white-space: normal;
}
</style>
