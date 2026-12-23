<script setup lang="ts">
import { computed, ref, watch, watchEffect } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { publicLibraryApi } from '../../api/publicLibrary'
import LibraryCatalog from '../../components/public-library/LibraryCatalog.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import ErrorNoticeCard from '../../components/ui/ErrorNoticeCard.vue'
import { updateSeoMeta } from '../../composables/useSeoMeta'
import { ApiError, errorMessage } from '../../services/api'
import type { TermDetail } from '../../types/publicLibrary'
import { plural } from '../../utils/libraryFormat'

const props = defineProps<{ kind: 'tema' | 'categoria' }>()
const route = useRoute()
const router = useRouter()
const slug = computed(() => String(route.params.slug))
const term = ref<TermDetail | null>(null)
const missing = ref(false)
const error = ref('')

async function load() {
  error.value = ''
  missing.value = false
  try {
    const found = await publicLibraryApi.term(props.kind, slug.value)
    if (found.slug !== slug.value) {
      await router.replace(`/biblioteca/${props.kind}/${found.slug}`) // termo juntado em outro
      return
    }
    term.value = found
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) missing.value = true
    else error.value = errorMessage(err)
  }
}

watch(slug, load, { immediate: true })

watchEffect(() => updateSeoMeta({
  title: term.value ? `Livros sobre ${term.value.label}` : missing.value ? 'Tema não encontrado' : 'Biblioteca',
  description: term.value ? `${term.value.label}: ${plural(term.value.count, 'livro', 'livros')} de acesso livre para ler online ou baixar em PDF, sem cadastro.` : '',
  canonicalUrl: `${window.location.origin}${route.path}`,
  robots: term.value && !Object.keys(route.query).length ? 'index, follow' : 'noindex, nofollow',
}))
</script>

<template>
  <div class="publib-term">
    <nav class="publib-trail" aria-label="Você está em">
      <RouterLink to="/biblioteca">Biblioteca</RouterLink>
      <template v-if="term?.parent">
        <span aria-hidden="true">/</span>
        <RouterLink :to="`/biblioteca/categoria/${term.parent.slug}`">{{ term.parent.label }}</RouterLink>
      </template>
    </nav>

    <EmptyState v-if="missing" icon="search" heading-level="h1" title="Tema não encontrado" description="Ele pode ter mudado de nome ou ainda não ter livros.">
      <RouterLink to="/biblioteca" class="button primary">Ir para a biblioteca</RouterLink>
    </EmptyState>
    <ErrorNoticeCard v-else-if="error" :message="error" @retry="load" />

    <template v-else-if="term">
      <header class="page-header">
        <h1>{{ term.label }}</h1>
        <p v-if="term.synonyms.length" class="publib-synonyms">Também: {{ term.synonyms.join(', ') }}</p>
        <p v-if="term.children.length" class="publib-links">
          <span>Dentro de {{ term.label }}:</span>
          <RouterLink v-for="item in term.children" :key="item.slug" :to="`/biblioteca/${item.kind}/${item.slug}`">{{ item.label }} ({{ item.count }})</RouterLink>
        </p>
        <p v-if="term.related.length" class="publib-links">
          <span>Temas próximos:</span>
          <RouterLink v-for="item in term.related" :key="item.slug" :to="`/biblioteca/tema/${item.slug}`">{{ item.label }} ({{ item.count }})</RouterLink>
        </p>
      </header>
      <LibraryCatalog :fixed="{ key: kind, value: term.slug }" :heading="`Livros sobre ${term.label}`" />
    </template>
  </div>
</template>

<style scoped>
.publib-trail,
.publib-links {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  column-gap: 0.9rem;
  margin: 0;
}

.publib-trail a,
.publib-links a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--color-link);
}

.publib-synonyms {
  margin: 0.25rem 0 0;
  color: var(--color-muted);
}
</style>
