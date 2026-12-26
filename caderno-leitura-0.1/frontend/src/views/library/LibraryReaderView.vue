<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, useTemplateRef, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { publicLibraryApi } from '../../api/publicLibrary'
import BookText from '../../components/public-library/BookText.vue'
import NoteInvite from '../../components/public-library/NoteInvite.vue'
import PdfPages, { type OutlineEntry } from '../../components/public-library/PdfPages.vue'
import Drawer from '../../components/ui/Drawer.vue'
import EmptyState from '../../components/ui/EmptyState.vue'
import ReaderDisplay from '../../components/public-library/ReaderDisplay.vue'
import ReadingNote from '../../components/public-library/ReadingNote.vue'
import ErrorNoticeCard from '../../components/ui/ErrorNoticeCard.vue'
import Icon from '../../components/ui/Icon.vue'
import { useAuth } from '../../composables/useAuth'
import { useReadingNotes, type NoteAnchor } from '../../composables/useReadingNotes'
import { useReadingProgress, type BookProgress } from '../../composables/useReadingProgress'
import { clampLetter, firstView, useReaderSettings, type ReaderView } from '../../composables/useReaderSettings'
import { updateSeoMeta } from '../../composables/useSeoMeta'
import { ApiError, errorMessage } from '../../services/api'
import type { WorkDetail } from '../../types/publicLibrary'
import { createBookFinder, type BookFinder, type PageSource } from '../../utils/bookFinder'
import { rightsSentence, workIdFromSlug } from '../../utils/libraryFormat'
import { openPdf, pageText } from '../../utils/pdfSource'
import { isRtl, SPREAD_MIN_WIDTH, type FitMode } from '../../utils/readerLayout'
import { fractionAt, titleAt, type Place, type ReadingTitle } from '../../utils/readingPosition'

const route = useRoute()
const progress = useReadingProgress()
const { settings, update, touch } = useReaderSettings()
const { isAuthenticated } = useAuth()
const pdf = useTemplateRef('pdf')
const text = useTemplateRef('text')
const work = ref<WorkDetail | null>(null)
const missing = ref(false)
const error = ref('')
const attempt = ref(0)
const view = ref<ReaderView>('pdf')
/** A tela do modo atual já mostrou o livro. */
const ready = ref(false)
/** Procurando no outro modo o trecho que estava aberto. */
const switching = ref(false)
const notice = ref('')
const finder = shallowRef<BookFinder | null>(null)
const place = ref<Place>({ unit: 0, offset: 0 })
const lastUnit = ref(0)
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
/** `?capitulo=`: vindo dos estudos, o livro abre no começo dele (spec 138, US5). */
const wantedChapter = typeof route.query.capitulo === 'string' ? route.query.capitulo : ''
let startPlace: Place = { unit: 0, offset: 0 }
/** O mesmo trecho nos dois modos, para ir e voltar sem sair do lugar. */
let pair: { page: number; place: Place } | null = null
let closed = false
let noticeTimer: ReturnType<typeof setTimeout> | undefined
let saving: ReturnType<typeof setTimeout> | undefined

const saved = computed(() => (work.value ? progress.books.value.find((b) => b.id === work.value!.id) : undefined))
const marks = computed(() => saved.value?.marks ?? [])
const textMarks = computed(() => saved.value?.textMarks ?? [])
const isMarked = computed(() => (view.value === 'pdf'
  ? marks.value.includes(page.value)
  : textMarks.value.some((m) => m.unit >= place.value.unit && m.unit <= lastUnit.value)))
