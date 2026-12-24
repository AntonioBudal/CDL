<script setup lang="ts">
/**
 * Páginas do PDF em linhas de uma ou duas, com corte de margens só visual (specs 130, FR-014, e 135). Só as páginas próximas da
 * tela são desenhadas e só as partes usadas do arquivo são baixadas. O pdf.js 6 não usa `eval`; aqui também fica sem
 * WebAssembly, sem formulários e sem scripts do PDF.
 */
import { computed, nextTick, onBeforeUnmount, onMounted, ref, shallowRef, triggerRef, watch } from 'vue'
import { getDocument, GlobalWorkerOptions, TextLayer } from 'pdfjs-dist/legacy/build/pdf.min.mjs'
import type { PDFDocumentProxy, PDFPageProxy, RenderTask } from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url'
import {
  baseScale, bookBoxes, contentBox, effectiveMode, FULL, GAP, layoutPages, rowCount, rowOf, rowPages, samplePages, screenStep, tapStep,
  visibleBox, type BookBoxes, type FitMode, type Measure, type Size,
} from '../../utils/readerLayout'

export interface OutlineEntry { title: string; depth: number; dest: unknown }

const props = defineProps<{
  url: string; startPage: number; zoom: number; label: string; mode: FitMode; crop: boolean; tap: boolean; rtl: boolean
}>()
const emit = defineEmits<{
  loaded: [pages: number]
  page: [page: number]
  scale: [scale: number]
  outline: [entries: OutlineEntry[]]
  failed: [status: number]
}>()

const MAX_CANVAS_PIXELS = 12_000_000
const KEEP = 3
const SAMPLE_WIDTH = 300

const scroller = ref<HTMLElement | null>(null)
const sizes = shallowRef<Size[]>([])
const common = shallowRef<Size>({ width: 600, height: 800 })
const viewport = shallowRef<Size>({ width: 600, height: 800 })
const book = shallowRef<BookBoxes | null>(null)
const measured = shallowRef(new Map<number, Measure>())
/** Cópias de `props`: a mudança passa por `relayout`, que guarda o ponto de leitura antes. */
const view = shallowRef({ zoom: props.zoom, mode: props.mode, crop: props.crop })

const mode = computed(() => effectiveMode(view.value.mode, viewport.value.width))
/** Uma linha por tela, com encaixe: só nos modos de página inteira e sem zoom manual. */
const paged = computed(() => mode.value !== 'largura' && view.value.zoom === 0)
const reference = computed<Size>(() => {
  const box = (view.value.crop && book.value?.[1]) || FULL
  return { width: common.value.width * (box.x1 - box.x0), height: common.value.height * (box.y1 - box.y0) }
})
const input = computed(() => ({ reference: reference.value, viewport: viewport.value, mode: mode.value, zoom: view.value.zoom }))
const base = computed(() => baseScale(input.value))
const layout = computed(() => layoutPages({
  ...input.value, sizes: sizes.value,
  boxes: sizes.value.map((_, index) => visibleBox(index, view.value.crop ? book.value : null, measured.value)),
}))
const rows = computed(() => Array.from({ length: rowCount(sizes.value.length, mode.value) }, (_, row) => rowPages(row, sizes.value.length, mode.value)))

interface Drawn { scale: number; task?: RenderTask; text?: InstanceType<typeof TextLayer>; page?: PDFPageProxy; cancelled: boolean }

GlobalWorkerOptions.workerSrc = workerUrl
let task: ReturnType<typeof getDocument> | null = null
let doc: PDFDocumentProxy | null = null
let observer: ResizeObserver | null = null
let timer: ReturnType<typeof setTimeout> | undefined
let current = 0
let closed = false
let scrolledAt = 0
let glide: { to: number; until: number } | null = null
const drawn = new Map<number, Drawn>()
/** Páginas com imagem na tela, mesmo que esperando outra na escala nova. */
const shown = new Set<number>()
let queue: Promise<void> = Promise.resolve()
let firstShown: () => void = () => undefined
const firstPage = new Promise<void>((resolve) => { firstShown = resolve })

const rowElement = (row: number) => scroller.value?.children[row] as HTMLElement | undefined
function holder(index: number): HTMLElement | undefined {
  const row = rowOf(index, mode.value)
  return rowElement(row)?.children[index - (rows.value[row]?.[0] ?? 0)] as HTMLElement | undefined
}

