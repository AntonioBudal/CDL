<script setup lang="ts">
/** Filtros independentes com contagem. Áreas, épocas e lugares são árvores; o resto é lista. */
import { computed, ref } from 'vue'
import Icon from '../ui/Icon.vue'
import type { FacetOption } from '../../types/publicLibrary'
import { FILTER_KEYS, FILTER_LABELS, treeRows, type FilterKey, type LibraryFilters, type TreeRow } from '../../utils/libraryFilters'
import { languageName } from '../../utils/libraryFormat'
import { formatNumber } from '../../i18n/format'

const props = defineProps<{
  facets: Record<string, FacetOption[]>
  selected: Record<string, FacetOption[]>
  filters: LibraryFilters
  /** Prefixo dos ids: o painel existe na lateral e na gaveta do celular. */
  idPrefix: string
}>()
const emit = defineEmits<{ toggle: [key: FilterKey, value: string, parents: Record<string, string | null>] }>()

const SHORT = 8
const opened = ref<Record<string, Set<string>>>({})
const expanded = ref<Set<FilterKey>>(new Set())

interface Group { key: FilterKey; rows: TreeRow[]; hidden: number; parents: Record<string, string | null> }

const groups = computed<Group[]>(() => FILTER_KEYS.flatMap((key): Group[] => {
  const options = [...(props.facets[key] ?? [])]
  // O que está marcado aparece sempre, para poder ser desmarcado.
  for (const item of props.selected[key] ?? []) if (!options.some((o) => o.value === item.value)) options.unshift(item)
  if (!options.length) return []
  const rows = treeRows(
    options.map((o) => (key === 'lingua' ? { ...o, label: languageName(o.value) } : o)),
    props.filters[key], opened.value[key] ?? new Set(),
  )
  const visible = expanded.value.has(key) ? rows : rows.filter((r, i) => i < SHORT || r.depth > 0 || props.filters[key].includes(r.value))
  return [{ key, rows: visible, hidden: rows.length - visible.length, parents: Object.fromEntries(options.map((o) => [o.value, o.parent])) }]
}))

function toggleBranch(key: FilterKey, value: string) {
  const next = new Set(opened.value[key] ?? [])
  if (!next.delete(value)) next.add(value)
  opened.value = { ...opened.value, [key]: next }
}

function toggleExpanded(key: FilterKey) {
  const next = new Set(expanded.value)
  if (!next.delete(key)) next.add(key)
  expanded.value = next
}
</script>

<template>
  <div class="publib-filters">
    <details v-for="(group, index) in groups" :key="group.key" class="publib-filter" :open="index < 3 || filters[group.key].length > 0">
      <summary class="publib-filter-summary">
        <span>{{ FILTER_LABELS[group.key] }}</span>
        <Icon name="chevron-down" :size="16" class="publib-filter-chevron" />
      </summary>
      <ul class="publib-options">
        <li v-for="row in group.rows" :key="row.value" class="publib-option" :style="{ paddingInlineStart: `${row.depth * 1.1}rem` }">
          <label class="publib-option-label" :for="`${idPrefix}-${group.key}-${row.value}`">
            <input
              :id="`${idPrefix}-${group.key}-${row.value}`"
              type="checkbox"
              :checked="filters[group.key].includes(row.value)"
              @change="emit('toggle', group.key, row.value, group.parents)"
            />
            <span class="publib-option-name">{{ row.label }}</span>
            <span v-if="row.count" class="publib-option-count">{{ formatNumber(row.count) }}</span>
          </label>
          <button
            v-if="row.hasChildren"
            type="button"
            class="quiet publib-branch"
            :aria-expanded="row.isOpen"
            :aria-label="`${row.isOpen ? 'Recolher' : 'Abrir'} ${row.label}`"
            @click="toggleBranch(group.key, row.value)"
          >
            <Icon :name="row.isOpen ? 'chevron-up' : 'chevron-down'" :size="16" />
          </button>
        </li>
      </ul>
      <button v-if="group.hidden || expanded.has(group.key)" type="button" class="quiet publib-more" @click="toggleExpanded(group.key)">
        {{ expanded.has(group.key) ? 'Ver menos' : `Ver mais ${group.hidden}` }}
      </button>
    </details>
  </div>
</template>

<style scoped>
.publib-filter {
  border-bottom: 1px solid var(--color-border);
}

.publib-filter-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 44px;
  font-weight: 650;
  cursor: pointer;
  list-style: none;
}

.publib-filter-summary::-webkit-details-marker {
  display: none;
}

.publib-filter[open] .publib-filter-chevron {
  transform: rotate(180deg);
}

.publib-options {
  list-style: none;
  margin: 0;
  padding: 0 0 0.5rem;
}

.publib-option {
  display: flex;
  align-items: center;
}

.publib-option-label {
  flex: 1;
  min-width: 0;
  min-height: 44px;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  font-size: 0.9375rem;
  cursor: pointer;
}

.publib-option-label input {
  width: 1.15rem;
  min-width: 1.15rem;
  height: 1.15rem;
  min-height: 0;
  padding: 0;
  box-shadow: none;
  accent-color: var(--color-accent);
}

.publib-option-name {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
}

.publib-option-count {
  font-size: 0.8125rem;
  font-variant-numeric: tabular-nums;
  color: var(--color-muted);
}

.publib-branch {
  min-width: 44px;
  min-height: 44px;
  padding: 0;
}

.publib-filter .publib-branch.quiet.publib-branch,
.publib-filter .publib-more.quiet.publib-more {
  box-shadow: none; /* sem o relevo da superclasse Mecânica */
}

.publib-more {
  min-height: 44px;
  margin-bottom: 0.5rem;
  padding-inline: 0.5rem;
  font-size: 0.875rem;
}

@media (pointer: fine) and (min-width: 1024px) {
  .publib-option-label,
  .publib-branch {
    min-height: 34px;
  }
}
</style>