const loading = computed(() => work.value !== null && !error.value && !ready.value)
const hasText = computed(() => work.value?.has_text === true)
const toc = computed(() => finder.value?.index.toc ?? [])
const fraction = computed(() => (finder.value ? fractionAt(finder.value.index, place.value) : 0))
const chapter = computed(() => titleAt(toc.value, place.value.unit))
const atEnd = computed(() => finder.value !== null && lastUnit.value >= finder.value.index.units - 1)
/** Capítulos para as anotações: `null` até o índice do texto chegar; nenhum no livro que só tem PDF. */
const noIndex = ref(false)
const chapters = computed(() => finder.value?.index.chapters ?? (work.value && (!hasText.value || noIndex.value) ? [] : null))
const workId = computed(() => work.value?.id ?? null)
const pageLabel = (value: number) => (view.value === 'pdf' ? `p. ${Math.round(value)}` : `${Math.min(100, Math.round(((value - 1) / Math.max(1, pages.value - 1)) * 100))}%`)
const notes = useReadingNotes({ workId, signedIn: isAuthenticated, settings, chapters, label: pageLabel })
const noteSource = computed(() => (view.value === 'pdf' ? `Página ${page.value}` : `${percent.value}% do livro`))
const percent = computed(() => (atEnd.value ? 100 : Math.min(99, Math.floor(fraction.value * 100))))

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
    page.value = startPage
    zoom.value = before?.zoom ?? 0
    pages.value = found.file.pages ?? before?.pages ?? 0
    let wanted = firstView(settings.value.view, before ? (before.text ? 'texto' : 'pdf') : null, touch, found.has_text === true)
    if (wanted === 'texto' || ((before?.text || wantedChapter) && found.has_text)) {
      try {
        await prepare(found, wanted, before)
      } catch (err) {
        if (err instanceof ApiError && err.status === 429) throw err
        wanted = 'pdf' // o texto falhou: o livro abre em PDF mesmo assim
        finder.value = null
      }
    }
    if (closed) return
    view.value = wanted
    work.value = found
    updateSeoMeta({
      title: `Ler ${found.title}`, description: '', canonicalUrl: `${window.location.origin}/biblioteca/obra/${found.slug}`, robots: 'noindex, nofollow',
    })
  } catch (err) {
    if (err instanceof ApiError && err.status === 404) missing.value = true
    else error.value = errorMessage(err)
  }
}

/** Âncora desconhecida: vale o último ponto lido. */
function chapterPlace(known: BookFinder): Place | null {
  const found = wantedChapter ? known.index.chapters.find((c) => c.anchor === wantedChapter) : undefined
  return found ? { unit: found.unit, offset: 0 } : null
}

/** Deixa pronto o ponto de abertura, mesmo que a última leitura tenha sido no outro modo. */
async function prepare(found: WorkDetail, wanted: ReaderView, before: BookProgress | undefined) {
  const known = await openFinder(found.id)
  const point = chapterPlace(known) ?? before?.text
  if (wanted === 'texto') {
    startPlace = point ?? (before && before.page > 1 ? await withPdf(found.file!.url, (source) => known.placeOfPage(source, before.page)) : { unit: 0, offset: 0 })
    place.value = startPlace
  } else if (point) {
    startPage = (await withPdf(found.file!.url, (source) => known.pageOfPlace(source, point))) ?? before?.page ?? 1
  }
}

let finding: Promise<BookFinder> | null = null

/** Um índice por livro, mesmo com dois pedidos ao mesmo tempo. */
async function openFinder(id: number): Promise<BookFinder> {
  if (finder.value) return finder.value
  finding ??= publicLibraryApi.textIndex(id)
    .then((index) => (finder.value ??= createBookFinder(index, async (part) => (await publicLibraryApi.textPart(id, part)).html)))
    .finally(() => { finding = null })
  return finding
}

/** Usa o PDF já aberto na tela ou abre um só para a procura. */
async function withPdf<T>(url: string, action: (source: PageSource) => Promise<T>): Promise<T> {
  const open = pdf.value?.document()
  if (open) return action({ pages: open.numPages, text: (n) => pageText(open, n) })
  const task = openPdf(url)
  try {
    const doc = await task.promise
    return await action({ pages: doc.numPages, text: (n) => pageText(doc, n) })
  } finally {
    void task.destroy()
  }
}

const samePlace = (a: Place, b: Place) => a.unit === b.unit && Math.abs(a.offset - b.offset) < 0.01

async function switchTo(next: ReaderView) {
  const w = work.value
  if (!w?.file || next === view.value || switching.value) return
  switching.value = true
  saveNow()
  try {
    const known = await openFinder(w.id)
    if (next === 'texto') {
      startPlace = pair?.page === page.value ? pair.place : await withPdf(w.file.url, (source) => known.placeOfPage(source, page.value))
      pair = { page: page.value, place: startPlace }
    } else {
      const from = text.value?.place() ?? place.value
      startPage = pair && samePlace(pair.place, from) ? pair.page
        : (await withPdf(w.file.url, (source) => known.pageOfPlace(source, from))) ?? estimatedPage()
      pair = { page: startPage, place: from }
    }
    if (closed) return
    ready.value = false
    if (next === 'texto') place.value = startPlace
    else {
      page.value = startPage
      typed.value = String(startPage)
    }
    view.value = next
    update({ view: next })
  } catch (err) {
    warn(err)
  } finally {
    switching.value = false
  }
}