/** Linha em que cai um ponto da rolagem, por busca binária. */
function rowAt(offset: number): number {
  let low = 0
  let high = rows.value.length - 1
  while (low < high) {
    const middle = Math.ceil((low + high) / 2)
    if ((rowElement(middle)?.offsetTop ?? 0) <= offset) low = middle
    else high = middle - 1
  }
  return low
}

function release(index: number) {
  const item = drawn.get(index)
  if (!item) return
  item.cancelled = true
  item.task?.cancel()
  item.text?.cancel()
  item.page?.cleanup()
  drawn.delete(index)
}

/** Mede a área ocupada numa miniatura do que já foi desenhado. */
function measure(canvas: HTMLCanvasElement): Measure {
  const small = document.createElement('canvas')
  small.width = Math.min(SAMPLE_WIDTH, canvas.width)
  small.height = Math.max(1, Math.round((canvas.height * small.width) / canvas.width))
  const context = small.getContext('2d', { willReadFrequently: true })
  if (!context) return null
  context.imageSmoothingQuality = 'high'
  context.drawImage(canvas, 0, 0, small.width, small.height)
  return contentBox(context.getImageData(0, 0, small.width, small.height).data, small.width, small.height)
}

async function draw(index: number) {
  const scale = layout.value[index]?.scale
  if (!doc || scale === undefined || drawn.get(index)?.scale === scale) return
  release(index)
  const item: Drawn = { scale, cancelled: false }
  drawn.set(index, item)
  try {
    const page = await doc.getPage(index + 1)
    if (item.cancelled) return
    item.page = page
    const natural = page.getViewport({ scale: 1 })
    const size = sizes.value[index]!
    if (Math.abs(size.width - natural.width) > 0.5 || Math.abs(size.height - natural.height) > 0.5) {
      await relayout(() => { sizes.value = sizes.value.map((s, i) => (i === index ? { width: natural.width, height: natural.height } : s)) })
      if (item.cancelled) return
      item.scale = layout.value[index]!.scale
    }
    const target = page.getViewport({ scale: item.scale })
    const ratio = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(MAX_CANVAS_PIXELS / (target.width * target.height)))
    const canvas = document.createElement('canvas')
    canvas.width = Math.floor(target.width * ratio)
    canvas.height = Math.floor(target.height * ratio)
    canvas.setAttribute('aria-hidden', 'true') // o texto da página fica na camada abaixo
    item.task = page.render({ canvas, viewport: target, transform: ratio === 1 ? undefined : [ratio, 0, 0, ratio, 0, 0] })
    await item.task.promise
    if (item.cancelled) return
    if (!measured.value.has(index)) {
      // Antes de mostrar: se algo ficaria de fora do corte, a página aparece inteira.
      const before = layout.value[index]!.box
      const next = measure(canvas)
      measured.value.set(index, next)
      if (visibleBox(index, view.value.crop ? book.value : null, measured.value) !== before) {
        await relayout(() => triggerRef(measured))
        if (item.cancelled || layout.value[index]?.scale !== item.scale) return
      }
    }
    const text = document.createElement('div')
    text.className = 'publib-text'
    const sheet = document.createElement('div')
    sheet.className = 'publib-sheet'
    sheet.append(canvas, text)
    holder(index)?.replaceChildren(sheet)
    shown.add(index)
    firstShown()
    item.text = new TextLayer({ textContentSource: page.streamTextContent(), container: text, viewport: target })
    await item.text.render()
  } catch (error) {
    if (item.cancelled || closed) return
    drawn.delete(index)
    if (isStatusError(error)) emit('failed', error.status)
    else holder(index)?.replaceChildren(Object.assign(document.createElement('p'), { className: 'publib-page-error', textContent: 'Não foi possível mostrar esta página.' }))
  }
}

const isStatusError = (error: unknown): error is { status: number } =>
  typeof error === 'object' && error !== null && typeof (error as { status?: unknown }).status === 'number'

function refresh() {
  const box = scroller.value
  if (!box || !sizes.value.length) return
  const lastRow = rows.value.length - 1
  const first = rows.value[rowAt(box.scrollTop)]![0]!
  const last = rows.value[rowAt(box.scrollTop + box.clientHeight - 1)]!.at(-1)!
  const atEnd = box.scrollTop > 0 && box.scrollTop + box.clientHeight >= box.scrollHeight - 2
  const page = (atEnd ? sizes.value.length - 1 : rows.value[Math.min(lastRow, rowAt(box.scrollTop + box.clientHeight / 3))]![0]!) + 1
  if (page !== current) emit('page', (current = page))
  for (const index of new Set([...drawn.keys(), ...shown])) {
    if (index >= first - KEEP && index <= last + KEEP) continue
    release(index)
    shown.delete(index)
    holder(index)?.replaceChildren()
  }
  for (let index = first; index <= last; index += 1) void draw(index)
  for (const index of rows.value[rowOf(last, mode.value) + 1] ?? []) void draw(index)
}

