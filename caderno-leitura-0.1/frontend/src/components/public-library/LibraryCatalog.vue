<script setup lang="ts">
/** Busca, filtros e resultados. O endereço da página guarda tudo: dá para copiar, favoritar e voltar. */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { publicLibraryApi } from '../../api/publicLibrary'
import { errorMessage } from '../../services/api'
import type { WorkList } from '../../types/publicLibrary'
import {
  apiQuery, clearFilters, countFilters, FILTER_KEYS, readFilters, SORT_LABELS, toggleFilter, writeFilters,
  type FilterKey, type LibraryFilters, type LibrarySort,
} from '../../utils/libraryFilters'
import { languageName, plural } from '../../utils/libraryFormat'
import Drawer from '../ui/Drawer.vue'
import EmptyState from '../ui/EmptyState.vue'
import ErrorNoticeCard from '../ui/ErrorNoticeCard.vue'
import Icon from '../ui/Icon.vue'
import LibraryFilterPanel from './LibraryFilterPanel.vue'
import PublicWorkGrid from './PublicWorkGrid.vue'

const props = defineProps<{ fixed?: { key: FilterKey; value: string } | null; heading?: string }>()

const route = useRoute()
const router = useRouter()
const filters = computed(() => readFilters(route.query))
const list = ref<WorkList | null>(null)
const error = ref('')
const loading = ref(false)
const drawerOpen = ref(false)
const text = ref(filters.value.q)
const resultsRef = ref<HTMLElement | null>(null)
let typing: ReturnType<typeof setTimeout> | undefined
let controller: AbortController | null = null

async function load() {
  controller?.abort()
  const current = (controller = new AbortController())
  loading.value = true
  error.value = ''
  try {
    list.value = await publicLibraryApi.works(apiQuery(filters.value, props.fixed), current.signal)
  } catch (err) {
    if (!current.signal.aborted) error.value = errorMessage(err)
  } finally {
    if (controller === current) loading.value = false
  }
}

function go(next: LibraryFilters, replace = false) {
  clearTimeout(typing)
  const target = { path: route.path, query: writeFilters(next) }
  void (replace ? router.replace(target) : router.push(target))
}

function onType() {
  clearTimeout(typing)
  typing = setTimeout(() => go({ ...filters.value, q: text.value, pagina: 1 }, true), 350)
}

const toggle = (key: FilterKey, value: string, parents: Record<string, string | null> = {}) =>
  go(toggleFilter(filters.value, key, value, parents))

function toPage(page: number) {
  go({ ...filters.value, pagina: page })
  resultsRef.value?.focus({ preventScroll: true })
  resultsRef.value?.scrollIntoView({ block: 'start' })
}

const isFixed = (key: FilterKey, value: string) => props.fixed?.key === key && props.fixed.value === value

const chips = computed(() => FILTER_KEYS.flatMap((key) => filters.value[key].filter((v) => !isFixed(key, v)).map((value) => ({
  key, value,
  label: key === 'lingua' ? languageName(value) : list.value?.selected[key]?.find((o) => o.value === value)?.label ?? value,
}))))

// O tema ou a categoria da própria página não é um filtro que se possa desmarcar.
const panelData = computed(() => {
  const strip = (all: Record<string, { value: string; label: string; count: number; parent: string | null }[]>) => {
    if (!props.fixed) return all
    const { key, value } = props.fixed
    const options = all[key] ?? []
    const inside = new Set<string>()
    if (key === 'categoria') for (let i = 0; i < 4; i += 1) for (const o of options) if (o.parent === value || inside.has(o.parent ?? '')) inside.add(o.value)
    return { ...all, [key]: options.filter((o) => o.value !== value && (key !== 'categoria' || inside.has(o.value))) }
  }
  return { facets: strip(list.value?.facets ?? {}), selected: strip(list.value?.selected ?? {}) }
})

const suggestions = computed(() => (list.value?.suggestions ?? []).filter(
  (s) => (s.kind === 'tema' || s.kind === 'categoria') && !isFixed(s.kind, s.slug)))
const active = computed(() => countFilters(filters.value))
const status = computed(() => (loading.value && !list.value ? 'Carregando…' : list.value ? plural(list.value.total, 'livro', 'livros') : ''))

watch(() => [route.path, apiQuery(filters.value, props.fixed)], () => {
  if (document.activeElement?.id !== 'publib-q') text.value = filters.value.q
  void load()
}, { immediate: true })

onBeforeUnmount(() => {
  clearTimeout(typing)
  controller?.abort()
})
</script>