const estimatedPage = () => Math.min(pages.value, Math.round(fraction.value * (pages.value - 1)) + 1)

function onPlace(next: Place, last: number, jump: boolean) {
  place.value = next
  lastUnit.value = last
  saveSoon()
  // O avanço no livro, em páginas: assim a regra é a mesma nos dois modos.
  notes.track({ page: 1 + fraction.value * Math.max(0, pages.value - 1), unit: next.unit, end: atEnd.value, jump: jump && !nearChapter })
}

// ---------------------------------------------------------------- lembretes de anotação (spec 138)

/** Passar pelo botão para o capítulo que já está na próxima página é continuar lendo. */
let nearChapter = false
let settling: ReturnType<typeof setTimeout> | undefined
let jumped = true
/** Trecho em que cada página do PDF começa. */
const unitOfPage = new Map<number, number | null>()

/** O convite por capítulo precisa do índice também no modo PDF. Sem sessão ou com os lembretes desligados, nada é pedido. */
async function learnChapters(): Promise<void> {
  const w = work.value
  if (!w || finder.value || !hasText.value) return
  noIndex.value = false
  try {
    await openFinder(w.id)
  } catch {
    noIndex.value = true
  }
}

async function locate(target: number): Promise<number | null> {
  const known = finder.value
  const open = pdf.value?.document()
  if (!known?.index.chapters.length || !open) return null
  if (!unitOfPage.has(target)) {
    try {
      unitOfPage.set(target, (await known.findPage({ pages: open.numPages, text: (n) => pageText(open, n) }, target))?.unit ?? null)
    } catch {
      return null // sem conexão: o convite deste ponto fica de fora
    }
  }
  return unitOfPage.get(target) ?? null
}

/** Conta a página do PDF depois que ela para na tela. */
function trackPage(jump: boolean) {
  jumped ||= jump
  clearTimeout(settling)
  const at = Date.now()
  settling = setTimeout(async () => {
    const target = page.value
    const unit = isAuthenticated.value && settings.value.reminders !== 'desligados' ? await locate(target) : null
    if (closed || view.value !== 'pdf' || page.value !== target) return
    notes.track({ page: target, unit, end: target >= pages.value, jump: jumped, at })
    jumped = false
  }, 500)
}

watch([workId, isAuthenticated, () => settings.value.reminders, displayOpen], ([id, signedIn, reminders, showing]) => {
  if (id !== null && signedIn && (reminders !== 'desligados' || showing)) void learnChapters()
})

async function openNote() {
  panelOpen.value = false
  if (view.value === 'pdf') {
    await learnChapters()
    const unit = await locate(page.value)
    if (closed) return
    if (unit !== null) notes.track({ page: page.value, unit, end: false })
  }
  if (noIndex.value) return say('Não foi possível ler os capítulos deste livro. Confira a conexão e tente de novo.')
  notes.annotate()
}

function closeNote() {
  notes.close()
  setTimeout(focusBook, 0)
}

function noteSaved(anchor: NoteAnchor) {
  notes.saved(anchor)
  say('Anotação salva nos seus estudos.')
  setTimeout(focusBook, 0)
}

function answer(action: () => void) {
  action()
  focusBook()
}

function onTextReady() {
  ready.value = true
  text.value?.focus()
}

/** Avisa sem fechar o livro: a leitura continua onde estava. */
function warn(err: unknown) {
  say(readFailure(err))
}

function say(message: string) {
  if (closed) return
  notice.value = message
  clearTimeout(noticeTimer)
  noticeTimer = setTimeout(() => { notice.value = '' }, 6000)
}

function readFailure(err: unknown): string {
  return err instanceof ApiError && err.status === 429
    ? 'Muitos livros foram abertos em pouco tempo nesta conexão. Tente de novo mais tarde.'
    : errorMessage(err)
}

function setLetter(change: number) {
  update({ letter: clampLetter(settings.value.letter + change) })
}

function goTitle(entry: ReadingTitle) {
  void text.value?.goTo({ unit: entry.unit, offset: 0 }, entry.anchor).catch(warn)
}