function onScroll() {
  scrolledAt = performance.now()
  timer ??= setTimeout(() => { timer = undefined; refresh() }, 80)
}

const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

function scrollTo(top: number, smooth = false) {
  const box = scroller.value
  if (!box) return
  const to = Math.min(Math.max(0, top), box.scrollHeight - box.clientHeight)
  const soft = smooth && !calm()
  glide = soft ? { to, until: performance.now() + 700 } : null
  box.scrollTo({ top: to, behavior: soft ? 'smooth' : 'instant' })
  if (!soft) refresh()
}

const rowTop = (row: number) => (rowElement(row)?.offsetTop ?? 0) - (paged.value ? 0 : GAP)

function goTo(page: number) {
  if (sizes.value.length) scrollTo(rowTop(rowOf(Math.min(Math.max(1, page), sizes.value.length) - 1, mode.value)))
}

/** De onde contar o próximo passo: o destino da animação em curso, se houver. */
const origin = () => (glide && performance.now() < glide.until ? glide.to : scroller.value?.scrollTop ?? 0)

/** Página anterior ou seguinte; em duas páginas, o par. */
function turnPage(step: -1 | 1) {
  const row = rowAt(origin() + GAP + 1) + step
  if (row >= 0 && row < rows.value.length) scrollTo(rowTop(row))
}

/** Avança ou volta uma tela, repetindo as últimas linhas. */
function turnScreen(step: -1 | 1) {
  const box = scroller.value
  if (!box) return
  if (paged.value) turnPage(step)
  else scrollTo(origin() + step * screenStep(box.clientHeight), true)
}

/** Muda medidas mantendo o mesmo ponto da página na tela. Uma mudança por vez: cada uma parte da tela já atualizada. */
function relayout(change: () => void): Promise<void> {
  queue = queue.then(() => (closed ? undefined : apply(change))).catch(() => undefined)
  return queue
}

async function apply(change: () => void) {
  const box = scroller.value
  if (!box || !sizes.value.length) return change()
  const old = { mode: mode.value, paged: paged.value, scale: base.value, height: viewport.value.height }
  const row = rowAt(box.scrollTop + GAP + 1)
  const index = rows.value[row]?.[0] ?? 0
  const before = layout.value[index]!
  const inside = box.scrollTop - (rowElement(row)?.offsetTop ?? 0)
  change()
  const after = layout.value[index]!
  if (Math.abs(base.value - old.scale) > 0.0005) emit('scale', base.value)
  await nextTick()
  if (closed) return
  if (mode.value !== old.mode) shown.clear() // as linhas foram refeitas, vazias
  for (const [known, item] of [...drawn]) {
    if (item.scale !== layout.value[known]!.scale || (item.text && !shown.has(known))) release(known)
  }
  const newRow = rowOf(index, mode.value)
  const top = rowElement(newRow)?.offsetTop ?? 0
  let target: number
  if (mode.value !== old.mode || paged.value !== old.paged) target = rowTop(newRow)
  else if (paged.value) target = top + (inside * viewport.value.height) / old.height
  else if (inside <= GAP) target = top + inside // começo da página continua no começo
  else {
    const height = sizes.value[index]!.height
    target = top + Math.max(0, (inside / before.scale + (before.box.y0 - after.box.y0) * height) * after.scale)
  }
  if (Math.abs(target - box.scrollTop) > 1) scrollTo(target)
  else refresh() // sem mexer na rolagem, para não parar o movimento de quem lê
}

