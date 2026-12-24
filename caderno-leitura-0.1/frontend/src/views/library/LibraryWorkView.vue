<script setup lang="ts">
import { computed, ref, watch, watchEffect } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { publicLibraryApi } from '../../api/publicLibrary'
import PublicWorkGrid from '../../components/public-library/PublicWorkGrid.vue'
import WorkCover from '../../components/public-library/WorkCover.vue'
import RemovalRequestForm from '../../components/public-library/RemovalRequestForm.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import ErrorNoticeCard from '../../components/ui/ErrorNoticeCard.vue'
import Icon from '../../components/ui/Icon.vue'
import { useReadingProgress } from '../../composables/useReadingProgress'
import { updateSeoMeta } from '../../composables/useSeoMeta'
import { ApiError, errorMessage } from '../../services/api'
import type { PersonRole, WorkDetail, WorkPerson } from '../../types/publicLibrary'
import { FILTER_LABELS } from '../../utils/libraryFilters'
import { fileSize, languageName, lifeYears, plural, workIdFromSlug } from '../../utils/libraryFormat'

const ROLES: Record<PersonRole, string> = {
  autor: 'Autoria', tradutor: 'Tradução', organizador: 'Organização', ilustrador: 'Ilustração', prefaciador: 'Prefácio',
}
const LICENSES: Record<string, string> = { cc0: 'CC0', 'cc-by': 'CC BY', 'cc-by-sa': 'CC BY-SA', 'cc-by-nd': 'CC BY-ND' }

const route = useRoute()
const router = useRouter()
const progress = useReadingProgress()
const work = ref<WorkDetail | null>(null)
const missing = ref(false)
const error = ref('')

async function load() {
  const id = workIdFromSlug(route.params.slug)
  error.value = ''
  missing.value = id === null
  if (id === null) return
  try {
    const found = await publicLibraryApi.work(id)
    work.value = found
    if (found.slug !== route.params.slug) void router.replace(`/biblioteca/obra/${found.slug}`)
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) missing.value = true
    else error.value = errorMessage(err)
  }
}
watch(() => route.params.slug, load, { immediate: true })

const people = computed(() => {
  const groups = new Map<PersonRole, WorkPerson[]>()
  for (const person of work.value?.people ?? []) groups.set(person.role, [...(groups.get(person.role) ?? []), person])
  return [...groups]
})
const terms = computed(() => (['categoria', 'tema', 'epoca', 'lugar', 'genero'] as const)
  .map((kind) => ({ kind, items: (work.value?.terms ?? []).filter((t) => t.kind === kind) })).filter((g) => g.items.length))
const saved = computed(() => (work.value ? progress.books.value.find((b) => b.id === work.value!.id) : undefined))
const readLabel = computed(() => (saved.value && saved.value.page > 1 ? `Continuar da página ${saved.value.page}` : 'Ler online'))

const rightsText = computed(() => {
  const rights = work.value?.rights
  if (!rights) return ''
  if (rights.basis === 'licenca_aberta') return 'Publicado com licença livre, que permite copiar e distribuir.'
  if (rights.basis === 'dominio_publico') return 'Em domínio público no Brasil: todas as pessoas que criaram esta edição morreram há mais de 70 anos.'
  return 'Publicação conferida pela administração da biblioteca.'
})

const termLink = (kind: string, slug: string) =>
  kind === 'tema' || kind === 'categoria' ? `/biblioteca/${kind}/${slug}` : { path: '/biblioteca', query: { [kind]: slug } }