/** Capítulo anterior ou seguinte; no meio de um capítulo, "anterior" volta ao começo dele. */
function turnChapter(step: -1 | 1) {
  const now = toc.value[chapter.value]
  const target = step === -1 && now && place.value.unit > now.unit + 1 ? now : toc.value.find((_, i) => i === chapter.value + step)
  if (target) {
    const ahead = finder.value ? (fractionAt(finder.value.index, { unit: target.unit, offset: 0 }) - fraction.value) * pages.value : Infinity
    nearChapter = step === 1 && ahead <= 1
    void text.value?.goTo({ unit: target.unit, offset: 0 }, target.anchor).catch(warn).finally(() => { nearChapter = false })
  } else text.value?.turnScreen(step)
}

/** Marcadores valem nos dois modos (FR-008): o do outro modo é procurado na hora. */
async function openPageMark(mark: number) {
  if (view.value === 'pdf') return pdf.value?.goTo(mark)
  const w = work.value
  if (!w?.file || !finder.value) return
  switching.value = true
  try {
    await text.value?.goTo(await withPdf(w.file.url, (source) => finder.value!.placeOfPage(source, mark)))
  } catch (err) {
    warn(err)
  } finally {
    switching.value = false
  }
}

async function openTextMark(unit: number) {
  if (view.value === 'texto') return text.value?.goTo({ unit, offset: 0 })
  const w = work.value
  if (!w?.file) return
  switching.value = true
  try {
    const known = await openFinder(w.id)
    const found = await withPdf(w.file.url, (source) => known.pageOfPlace(source, { unit, offset: 0 }))
    if (found) pdf.value?.goTo(found)
  } catch (err) {
    warn(err)
  } finally {
    switching.value = false
  }
}

function retry() {
  attempt.value += 1
  pages.value = 0
  ready.value = false
  finder.value = null
  noIndex.value = false
  unitOfPage.clear()
  work.value = null
  void load()
}

function saveNow() {
  clearTimeout(saving)
  saving = undefined
  const w = work.value
  if (!w || !pages.value || !ready.value) return
  const entry = { id: w.id, slug: w.slug, title: w.title, pages: pages.value, zoom: zoom.value }
  if (view.value === 'pdf') progress.save({ ...entry, page: page.value })
  else progress.save({ ...entry, page: atEnd.value ? pages.value : estimatedPage(), text: place.value })
}

function saveSoon() {
  clearTimeout(saving)
  saving = setTimeout(saveNow, 700)
}

function onPage(value: number, jump: boolean) {
  page.value = value
  typed.value = String(value)
  saveSoon()
  trackPage(jump)
}

