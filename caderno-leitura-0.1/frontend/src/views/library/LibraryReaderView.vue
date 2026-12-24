<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, useTemplateRef } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { publicLibraryApi } from '../../api/publicLibrary'
import PdfPages, { type OutlineEntry } from '../../components/public-library/PdfPages.vue'
import Drawer from '../../components/ui/Drawer.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import ReaderDisplay from '../../components/public-library/ReaderDisplay.vue'
import ErrorNoticeCard from '../../components/ui/ErrorNoticeCard.vue'
import Icon from '../../components/ui/Icon.vue'
import { useReadingProgress } from '../../composables/useReadingProgress'
import { useReaderSettings } from '../../composables/useReaderSettings'
import { updateSeoMeta } from '../../composables/useSeoMeta'
import { ApiError, errorMessage } from '../../services/api'
import type { WorkDetail } from '../../types/publicLibrary'
import { workIdFromSlug } from '../../utils/libraryFormat'
import { isRtl, SPREAD_MIN_WIDTH, type FitMode } from '../../utils/readerLayout'

const route = useRoute()
const progress = useReadingProgress()
const { settings, update } = useReaderSettings()
const pdf = useTemplateRef('pdf')
const work = ref<WorkDetail | null>(null)
const missing = ref(false)
const error = ref('')
const attempt = ref(0)
const pages = ref(0)
const page = ref(1)
const typed = ref('1')
const zoom = ref(0)
const scale = ref(1)
const outline = ref<OutlineEntry[]>([])
const panelOpen = ref(false)
const displayOpen = ref(false)
const wideEnough = typeof window === 'undefined' ? null : window.matchMedia(`(min-width: ${SPREAD_MIN_WIDTH}px)`)
const canSpread = ref(wideEnough?.matches ?? false)
const isFull = ref(false)
const canFull = typeof document !== 'undefined' && document.fullscreenEnabled === true
let startPage = 1
let saving: ReturnType<typeof setTimeout> | undefined

const saved = computed(() => (work.value ? progress.books.value.find((b) => b.id === work.value!.id) : undefined))
const marks = computed(() => saved.value?.marks ?? [])
const isMarked = computed(() => marks.value.includes(page.value))
const loading = computed(() => work.value !== null && !error.value && pages.value === 0)

async function load() {
  const id = workIdFromSlug(route.params.slug)
  error.value = ''
  missing.value = id === null
  if (id === null) return
  try {
    const found = await publicLibraryApi.work(id)
    if (!found.file) {
      error.value = 'O arquivo deste livro está indisponível no momento.'
      return
    }
    progress.reload()
    const before = progress.find(id)
    startPage = before?.page ?? 1
    zoom.value = before?.zoom ?? 0
    work.value = found
    updateSeoMeta({
      title: `Ler ${found.title}`, description: '', canonicalUrl: `${window.location.origin}/biblioteca/obra/${found.slug}`, robots: 'noindex, nofollow',
    })
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) missing.value = true
    else error.value = errorMessage(err)
  }
}

function retry() {
  attempt.value += 1
  pages.value = 0
  work.value = null
  void load()
}

function saveNow() {
  clearTimeout(saving)
  saving = undefined
  const w = work.value
  if (w && pages.value) progress.save({ id: w.id, slug: w.slug, title: w.title, page: page.value, pages: pages.value, zoom: zoom.value })
}

function saveSoon() {
  clearTimeout(saving)
  saving = setTimeout(saveNow, 700)
}

function onPage(value: number) {
  page.value = value
  typed.value = String(value)
  saveSoon()
}

function onLoaded(count: number) {
  pages.value = count
  pdf.value?.focus()
}

function onFailed(status: number) {
  error.value = status === 429
    ? 'Muitos livros foram abertos em pouco tempo nesta conexão. Tente de novo mais tarde.'
    : status === 404
      ? 'O arquivo deste livro não está mais disponível.'
      : 'Não foi possível abrir este PDF. Confira a conexão e tente de novo, ou baixe o arquivo.'
}

function goTyped() {
  const wanted = Number.parseInt(typed.value, 10)
  if (Number.isFinite(wanted)) pdf.value?.goTo(wanted)
  typed.value = String(page.value)
}

function setZoom(factor: number) {
  zoom.value = factor === 0 ? 0 : Math.round(Math.min(5, Math.max(0.25, scale.value * factor)) * 100) / 100
  saveSoon()
}

function setMode(mode: FitMode) {
  zoom.value = 0
  update({ mode })
  saveSoon()
}

function toggleMark() {
  saveNow()
  if (work.value) progress.toggleMark(work.value.id, page.value)
}

function jump(action: () => void) {
  panelOpen.value = false
  action()
  // Depois que a gaveta devolve o foco ao botão, ele volta para o texto.
  setTimeout(() => pdf.value?.focus(), 0)
}

function closeDisplay() {
  displayOpen.value = false
  setTimeout(() => pdf.value?.focus(), 0)
}