/** Área do livro, por páginas espalhadas, depois que a primeira tela aparece. */
async function findMargins() {
  await firstPage
  const samples: { index: number; box: Measure }[] = []
  const found: Size[] = []
  for (const index of samplePages(sizes.value.length)) {
    if (closed || !doc) return
    const page = await doc.getPage(index + 1)
    const natural = page.getViewport({ scale: 1 })
    found.push({ width: natural.width, height: natural.height })
    if (!measured.value.has(index)) {
      const small = page.getViewport({ scale: (SAMPLE_WIDTH * 2) / natural.width })
      const canvas = document.createElement('canvas')
      canvas.width = Math.floor(small.width)
      canvas.height = Math.floor(small.height)
      // "print" não espera os quadros da tela: a medida sai logo, mesmo com a aba ocupada.
      await page.render({ canvas, viewport: small, intent: 'print' }).promise
      measured.value.set(index, measure(canvas))
      if (!drawn.has(index)) page.cleanup()
    }
    samples.push({ index, box: measured.value.get(index) })
  }
  const key = (s: Size) => `${Math.round(s.width)}x${Math.round(s.height)}`
  const votes = found.map((s) => found.filter((o) => key(o) === key(s)).length)
  const usual = found[votes.indexOf(Math.max(...votes))]
  if (closed) return
  await relayout(() => {
    if (usual && key(usual) !== key(common.value)) {
      const old = common.value
      common.value = usual
      sizes.value = sizes.value.map((s, i) => (i > 0 && !drawn.has(i) && s.width === old.width && s.height === old.height ? usual : s))
    }
    book.value = bookBoxes(samples)
    triggerRef(measured)
  })
}

async function openDest(dest: unknown) {
  if (!doc) return
  const target = typeof dest === 'string' ? await doc.getDestination(dest) : dest
  const place = Array.isArray(target) ? target[0] : null
  if (typeof place === 'number') goTo(place + 1)
  else if (place) goTo((await doc.getPageIndex(place)) + 1)
}

async function readOutline() {
  type Node = { title: string; dest: unknown; items: Node[] }
  const entries: OutlineEntry[] = []
  const walk = (nodes: Node[], depth: number) => {
    for (const node of nodes) {
      if (entries.length >= 1000) return
      if (node.dest) entries.push({ title: node.title, depth, dest: node.dest })
      if (depth < 3) walk(node.items, depth + 1)
    }
  }
  walk(((await doc?.getOutline()) ?? []) as Node[], 0)
  emit('outline', entries)
}

onMounted(async () => {
  try {
    task = getDocument({
      url: props.url,
      enableXfa: false, useWasm: false,
      wasmUrl: '/pdfjs/wasm/', cMapUrl: '/pdfjs/cmaps/', cMapPacked: true, standardFontDataUrl: '/pdfjs/standard_fonts/', iccUrl: '/pdfjs/iccs/',
      disableAutoFetch: true, disableStream: true, rangeChunkSize: 262_144,
    })
    doc = await task.promise
    const size = (await doc.getPage(1)).getViewport({ scale: 1 })
    if (closed) return
    const box = scroller.value!
    const space = () => ({ width: box.clientWidth, height: box.clientHeight })
    viewport.value = space()
    common.value = { width: size.width, height: size.height }
    sizes.value = Array.from({ length: doc.numPages }, () => common.value)
    emit('loaded', doc.numPages)
    emit('scale', base.value)
    await nextTick()
    goTo(props.startPage)
    observer = new ResizeObserver(() => {
      const next = space()
      if (next.width !== viewport.value.width || next.height !== viewport.value.height) void relayout(() => { viewport.value = next })
    })
    observer.observe(box)
    readOutline().catch(() => emit('outline', []))
    findMargins().catch(() => undefined) // sem a medida, o livro fica sem corte
  } catch (error) {
    if (!closed) emit('failed', isStatusError(error) ? error.status : 0)
  }
})

watch(() => [props.zoom, props.mode, props.crop] as const, ([zoom, wanted, crop]) => relayout(() => { view.value = { zoom, mode: wanted, crop } }))

// Toque para virar (FR-011, FR-012): só o curto e parado, sem texto selecionado, na faixa de cima ou de baixo.
const press = { x: 0, y: 0, at: 0, pointers: 0, selected: false, sinceScroll: 0 }
const hasSelection = () => Boolean(window.getSelection()?.toString())
const active = new Set<number>()

function onDown(event: PointerEvent) {
  active.add(event.pointerId)
  if (active.size > 1) press.pointers = active.size
  else Object.assign(press, { x: event.clientX, y: event.clientY, at: event.timeStamp, pointers: 1, selected: hasSelection(), sinceScroll: performance.now() - scrolledAt })
}

function onUp(event: PointerEvent) {
  active.delete(event.pointerId)
  const box = scroller.value
  if (!props.tap || !box || active.size || event.type !== 'pointerup' || event.button !== 0) return
  const area = box.getBoundingClientRect()
  if (event.clientX > area.left + box.clientWidth) return // barra de rolagem
  const step = tapStep({
    y: event.clientY - area.top, height: area.height, moved: Math.hypot(event.clientX - press.x, event.clientY - press.y),
    ms: event.timeStamp - press.at, pointers: press.pointers, selected: press.selected || hasSelection(), sinceScroll: press.sinceScroll,
  })
  if (step) turnScreen(step)
}

