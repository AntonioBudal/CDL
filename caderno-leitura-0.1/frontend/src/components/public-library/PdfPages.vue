<script setup lang="ts">
/**
 * Páginas do PDF em rolagem contínua (spec 130, FR-014). Só as páginas próximas da tela são desenhadas e só as partes
 * usadas do arquivo são baixadas. O pdf.js 6 não usa `eval`; aqui também fica sem WebAssembly, sem formulários e sem scripts do PDF.
 */
import { nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue'
import { getDocument, GlobalWorkerOptions, TextLayer } from 'pdfjs-dist/legacy/build/pdf.min.mjs'
import type { PDFDocumentProxy, PDFPageProxy, RenderTask } from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url'

export interface OutlineEntry { title: string; depth: number; dest: unknown }

const props = defineProps<{ url: string; startPage: number; zoom: number; label: string }>()
const emit = defineEmits<{
  loaded: [pages: number]
  page: [page: number]
  scale: [scale: number]
  outline: [entries: OutlineEntry[]]
  failed: [status: number]
}>()

const FIT_MAX = 960
const MAX_CANVAS_PIXELS = 12_000_000
const KEEP = 3

const scroller = ref<HTMLElement | null>(null)
const sizes = shallowRef<{ width: number; height: number }[]>([])
const scale = ref(1)

interface Drawn { scale: number; task?: RenderTask; text?: InstanceType<typeof TextLayer>; page?: PDFPageProxy; cancelled: boolean }

GlobalWorkerOptions.workerSrc = workerUrl
let task: ReturnType<typeof getDocument> | null = null
let doc: PDFDocumentProxy | null = null
let observer: ResizeObserver | null = null
let timer: ReturnType<typeof setTimeout> | undefined
let current = 0
let closed = false
const drawn = new Map<number, Drawn>()

const holder = (index: number) => scroller.value?.children[index] as HTMLElement | undefined

function wantedScale(): number {
  if (props.zoom > 0) return props.zoom
  const width = sizes.value[0]?.width ?? 600
  return Math.max(0.1, Math.min((scroller.value?.clientWidth ?? 600) - 16, FIT_MAX) / width)
}

/** Página no terço de cima da área visível, por busca binária. */
function pageAt(offset: number): number {
  let low = 0
  let high = sizes.value.length - 1
  while (low < high) {
    const middle = Math.ceil((low + high) / 2)
    if ((holder(middle)?.offsetTop ?? 0) <= offset) low = middle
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
  holder(index)?.replaceChildren()
}

async function draw(index: number) {
  const known = drawn.get(index)
  if (known?.scale === scale.value || !doc) return
  release(index)
  const item: Drawn = { scale: scale.value, cancelled: false }
  drawn.set(index, item)
  try {
    const page = await doc.getPage(index + 1)
    if (item.cancelled) return
    item.page = page
    const base = page.getViewport({ scale: 1 })
    const size = sizes.value[index]!
    if (Math.abs(size.width - base.width) > 0.5 || Math.abs(size.height - base.height) > 0.5) {
      sizes.value = sizes.value.map((s, i) => (i === index ? { width: base.width, height: base.height } : s))
      await nextTick()
    }
    const viewport = page.getViewport({ scale: item.scale })
    const ratio = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(MAX_CANVAS_PIXELS / (viewport.width * viewport.height)))
    const canvas = document.createElement('canvas')
    canvas.width = Math.floor(viewport.width * ratio)
    canvas.height = Math.floor(viewport.height * ratio)
    canvas.setAttribute('aria-hidden', 'true') // o texto da página fica na camada abaixo
    const text = document.createElement('div')
    text.className = 'publib-text'
    const target = holder(index)
    if (!target || item.cancelled) return
    target.replaceChildren(canvas, text)
    item.task = page.render({ canvas, viewport, transform: ratio === 1 ? undefined : [ratio, 0, 0, ratio, 0, 0] })
    await item.task.promise
    if (item.cancelled) return
    item.text = new TextLayer({ textContentSource: page.streamTextContent(), container: text, viewport })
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
  const first = pageAt(box.scrollTop)
  const last = pageAt(box.scrollTop + box.clientHeight)
  const atEnd = box.scrollTop > 0 && box.scrollTop + box.clientHeight >= box.scrollHeight - 2
  const page = (atEnd ? sizes.value.length - 1 : pageAt(box.scrollTop + box.clientHeight / 3)) + 1
  if (page !== current) emit('page', (current = page))
  for (const index of [...drawn.keys()]) if (index < first - KEEP || index > last + KEEP) release(index)
  for (let index = first; index <= last; index += 1) void draw(index)
  if (last + 1 < sizes.value.length) void draw(last + 1)
}

function onScroll() {
  timer ??= setTimeout(() => { timer = undefined; refresh() }, 80)
}

function goTo(page: number) {
  const target = holder(Math.min(Math.max(1, page), sizes.value.length) - 1)
  if (!target || !scroller.value) return
  scroller.value.scrollTop = target.offsetTop - 8
  refresh()
}

/** Muda a escala mantendo o mesmo ponto da página na tela. */
async function rescale() {
  const box = scroller.value
  const next = wantedScale()
  if (!box || !sizes.value.length || Math.abs(next - scale.value) < 0.001) return
  const index = pageAt(box.scrollTop + 8)
  const before = holder(index)
  const share = before ? (box.scrollTop - before.offsetTop) / Math.max(1, before.offsetHeight) : 0
  scale.value = next
  emit('scale', next)
  await nextTick()
  const after = holder(index)
  if (after) box.scrollTop = after.offsetTop + share * after.offsetHeight
  refresh()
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
    sizes.value = Array.from({ length: doc.numPages }, () => ({ width: size.width, height: size.height }))
    scale.value = wantedScale()
    emit('loaded', doc.numPages)
    emit('scale', scale.value)
    await nextTick()
    goTo(props.startPage)
    observer = new ResizeObserver(() => { if (props.zoom === 0) void rescale() })
    observer.observe(scroller.value!)
    readOutline().catch(() => emit('outline', []))
  } catch (error) {
    if (!closed) emit('failed', isStatusError(error) ? error.status : 0)
  }
})

watch(() => props.zoom, rescale)

onBeforeUnmount(() => {
  closed = true
  clearTimeout(timer)
  observer?.disconnect()
  for (const index of [...drawn.keys()]) release(index)
  void task?.destroy()
})

defineExpose({ goTo, openDest, focus: () => scroller.value?.focus({ preventScroll: true }) })
</script>

<template>
  <div ref="scroller" class="publib-pages-scroll" role="region" :aria-label="label" tabindex="0" @scroll.passive="onScroll">
    <div
      v-for="(size, index) in sizes"
      :key="index"
      class="publib-page"
      role="group"
      :aria-label="`Página ${index + 1}`"
      :style="{ width: `${size.width * scale}px`, height: `${size.height * scale}px`, '--total-scale-factor': scale }"
    />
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
}

.publib-pages-scroll:focus-visible {
  outline-offset: -3px;
}

.publib-page {
  --scale-round-x: 1px;
  --scale-round-y: 1px;
  position: relative;
  margin: 0 auto 8px;
  background: #fff;
  color: #1a1a1a;
  box-shadow: 0 1px 4px rgb(0 0 0 / 0.25);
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