<template>
  <section class="publib-catalog" :aria-label="heading || 'Livros'">
    <form class="publib-search" role="search" @submit.prevent="go({ ...filters, q: text, pagina: 1 })">
      <label for="publib-q" class="visually-hidden">Buscar por título, autor ou tema</label>
      <input id="publib-q" v-model="text" type="search" maxlength="200" autocomplete="off" placeholder="Título, autor ou tema" @input="onType" />
      <button type="submit" class="primary">
        <Icon name="search" :size="18" />
        <span>Buscar</span>
      </button>
    </form>

    <p v-if="suggestions.length" class="publib-suggestions">
      <span>Ver tudo sobre:</span>
      <RouterLink v-for="s in suggestions" :key="`${s.kind}-${s.slug}`" :to="`/biblioteca/${s.kind}/${s.slug}`" class="publib-chip">
        {{ s.label }} <span class="publib-chip-count">{{ s.count }}</span>
      </RouterLink>
    </p>

    <slot />

    <div class="publib-columns">
      <aside class="publib-sidebar" aria-label="Filtros">
        <LibraryFilterPanel id-prefix="lado" v-bind="panelData" :filters="filters" @toggle="toggle" />
      </aside>

      <div ref="resultsRef" class="publib-results" tabindex="-1">
        <div class="publib-bar">
          <p class="publib-status" role="status">{{ status }}</p>
          <button type="button" class="secondary publib-open-filters" @click="drawerOpen = true">
            <Icon name="sliders" :size="18" />
            <span>Filtros{{ active ? ` (${active})` : '' }}</span>
          </button>
          <label class="publib-sort">
            <span class="visually-hidden">Ordenar por</span>
            <select :value="filters.ordem" @change="go({ ...filters, ordem: ($event.target as HTMLSelectElement).value as LibrarySort, pagina: 1 })">
              <option v-for="(label, value) in SORT_LABELS" :key="value" :value="value">{{ label }}</option>
            </select>
          </label>
        </div>

        <ul v-if="chips.length" class="publib-chips" aria-label="Filtros marcados">
          <li v-for="chip in chips" :key="`${chip.key}-${chip.value}`">
            <button type="button" class="secondary publib-chip" :aria-label="`Tirar o filtro ${chip.label}`" @click="toggle(chip.key, chip.value)">
              {{ chip.label }} <Icon name="x" :size="14" />
            </button>
          </li>
          <li><button type="button" class="quiet publib-chip" @click="go(clearFilters(filters))">Limpar filtros</button></li>
        </ul>

        <ErrorNoticeCard v-if="error" title="Não foi possível carregar os livros" :message="error" @retry="load" />
        <template v-else-if="list">
          <PublicWorkGrid v-if="list.items.length" :works="list.items" :aria-busy="loading" />
          <EmptyState v-else icon="search" title="Nenhum livro encontrado" description="Tente outra palavra ou tire um dos filtros.">
            <button v-if="active" type="button" class="primary" @click="go(clearFilters(filters))">Limpar filtros</button>
          </EmptyState>
          <nav v-if="list.pages > 1" class="publib-pages" aria-label="Páginas de resultados">
            <button type="button" class="secondary" :disabled="list.page <= 1" @click="toPage(list.page - 1)">Anterior</button>
            <span>Página {{ list.page }} de {{ list.pages }}</span>
            <button type="button" class="secondary" :disabled="list.page >= list.pages" @click="toPage(list.page + 1)">Próxima</button>
          </nav>
        </template>
      </div>
    </div>

    <Drawer :open="drawerOpen" title="Filtros" width="360px" @close="drawerOpen = false">
      <LibraryFilterPanel id-prefix="gaveta" v-bind="panelData" :filters="filters" @toggle="toggle" />
      <template #footer>
        <button type="button" class="primary publib-apply" @click="drawerOpen = false">Ver {{ status }}</button>
      </template>
    </Drawer>
  </section>
</template>

<style scoped>
.publib-search {
  display: flex;
  gap: 0.5rem;
  max-width: 44rem;
}

.publib-search input {
  flex: 1;
}

.publib-suggestions,
.publib-chips {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin: 0.75rem 0 0;
  padding: 0;
  list-style: none;
}

.publib-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  min-height: 44px;
  padding: 0.25rem 0.85rem;
  border: 1px solid var(--color-border-strong);
  border-radius: 999px;
  background: var(--color-surface);
  color: var(--color-text);
  font-size: 0.9375rem;
  font-weight: 500;
  text-decoration: none;
  white-space: normal;
}

a.publib-chip:hover {
  border-color: var(--color-accent);
}

.publib-chip-count {
  color: var(--color-muted);
  font-size: 0.8125rem;
}

.publib-columns {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 2rem;
  margin-top: 1.5rem;
}

.publib-sidebar {
  display: none;
}

.publib-results {
  min-width: 0;
  outline: none;
  scroll-margin-top: 1rem;
}

.publib-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.publib-status {
  margin: 0 auto 0 0;
  font-weight: 650;
}

.publib-sort select {
  width: auto;
  max-width: 100%;
}

.publib-chips {
  margin: 0 0 1rem;
}

.publib-pages {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  margin-top: 1.5rem;
}

.publib-apply {
  width: 100%;
}

@media (min-width: 1024px) {
  .publib-columns {
    grid-template-columns: 16rem minmax(0, 1fr);
  }

  .publib-sidebar {
    display: block;
  }

  .publib-open-filters {
    display: none;
  }
}
</style>