watchEffect(() => {
  const w = work.value
  const authors = w?.authors.join(', ')
  updateSeoMeta({
    title: w ? (authors ? `${w.title}, ${authors}` : w.title) : missing.value ? 'Livro não encontrado' : 'Livro da biblioteca',
    description: w ? (w.description || `Leia online ou baixe grátis ${w.title}${authors ? ` de ${authors}` : ''}. Sem cadastro.`).slice(0, 180) : '',
    canonicalUrl: `${window.location.origin}/biblioteca/obra/${w?.slug ?? route.params.slug}`,
    ogType: 'book',
    robots: w ? 'index, follow' : 'noindex, nofollow',
    jsonLd: w ? {
      '@context': 'https://schema.org', '@type': 'Book', name: w.title, inLanguage: w.language, isAccessibleForFree: true,
      url: `${window.location.origin}/biblioteca/obra/${w.slug}`,
      author: w.people.filter((p) => p.role === 'autor').map((p) => ({ '@type': 'Person', name: p.name })),
      ...(w.pages ? { numberOfPages: w.pages } : {}), ...(w.rights.license_url ? { license: w.rights.license_url } : {}),
    } : null,
  })
})
</script>

<template>
  <div class="publib-work">
    <nav aria-label="Você está em"><RouterLink to="/biblioteca" class="publib-back">Biblioteca</RouterLink></nav>

    <EmptyState v-if="missing" icon="book" heading-level="h1" title="Livro não encontrado" description="Ele pode ter sido retirado da biblioteca.">
      <RouterLink to="/biblioteca" class="button primary">Ver outros livros</RouterLink>
    </EmptyState>
    <ErrorNoticeCard v-else-if="error" :message="error" @retry="load" />

    <article v-else-if="work">
      <div class="publib-top">
        <RouterLink v-if="work.file" :to="`/biblioteca/obra/${work.slug}/ler`" class="publib-front" :aria-label="`Ler online: ${work.title}`">
          <WorkCover :cover="work.cover" :size="600" />
        </RouterLink>
        <div v-else class="publib-front"><WorkCover :cover="work.cover" :size="600" /></div>
        <div class="publib-intro">
          <header class="publib-head">
            <h1 :lang="work.language">{{ work.title }}</h1>
            <p v-if="work.subtitle" class="publib-subtitle" :lang="work.language">{{ work.subtitle }}</p>
            <p v-if="work.authors.length" class="publib-authors">{{ work.authors.join(', ') }}</p>
          </header>

          <div v-if="work.file" class="publib-actions">
            <RouterLink :to="`/biblioteca/obra/${work.slug}/ler`" class="button primary">
              <Icon name="book-open" :size="18" /> <span>{{ readLabel }}</span>
            </RouterLink>
            <a :href="`${work.file.url}?baixar=1`" class="button secondary" download>
              <Icon name="download" :size="18" /> <span>Baixar PDF ({{ fileSize(work.file.size) }})</span>
            </a>
          </div>
          <p v-else class="notice" role="status">O arquivo deste livro está indisponível no momento.</p>

          <p v-if="work.description" class="publib-description">{{ work.description }}</p>
        </div>
      </div>

      <div class="publib-details">
        <section aria-labelledby="publib-facts">
          <h2 id="publib-facts">Sobre esta edição</h2>
          <dl>
            <template v-for="[role, list] in people" :key="role">
              <dt>{{ ROLES[role] }}</dt>
              <dd>
                <span v-for="person in list" :key="person.id" class="publib-person">
                  <RouterLink v-if="role === 'autor'" :to="{ path: '/biblioteca', query: { autor: person.id } }">{{ person.name }}</RouterLink>
                  <template v-else>{{ person.name }}</template>
                  <template v-if="lifeYears(person.birth_year, person.death_year)"> ({{ lifeYears(person.birth_year, person.death_year) }})</template>
                </span>
              </dd>
            </template>
            <template v-if="work.original_title"><dt>Título original</dt><dd>{{ work.original_title }}</dd></template>
            <dt>Língua</dt>
            <dd>{{ languageName(work.language) }}</dd>
            <template v-if="work.year"><dt>Ano</dt><dd>{{ work.year }}</dd></template>
            <template v-if="work.pages"><dt>Tamanho</dt><dd>{{ plural(work.pages, 'página', 'páginas') }}</dd></template>
            <template v-if="work.source_name || work.source_url">
              <dt>Fonte</dt>
              <dd>
                <a v-if="work.source_url" :href="work.source_url" target="_blank" rel="noopener noreferrer">{{ work.source_name || work.source_url }}</a>
                <template v-else>{{ work.source_name }}</template>
              </dd>
            </template>
          </dl>
          <p v-if="work.file?.is_generated" class="publib-note">O PDF foi montado pelo Leitorum a partir do texto da fonte.</p>
        </section>

        <section aria-labelledby="publib-rights">
          <h2 id="publib-rights">Direitos</h2>
          <p>
            {{ rightsText }}
            <a v-if="work.rights.license_url" :href="work.rights.license_url" target="_blank" rel="noopener noreferrer">
              Licença {{ LICENSES[work.rights.license_code] ?? 'da obra' }}
            </a>
          </p>
          <template v-if="terms.length">
            <h2>Assuntos</h2>
            <dl>
              <template v-for="group in terms" :key="group.kind">
                <dt>{{ FILTER_LABELS[group.kind] }}</dt>
                <dd class="publib-terms">
                  <RouterLink v-for="term in group.items" :key="term.slug" :to="termLink(term.kind, term.slug)">{{ term.label }}</RouterLink>
                </dd>
              </template>
            </dl>
          </template>
        </section>
      </div>

      <section v-if="work.editions.length" class="publib-block" aria-labelledby="publib-editions">
        <h2 id="publib-editions">Outras edições e línguas</h2>
        <PublicWorkGrid :works="work.editions" />
      </section>
      <section v-if="work.similar.length" class="publib-block" aria-labelledby="publib-similar">
        <h2 id="publib-similar">Livros parecidos</h2>
        <PublicWorkGrid :works="work.similar" />
      </section>

      <details class="publib-block">
        <summary class="publib-report-summary">Avisar de um problema ou pedir a remoção</summary>
        <RemovalRequestForm :work-id="work.id" />
      </details>
    </article>
  </div>