async function toggleFull() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch {
    // o navegador recusou: a leitura segue na janela
  }
}

function onKey(event: KeyboardEvent) {
  const typing = event.target instanceof Element && event.target.closest('input, select, textarea') !== null
  if (panelOpen.value || displayOpen.value || event.ctrlKey || event.metaKey || event.altKey || typing) return
  const onControl = event.target instanceof Element && event.target.closest('button, a') !== null
  if (event.key === ' ' && onControl) return // espaço aciona o botão em foco
  const ahead = isRtl(work.value?.language) ? -1 : 1
  if (event.key === 'ArrowRight') pdf.value?.turnPage(ahead)
  else if (event.key === 'ArrowLeft') pdf.value?.turnPage(ahead === 1 ? -1 : 1)
  else if (event.key === ' ') pdf.value?.turnScreen(event.shiftKey ? -1 : 1)
  else if (event.key === 'PageDown') pdf.value?.turnScreen(1)
  else if (event.key === 'PageUp') pdf.value?.turnScreen(-1)
  else if (event.key === '+' || event.key === '=') setZoom(1.2)
  else if (event.key === '-') setZoom(1 / 1.2)
  else if (event.key === '0') setZoom(0)
  else return
  event.preventDefault()
}

const onFull = () => { isFull.value = document.fullscreenElement !== null }
const onWidth = () => { canSpread.value = wideEnough?.matches ?? false }
const onHide = () => { if (saving) saveNow() }

onMounted(() => {
  void load()
  window.addEventListener('keydown', onKey)
  window.addEventListener('pagehide', onHide)
  wideEnough?.addEventListener('change', onWidth)
  document.addEventListener('visibilitychange', onHide)
  document.addEventListener('fullscreenchange', onFull)
})

onBeforeUnmount(() => {
  onHide()
  window.removeEventListener('keydown', onKey)
  window.removeEventListener('pagehide', onHide)
  wideEnough?.removeEventListener('change', onWidth)
  document.removeEventListener('visibilitychange', onHide)
  document.removeEventListener('fullscreenchange', onFull)
  if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined)
})
</script>

<template>
  <div class="publib-reader">
    <header class="publib-reader-top">
      <RouterLink :to="missing ? '/biblioteca' : `/biblioteca/obra/${route.params.slug}`" class="button quiet publib-tool" aria-label="Voltar para a página do livro">
        <Icon name="chevron-left" :size="22" />
      </RouterLink>
      <h1 class="publib-reader-title" :lang="work?.language">{{ work?.title ?? 'Leitor' }}</h1>
      <template v-if="work?.file">
        <button type="button" class="quiet publib-tool" aria-label="Sumário e marcadores" :disabled="!pages" @click="panelOpen = true"><Icon name="list" /></button>
        <button type="button" class="quiet publib-tool" :class="{ 'is-marked': isMarked }" :aria-pressed="isMarked" aria-label="Marcar esta página" :disabled="!pages" @click="toggleMark"><Icon name="bookmark" /></button>
        <a :href="`${work.file.url}?baixar=1`" class="button quiet publib-tool" aria-label="Baixar PDF" download><Icon name="download" /></a>
        <button v-if="canFull" type="button" class="quiet publib-tool publib-wide" :aria-label="isFull ? 'Sair da tela cheia' : 'Tela cheia'" @click="toggleFull"><Icon :name="isFull ? 'minimize-2' : 'maximize-2'" /></button>
      </template>
    </header>

    <div v-if="missing || error" class="publib-reader-message">
      <EmptyState v-if="missing" icon="book" title="Livro não encontrado" description="Ele pode ter sido retirado da biblioteca.">
        <RouterLink to="/biblioteca" class="button primary">Ver outros livros</RouterLink>
      </EmptyState>
      <ErrorNoticeCard v-else title="Não foi possível abrir o livro" :message="error" @retry="retry" />
    </div>
    <template v-else-if="work?.file">
      <p v-if="loading" class="publib-reader-loading" role="status">Abrindo o livro…</p>
      <PdfPages
        :key="attempt" ref="pdf" :url="work.file.url" :start-page="startPage" :zoom="zoom" :label="`Páginas de ${work.title}`"
        :mode="settings.mode" :crop="settings.crop" :tap="settings.tap" :rtl="isRtl(work.language)"
        @loaded="onLoaded" @page="onPage" @scale="scale = $event" @outline="outline = $event" @failed="onFailed"
      />
      <div class="publib-reader-bar" role="toolbar" aria-label="Navegação do livro">
        <button type="button" class="quiet publib-tool" aria-label="Página anterior" :disabled="page <= 1" @click="pdf?.turnPage(-1)"><Icon name="chevron-left" /></button>
        <form class="publib-goto" @submit.prevent="goTyped">
          <label for="publib-page-number" class="visually-hidden">Ir para a página</label>
          <input id="publib-page-number" v-model="typed" type="text" inputmode="numeric" autocomplete="off" maxlength="5" @focus="($event.target as HTMLInputElement).select()" @blur="goTyped" />
          <span class="publib-total">de {{ pages || '…' }}</span>
        </form>
        <button type="button" class="quiet publib-tool" aria-label="Próxima página" :disabled="page >= pages" @click="pdf?.turnPage(1)"><Icon name="chevron-right" /></button>
        <span class="publib-bar-gap" />
        <button type="button" class="quiet publib-tool" aria-label="Diminuir" :disabled="!pages" @click="setZoom(1 / 1.2)"><Icon name="minus" /></button>
        <button type="button" class="quiet publib-tool publib-fit" :aria-label="`Exibição, ${Math.round(scale * 100)}%`" aria-haspopup="dialog" :disabled="!pages" @click="displayOpen = true">{{ Math.round(scale * 100) }}%</button>
        <button type="button" class="quiet publib-tool" aria-label="Aumentar" :disabled="!pages" @click="setZoom(1.2)"><Icon name="plus" /></button>
      </div>
    </template>
    <p v-else class="publib-reader-loading" role="status">Abrindo o livro…</p>

    <ReaderDisplay :open="displayOpen" :settings="settings" :zoom="zoom" :can-spread="canSpread" @close="closeDisplay" @mode="setMode" @change="update" />

    <Drawer :open="panelOpen" title="Sumário e marcadores" width="380px" @close="panelOpen = false">
      <h3 class="publib-panel-heading">Marcadores</h3>
      <ul v-if="marks.length" class="publib-panel-list">
        <li v-for="mark in marks" :key="mark"><button type="button" class="quiet" @click="jump(() => pdf?.goTo(mark))">Página {{ mark }}</button></li>
      </ul>
      <p v-else class="publib-panel-empty">Use o botão de marcador para guardar uma página.</p>
      <p v-if="!progress.persistent.value" class="publib-panel-empty">Este navegador não deixa guardar o progresso. Ele vale só enquanto esta página estiver aberta.</p>
      <h3 class="publib-panel-heading">Sumário</h3>
      <ul v-if="outline.length" class="publib-panel-list">
        <li v-for="(entry, index) in outline" :key="index" :style="{ paddingInlineStart: `${entry.depth}rem` }">
          <button type="button" class="quiet" @click="jump(() => pdf?.openDest(entry.dest))">{{ entry.title }}</button>
        </li>
      </ul>
      <p v-else class="publib-panel-empty">Este PDF não tem sumário.</p>
    </Drawer>
  </div>
