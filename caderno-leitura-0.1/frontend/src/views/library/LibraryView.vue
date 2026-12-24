<script setup lang="ts">
import { computed, onMounted, ref, watchEffect } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { publicLibraryApi } from '../../api/publicLibrary'
import LibraryCatalog from '../../components/public-library/LibraryCatalog.vue'
import Icon from '../../components/ui/Icon.vue'
import { useReadingProgress } from '../../composables/useReadingProgress'
import { updateSeoMeta } from '../../composables/useSeoMeta'
import type { LibraryHome } from '../../types/publicLibrary'
import { plural } from '../../utils/libraryFormat'

const route = useRoute()
const progress = useReadingProgress()
const home = ref<LibraryHome | null>(null)
const searching = computed(() => Object.keys(route.query).length > 0)
const reading = computed(() => progress.books.value.slice(0, 4))

onMounted(async () => {
  progress.reload()
  // As áreas e os temas são um atalho: se falharem, a busca abaixo mostra o próprio erro.
  home.value = await publicLibraryApi.home().catch(() => null)
})

watchEffect(() => updateSeoMeta({
  title: 'Biblioteca de livros livres',
  description: 'Livros de domínio público e de acesso livre, em várias línguas, para ler online ou baixar em PDF. Grátis e sem cadastro.',
  canonicalUrl: `${window.location.origin}/biblioteca`,
  robots: searching.value ? 'noindex, nofollow' : 'index, follow',
}))

const percent = (page: number, pages: number) => Math.max(1, Math.round((page / pages) * 100))
</script>

<template>
  <div class="publib-home">
    <header class="page-header">
      <h1>Biblioteca</h1>
      <p class="publib-lead">
        Livros de domínio público e de acesso livre para ler online ou baixar em PDF. Grátis e sem cadastro.
        <RouterLink to="/biblioteca/sobre">Como funciona</RouterLink>
      </p>
    </header>

    <LibraryCatalog>
      <div v-if="!searching" class="publib-sections">
        <section v-if="reading.length" aria-labelledby="publib-reading">
          <h2 id="publib-reading">Continuar lendo</h2>
          <ul class="publib-reading">
            <li v-for="book in reading" :key="book.id">
              <RouterLink :to="`/biblioteca/obra/${book.slug}/ler`" class="publib-reading-link">
                <strong>{{ book.title }}</strong>
                <span v-if="book.text">{{ percent(book.page, book.pages) }}% lido</span>
                <span v-else>Página {{ book.page }} de {{ book.pages }} ({{ percent(book.page, book.pages) }}%)</span>
              </RouterLink>
              <button type="button" class="quiet publib-forget" :aria-label="`Tirar ${book.title} desta lista`" @click="progress.remove(book.id)">
                <Icon name="x" :size="18" />
              </button>
            </li>
          </ul>
        </section>

        <section v-if="home?.categories.length" aria-labelledby="publib-areas">
          <h2 id="publib-areas">Áreas</h2>
          <ul class="publib-areas">
            <li v-for="area in home.categories" :key="area.slug">
              <RouterLink :to="`/biblioteca/categoria/${area.slug}`" class="publib-area">
                <span>{{ area.label }}</span>
                <span class="publib-area-count">{{ plural(area.count, 'livro', 'livros') }}</span>
              </RouterLink>
            </li>
          </ul>
        </section>

        <section v-if="home?.themes.length || home?.shortcuts.length" aria-labelledby="publib-themes">
          <h2 id="publib-themes">Temas</h2>
          <ul class="publib-themes">
            <li v-for="item in home.shortcuts" :key="item.slug">
              <RouterLink :to="{ path: '/biblioteca', query: Object.fromEntries(Object.entries(item.filters).map(([k, v]) => [k, v.join(',')])) }" class="publib-theme">
                {{ item.label }}
              </RouterLink>
            </li>
            <li v-for="theme in home.themes" :key="theme.slug">
              <RouterLink :to="`/biblioteca/tema/${theme.slug}`" class="publib-theme">{{ theme.label }}</RouterLink>
            </li>
          </ul>
        </section>

        <h2 v-if="home?.total" class="publib-all">Todos os livros</h2>
      </div>
    </LibraryCatalog>
  </div>
</template>

<style scoped>
.publib-lead {
  max-width: 44rem;
  color: var(--color-muted);
}

.publib-lead a {
  display: flex;
  width: fit-content;
  align-items: center;
  min-height: 44px;
}

.publib-sections {
  display: flex;
  flex-direction: column;
  gap: 1.75rem;
  margin-top: 1.75rem;
}

.publib-sections h2 {
  margin: 0 0 0.75rem;
  font-size: 1.25rem;
}

.publib-sections .publib-all {
  margin: 0;
}

.publib-reading,
.publib-areas,
.publib-themes {
  list-style: none;
  margin: 0;
  padding: 0;
}

.publib-reading,
.publib-areas {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 14rem), 1fr));
  gap: 0.6rem;
}

.publib-reading li {
  display: flex;
  align-items: center;
  min-width: 0;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card, 10px);
}

.publib-reading-link {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  padding: 0.75rem 0 0.75rem 1rem;
  color: var(--color-text);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.publib-reading-link span,
.publib-area-count {
  font-size: 0.875rem;
  color: var(--color-muted);
}

.publib-reading .publib-forget.quiet.publib-forget {
  box-shadow: none; /* sem o relevo da superclasse Mecânica */
}

.publib-forget {
  min-width: 44px;
  min-height: 44px;
  padding: 0;
}

.publib-area {
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 100%;
  min-height: 44px;
  padding: 0.65rem 1rem;
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card, 10px);
  font-weight: 600;
  text-decoration: none;
}

.publib-area-count {
  font-weight: 400;
}

.publib-area:hover,
.publib-theme:hover,
.publib-reading li:hover {
  border-color: var(--color-accent);
}

.publib-themes {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.publib-theme {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 0.25rem 0.9rem;
  border: 1px solid var(--color-border-strong);
  border-radius: 999px;
  background: var(--color-surface);
  color: var(--color-text);
  font-size: 0.9375rem;
  text-decoration: none;
}
</style>