</template>

<style scoped>
.publib-work a:not(.button) {
  color: var(--color-link);
}

.publib-back {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
}

.publib-top {
  display: flex;
  align-items: flex-start;
  gap: 2rem;
}

.publib-front {
  flex: 0 0 clamp(11rem, 24vw, 16rem);
}

.publib-front:empty {
  display: none;
}

.publib-intro {
  flex: 1;
  min-width: 0;
}

.publib-head {
  max-width: 48rem;
  overflow-wrap: anywhere;
}

.publib-head h1 {
  margin-bottom: 0.35rem;
}

.publib-subtitle,
.publib-authors {
  margin: 0 0 0.35rem;
  font-size: 1.125rem;
}

.publib-subtitle {
  color: var(--color-muted);
}

.publib-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin: 1.25rem 0;
}

.publib-description {
  max-width: 48rem;
  white-space: pre-line;
}

.publib-details {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
  gap: 1rem 2.5rem;
}

.publib-details h2,
.publib-block h2 {
  font-size: 1.25rem;
  margin: 1.25rem 0 0.5rem;
}

.publib-details dl {
  display: grid;
  grid-template-columns: minmax(6rem, auto) minmax(0, 1fr);
  gap: 0.4rem 1rem;
  margin: 0;
}

.publib-details dt {
  color: var(--color-muted);
}

.publib-details dd {
  margin: 0;
  overflow-wrap: anywhere;
}

.publib-person {
  display: block;
}

.publib-terms {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0.9rem;
}

.publib-note {
  color: var(--color-muted);
  font-size: 0.9375rem;
}

.publib-block {
  margin-top: 1.5rem;
}

.publib-report-summary {
  min-height: 44px;
  display: list-item;
  align-content: center;
  cursor: pointer;
}

@media (max-width: 767px) {
  .publib-top {
    flex-direction: column;
    align-items: stretch;
    gap: 1.25rem;
  }

  .publib-front {
    flex: none;
    width: 10.5rem;
    margin-inline: auto;
  }

  .publib-actions .button {
    width: 100%;
  }

  .publib-details dd a {
    display: inline-flex;
    align-items: center;
    min-height: 44px;
  }

  .publib-details dl {
    align-items: center;
  }
}
</style>