</template>

<style scoped>
.publib-reader {
  position: fixed;
  inset: 0;
  z-index: 995;
  display: flex;
  flex-direction: column;
  background: var(--color-surface);
  color: var(--color-text);
}

.publib-reader-top,
.publib-reader-bar {
  display: flex;
  align-items: center;
  gap: 0.15rem;
  min-height: 52px;
  padding-inline: 0.4rem;
}

.publib-reader-top {
  border-bottom: 1px solid var(--color-border);
}

.publib-reader-bar {
  border-top: 1px solid var(--color-border);
  padding-bottom: env(safe-area-inset-bottom, 0px);
}

.publib-reader-title {
  flex: 1;
  min-width: 0;
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.publib-tool {
  min-width: 44px;
  min-height: 44px;
  padding: 0;
}

.publib-tool.is-marked :deep(svg) {
  fill: currentColor;
}

/* Ícones soltos ficam sem o relevo que a superclasse Mecânica dá aos botões. */
:root .publib-reader .publib-tool.quiet {
  box-shadow: none;
}

.publib-fit {
  min-width: 3.75rem;
  font-variant-numeric: tabular-nums;
}

.publib-goto {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.publib-goto input {
  width: 3.75rem;
  min-height: 44px;
  padding-inline: 0.4rem;
  text-align: center;
}

.publib-bar-gap {
  flex: 1;
}

.publib-reader-loading,
.publib-reader-message {
  margin: 0;
  padding: 2rem 1rem;
  text-align: center;
}

.publib-panel-heading {
  margin: 1rem 0 0.25rem;
  font-size: 1rem;
}

.publib-panel-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.publib-panel-list button {
  width: 100%;
  min-height: 44px;
  justify-content: flex-start;
  text-align: left;
  white-space: normal;
  font-weight: 500;
}

.publib-panel-empty {
  margin: 0.25rem 0;
  color: var(--color-muted);
}

@media (max-width: 399px) {
  .publib-wide {
    display: none;
  }

  .publib-goto input {
    width: 3.25rem;
  }

  .publib-fit {
    min-width: 3.25rem;
  }
}

@media (max-width: 359px) {
  .publib-total {
    display: none;
  }
}

@media (min-width: 768px) {
  .publib-reader-bar {
    justify-content: center;
    gap: 0.4rem;
  }

  .publib-bar-gap {
    flex: 0 0 1.5rem;
  }
}
</style>
