<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { libraryAdminApi } from '../api/publicLibrary'
import CollectorPanel from '../components/admin/library/CollectorPanel.vue'
import LibraryRequestsPanel from '../components/admin/library/LibraryRequestsPanel.vue'
import LibraryTermsPanel from '../components/admin/library/LibraryTermsPanel.vue'
import LibraryWorksPanel from '../components/admin/library/LibraryWorksPanel.vue'
import ErrorNoticeCard from '../components/ui/ErrorNoticeCard.vue'
import { ApiError, errorMessage } from '../services/api'
import type { AdminTerm, LibrarySummary } from '../types/publicLibrary'
import { fileSize, plural } from '../utils/libraryFormat'

type Section = 'livros' | 'coletor' | 'termos' | 'pedidos'
const section = ref<Section>('livros')
const initialStatus = ref<'' | 'conferencia'>('')
const summary = ref<LibrarySummary | null>(null)
const terms = ref<AdminTerm[]>([])
const error = ref('')

const sections = computed<[Section, string][]>(() => [
  ['livros', 'Livros'], ['coletor', 'Coletor'], ['termos', 'Vocabulário'],
  ['pedidos', summary.value?.open_requests ? `Pedidos (${summary.value.open_requests})` : 'Pedidos'],
])

async function load() {
  error.value = ''
  try {
    [summary.value, terms.value] = await Promise.all([libraryAdminApi.summary(), libraryAdminApi.terms()])
  } catch (err) {
    error.value = err instanceof ApiError && err.status === 404
      ? 'A biblioteca está desligada neste servidor. Para ligar, defina LEITORUM_LIBRARY=on e reinicie o serviço.'
      : errorMessage(err)
  }
}
function choose(next: Section, status: '' | 'conferencia' = '') {
  initialStatus.value = status
  section.value = next
}
onMounted(load)
</script>

<template>
  <div class="adlib">
    <header class="page-header">
      <p><RouterLink to="/admin" class="adlib-link">Administração</RouterLink></p>
      <h1>Administrar biblioteca</h1>
    </header>

    <ErrorNoticeCard v-if="error" title="Biblioteca indisponível" :message="error" @retry="load" />
    <template v-else-if="summary">
      <p>
        {{ plural(summary.by_status.publicada ?? 0, 'livro publicado', 'livros publicados') }},
        {{ summary.by_status.conferencia ?? 0 }} em conferência.
        Espaço: {{ fileSize(summary.used_bytes) }} de {{ fileSize(summary.max_bytes) }}, com {{ fileSize(summary.free_bytes) }} para usar.
        <a :href="libraryAdminApi.fileListUrl" download class="adlib-link">Baixar lista de arquivos</a>
      </p>
      <p v-if="summary.missing_files.length" class="notice error" role="alert">
        {{ plural(summary.missing_files.length, 'livro está sem o PDF no HD', 'livros estão sem o PDF no HD') }}: nº {{ summary.missing_files.slice(0, 20).join(', ') }}.
      </p>

      <div class="adlib-row adlib-sections" role="group" aria-label="Seções">
        <button v-for="[value, label] in sections" :key="value" type="button" :class="section === value ? 'primary' : 'secondary'" :aria-pressed="section === value" @click="choose(value)">{{ label }}</button>
      </div>

      <LibraryWorksPanel v-if="section === 'livros'" :terms="terms" :initial-status="initialStatus" @changed="load" />
      <CollectorPanel v-else-if="section === 'coletor'" :terms="terms" @changed="load" @review="choose('livros', 'conferencia')" />
      <LibraryTermsPanel v-else-if="section === 'termos'" :terms="terms" @changed="load" />
      <LibraryRequestsPanel v-else @changed="load" />
    </template>
  </div>
</template>

<style>
/* Compartilhado pelos painéis da administração da biblioteca; prefixo próprio, sem `scoped`. */
.adlib-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.adlib-row h2 {
  margin: 0;
}

.adlib-grow {
  flex: 1 1 14rem;
  overflow-wrap: anywhere;
}

.adlib select.adlib-auto {
  width: auto;
  max-width: 100%;
}

.adlib-link {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--color-link);
}

.adlib-list {
  list-style: none;
  margin: 0 0 1rem;
  padding: 0;
  display: grid;
  gap: 0.5rem;
}

.adlib-list > li {
  min-width: 0;
}

:root .adlib .adlib-list button.quiet.adlib-item {
  --quiet-border: var(--color-border);
  width: 100%;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.15rem;
  text-align: left;
  white-space: normal;
  overflow-wrap: anywhere;
}

.adlib-item span {
  font-size: 0.875rem;
  font-weight: 400;
  color: var(--color-muted);
}

.adlib-status {
  margin-bottom: 1.5rem;
}

.adlib-form,
.adlib-person {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
  gap: 0 1rem;
}

.adlib-person {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 8.5rem), 1fr));
  align-items: center;
  border-bottom: 1px solid var(--color-border);
  margin-bottom: 0.75rem;
}

.adlib-full {
  grid-column: 1 / -1;
}

.adlib-people {
  min-width: 0;
  margin: 0 0 1.25rem;
  padding: 1rem;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card, 10px);
}

.adlib-check {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  min-height: 44px;
}

.adlib-check input {
  width: 1.15rem;
  height: 1.15rem;
  min-height: 0;
  accent-color: var(--color-accent);
}
</style>