function onLoaded(count: number) {
  pages.value = count
  ready.value = true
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

function chooseView(next: ReaderView) {
  displayOpen.value = false
  void switchTo(next)
}

function toggleMark() {
  saveNow()
  if (!work.value) return
  if (view.value === 'pdf') progress.toggleMark(work.value.id, page.value)
  else {
    const title = toc.value[chapter.value]?.title
    progress.toggleTextMark(work.value.id, { unit: place.value.unit, label: `${title ? `${title}, ` : ''}${percent.value}%` }, lastUnit.value)
  }
}

function jump(action: () => void) {
  panelOpen.value = false
  action()
  // Depois que a gaveta devolve o foco ao botão, ele volta para o texto.
  setTimeout(focusBook, 0)
}

const focusBook = () => (view.value === 'pdf' ? pdf.value?.focus() : text.value?.focus())

function closeDisplay() {
  displayOpen.value = false
  setTimeout(focusBook, 0)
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
  if (panelOpen.value || displayOpen.value || notes.open.value || event.ctrlKey || event.metaKey || event.altKey || typing) return
  const onControl = event.target instanceof Element && event.target.closest('button, a') !== null
  if (event.key === ' ' && onControl) return // espaço aciona o botão em foco
  if (view.value === 'texto') {
    const step = ({ ' ': event.shiftKey ? -1 : 1, PageDown: 1, PageUp: -1 } as Record<string, -1 | 1 | undefined>)[event.key]
    if (step) text.value?.turnScreen(step)
    else if (event.key === '+' || event.key === '=') setLetter(1)
    else if (event.key === '-') setLetter(-1)
    else return
    event.preventDefault()
    return
  }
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
  closed = true
  clearTimeout(noticeTimer)
  clearTimeout(settling)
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
        <button v-if="hasText" type="button" class="quiet publib-tool publib-switch" :disabled="!ready || switching" :aria-label="view === 'pdf' ? 'Ler em texto' : 'Ver o PDF'" @click="switchTo(view === 'pdf' ? 'texto' : 'pdf')">{{ view === 'pdf' ? 'Texto' : 'PDF' }}</button>
        <button type="button" class="quiet publib-tool" aria-label="Sumário e marcadores" :disabled="!ready" @click="panelOpen = true"><Icon name="list" /></button>
        <button type="button" class="quiet publib-tool" :class="{ 'is-marked': isMarked }" :aria-pressed="isMarked" :aria-label="view === 'pdf' ? 'Marcar esta página' : 'Marcar este trecho'" :disabled="!ready" @click="toggleMark"><Icon name="bookmark" /></button>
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
      <p v-if="switching || notice" class="publib-switching" role="status">{{ switching ? 'Procurando o trecho…' : notice }}</p>
      <BookText
        v-if="view === 'texto' && finder" :key="`texto-${attempt}`" ref="text" :finder="finder" :start="startPlace" :settings="settings"
        :label="`Texto de ${work.title}`" :language="work.language" :rtl="isRtl(work.language)"
        @ready="onTextReady" @place="onPlace" @failed="error = readFailure($event)" @missed="warn"
      >
        <template #end>
          <p><strong>{{ work.title }}</strong><template v-if="work.authors.length">, {{ work.authors.join(', ') }}</template>.</p>
          <p v-if="work.source_name">
            O texto e as imagens vieram do {{ work.source_name }}, com o nosso agradecimento<template v-if="work.source_url">:
              <a :href="work.source_url" target="_blank" rel="noopener noreferrer">{{ work.source_url }}</a></template>.
          </p>
          <p>{{ rightsSentence(work.rights) }}</p>
        </template>
      </BookText>
      <PdfPages
        v-else :key="`pdf-${attempt}`" ref="pdf" :url="work.file.url" :start-page="startPage" :zoom="zoom" :label="`Páginas de ${work.title}`"
        :mode="settings.mode" :crop="settings.crop" :tap="settings.tap" :rtl="isRtl(work.language)"
        @loaded="onLoaded" @page="onPage" @scale="scale = $event" @outline="outline = $event" @failed="onFailed"
      />
      <!-- A região viva existe antes do convite, para ele ser anunciado sem mudar o foco (FR-004). -->
      <div aria-live="polite">
        <NoteInvite
          v-if="notes.card.value && !notes.open.value" :card="notes.card.value" :language="work.language"
          @annotate="notes.annotate" @later="answer(notes.later)" @skip="answer(notes.skip)" @off="answer(notes.turnOff)"
        />
      </div>
      <div v-if="view === 'texto'" class="publib-reader-bar" role="toolbar" aria-label="Navegação do livro">
        <button type="button" class="quiet publib-tool" :aria-label="toc.length ? 'Capítulo anterior' : 'Voltar uma tela'" :disabled="!ready" @click="turnChapter(-1)"><Icon name="chevron-left" /></button>
        <span class="publib-where"><strong>{{ percent }}%</strong> <span :lang="work.language">{{ toc[chapter]?.title }}</span></span>
        <button type="button" class="quiet publib-tool" :aria-label="toc.length ? 'Próximo capítulo' : 'Avançar uma tela'" :disabled="!ready || atEnd" @click="turnChapter(1)"><Icon name="chevron-right" /></button>
        <span class="publib-bar-gap is-small" />
        <button type="button" class="quiet publib-tool" aria-label="Diminuir a letra" :disabled="!ready" @click="setLetter(-1)"><Icon name="minus" /></button>
        <button type="button" class="quiet publib-tool publib-fit" :aria-label="`Exibição, letra ${settings.letter}`" aria-haspopup="dialog" :disabled="!ready" @click="displayOpen = true">Aa</button>
        <button type="button" class="quiet publib-tool" aria-label="Aumentar a letra" :disabled="!ready" @click="setLetter(1)"><Icon name="plus" /></button>
      </div>
      <div v-else class="publib-reader-bar" role="toolbar" aria-label="Navegação do livro">
        <button type="button" class="quiet publib-tool" aria-label="Página anterior" :disabled="page <= 1" @click="pdf?.turnPage(-1)"><Icon name="chevron-left" /></button>
        <form class="publib-goto" @submit.prevent="goTyped">
          <label for="publib-page-number" class="visually-hidden">Ir para a página</label>
          <input id="publib-page-number" v-model="typed" type="text" inputmode="numeric" autocomplete="off" maxlength="5" @focus="($event.target as HTMLInputElement).select()" @blur="goTyped" />
          <span class="publib-total">de {{ pages || '…' }}</span>
        </form>
        <button type="button" class="quiet publib-tool" aria-label="Próxima página" :disabled="page >= pages" @click="pdf?.turnPage(1)"><Icon name="chevron-right" /></button>
        <span class="publib-bar-gap" />
        <button type="button" class="quiet publib-tool" aria-label="Diminuir" :disabled="!ready" @click="setZoom(1 / 1.2)"><Icon name="minus" /></button>
        <button type="button" class="quiet publib-tool publib-fit" :aria-label="`Exibição, ${Math.round(scale * 100)}%`" aria-haspopup="dialog" :disabled="!ready" @click="displayOpen = true">{{ Math.round(scale * 100) }}%</button>
        <button type="button" class="quiet publib-tool" aria-label="Aumentar" :disabled="!ready" @click="setZoom(1.2)"><Icon name="plus" /></button>
      </div>
    </template>
    <p v-else class="publib-reader-loading" role="status">Abrindo o livro…</p>

    <ReaderDisplay :open="displayOpen" :settings="settings" :zoom="zoom" :can-spread="canSpread" :view="view" :has-text="hasText"
      :signed-in="isAuthenticated" :has-chapters="chapters === null ? null : chapters.length > 0" :reminders-off="notes.isOff.value" @remind="notes.turnOn"
      @close="closeDisplay" @mode="setMode" @change="update" @view="chooseView" />

    <ReadingNote
      v-if="isAuthenticated && work" :open="notes.open.value" :work-id="work.id" :title="work.title" :language="work.language" :chapters="chapters ?? []"
      :target="notes.target.value" :pending="notes.pending.value" :location="notes.location" :source="noteSource" @close="closeNote" @saved="noteSaved"
    />

    <Drawer :open="panelOpen" title="Sumário e marcadores" width="380px" @close="panelOpen = false">
      <button v-if="isAuthenticated" type="button" class="secondary publib-note-now" @click="openNote"><Icon name="pencil" :size="18" /> <span>Anotar agora</span></button>
      <h3 class="publib-panel-heading">Marcadores</h3>
      <ul v-if="marks.length || (hasText && textMarks.length)" class="publib-panel-list">
        <li v-for="mark in marks" :key="mark"><button type="button" class="quiet" @click="jump(() => openPageMark(mark))">Página {{ mark }}</button></li>
        <template v-if="hasText">
          <li v-for="mark in textMarks" :key="`t${mark.unit}`"><button type="button" class="quiet" @click="jump(() => openTextMark(mark.unit))">{{ mark.label }}</button></li>
        </template>
      </ul>
      <p v-else class="publib-panel-empty">Use o botão de marcador para guardar {{ view === 'pdf' ? 'uma página' : 'um trecho' }}.</p>
      <p v-if="!progress.persistent.value" class="publib-panel-empty">Este navegador não deixa guardar o progresso. Ele vale só enquanto esta página estiver aberta.</p>
      <h3 class="publib-panel-heading">Sumário</h3>
      <ul v-if="view === 'texto' && toc.length" class="publib-panel-list">
        <li v-for="(entry, index) in toc" :key="index" :style="{ paddingInlineStart: `${entry.depth}rem` }">
          <button type="button" class="quiet" :aria-current="index === chapter ? 'location' : undefined" @click="jump(() => goTitle(entry))">{{ entry.title }}</button>
        </li>
      </ul>
      <ul v-else-if="view === 'pdf' && outline.length" class="publib-panel-list">
        <li v-for="(entry, index) in outline" :key="index" :style="{ paddingInlineStart: `${entry.depth}rem` }">
          <button type="button" class="quiet" @click="jump(() => pdf?.openDest(entry.dest))">{{ entry.title }}</button>
        </li>
      </ul>
      <p v-else class="publib-panel-empty">Este livro não tem sumário.</p>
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

.publib-switch {
  padding-inline: 0.6rem;
  font-weight: 600;
}

.publib-switching {
  position: absolute;
  inset-inline: 0;
  top: 64px;
  z-index: 2;
  width: max-content;
  max-width: calc(100% - 1.5rem);
  margin: 0 auto;
  padding: 0.5rem 1rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  background: var(--color-surface);
}

.publib-where {
  flex: 0 1 22rem;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  text-align: center;
  font-variant-numeric: tabular-nums;
}

.publib-panel-list button[aria-current] {
  font-weight: 700;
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

.publib-note-now {
  width: 100%;
  min-height: 44px;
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