onBeforeUnmount(() => {
  closed = true
  clearTimeout(timer)
  observer?.disconnect()
  for (const index of [...drawn.keys()]) release(index)
  void task?.destroy()
})

defineExpose({ goTo, turnPage, turnScreen, openDest, focus: () => scroller.value?.focus({ preventScroll: true }) })
</script>

<template>
  <div
    ref="scroller" class="publib-pages-scroll" :class="{ 'is-paged': paged }" role="region" :aria-label="label" tabindex="0"
    @scroll.passive="onScroll" @pointerdown.passive="onDown" @pointerup.passive="onUp" @pointercancel.passive="onUp" @pointerleave.passive="onUp"
  >
    <div v-for="(pages, row) in rows" :key="`${mode}-${row}`" class="publib-row" :class="{ 'is-rtl': rtl }">
      <div
        v-for="index in pages"
        :key="index"
        class="publib-page"
        role="group"
        :aria-label="`Página ${index + 1}`"
        :style="{
          width: `${layout[index]!.width}px`, height: `${layout[index]!.height}px`, '--total-scale-factor': layout[index]!.scale,
          '--sheet-w': `${sizes[index]!.width * layout[index]!.scale}px`, '--sheet-h': `${sizes[index]!.height * layout[index]!.scale}px`,
          '--sheet-x': `${-sizes[index]!.width * layout[index]!.scale * layout[index]!.box.x0}px`,
          '--sheet-y': `${-sizes[index]!.height * layout[index]!.scale * layout[index]!.box.y0}px`,
        }"
      />
    </div>
  </div>
</template>

<style>
/* Sem `scoped`: o conteúdo das páginas é criado pelo pdf.js. Nomes com prefixo próprio. */
.publib-pages-scroll {
  position: relative;
  flex: 1;
  min-height: 0;
  overflow: auto;
  padding: 8px;
  background: var(--color-surface-soft);
  touch-action: pan-x pan-y pinch-zoom;
}

.publib-pages-scroll.is-paged {
  padding-block: 0;
  scroll-snap-type: y mandatory;
}

.publib-row {
  display: flex;
  justify-content: safe center;
  gap: 8px;
  padding-bottom: 8px;
}

.publib-row.is-rtl {
  flex-direction: row-reverse;
}

.is-paged .publib-row {
  box-sizing: border-box;
  height: 100%;
  align-items: center;
  padding-block: 8px;
  scroll-snap-align: start;
}

.publib-pages-scroll:focus-visible {
  outline-offset: -3px;
}

.publib-page {
  --scale-round-x: 1px;
  --scale-round-y: 1px;
  position: relative;
  flex: none;
  overflow: clip;
  background: #fff;
  color: #1a1a1a;
  box-shadow: 0 1px 4px rgb(0 0 0 / 0.25);
}

/* A folha inteira continua aqui; a página mostra só a área útil. */
.publib-sheet {
  position: absolute;
  left: var(--sheet-x);
  top: var(--sheet-y);
  width: var(--sheet-w);
  height: var(--sheet-h);
}

.publib-page canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.publib-page-error {
  margin: 0;
  padding: 2rem 1rem;
  text-align: center;
}

/* Camada de texto do pdf.js: transparente sobre a imagem, para selecionar, copiar e ouvir. */
.publib-text {
  --min-font-size: 1;
  --text-scale-factor: calc(var(--total-scale-factor) * var(--min-font-size));
  --min-font-size-inv: calc(1 / var(--min-font-size));
  position: absolute;
  inset: 0;
  overflow: clip;
  line-height: 1;
  text-align: initial;
  text-size-adjust: none;
  forced-color-adjust: none;
  transform-origin: 0 0;
}

.publib-text :is(span, br) {
  position: absolute;
  color: transparent;
  white-space: pre;
  cursor: text;
  transform-origin: 0% 0%;
}

.publib-text > :not(.markedContent),
.publib-text .markedContent span:not(.markedContent) {
  --font-height: 0;
  --scale-x: 1;
  --rotate: 0deg;
  z-index: 1;
  font-size: calc(var(--text-scale-factor) * var(--font-height));
  transform: rotate(var(--rotate)) scaleX(var(--scale-x)) scale(var(--min-font-size-inv));
}

.publib-text .markedContent {
  display: contents;
}

.publib-text ::selection {
  background: rgb(0 90 220 / 0.3);
  color: transparent;
}
</style>
