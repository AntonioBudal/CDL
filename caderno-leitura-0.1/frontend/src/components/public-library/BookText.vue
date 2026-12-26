<script setup lang="ts">
/**
 * Modo Texto (spec 136): o livro em partes, com rolagem contínua. Só as partes perto da tela ficam na página. O HTML já vem limpo do
 * servidor (`backend/app/library/reading.py`), sem estilo, script nem endereço externo.
 */
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { ReaderSettings } from '../../composables/useReaderSettings'
import type { BookFinder } from '../../utils/bookFinder'
import { screenStep, tapStep } from '../../utils/readerLayout'
import { partOfUnit, type Place } from '../../utils/readingPosition'

const props = defineProps<{ finder: BookFinder; start: Place; settings: ReaderSettings; label: string; language: string; rtl: boolean }>()
const emit = defineEmits<{
  ready: []
  /** Trecho no alto da tela, o último visível e se a pessoa chegou ali por um salto. */
  place: [place: Place, last: number, jump: boolean]
  failed: [error: unknown]
  /** Uma ligação não abriu; o livro continua na tela. */
  missed: [error: unknown]
}>()

const MAX_LOADED = 7
const TOP = 12

const scroller = ref<HTMLElement | null>(null)
const loaded = ref<{ part: number; html: string }[]>([])
const trail = ref<Place[]>([])
const total = props.finder.index.parts.length
let units: HTMLElement[] = []
let here: Place = props.start
let width = 0
let closed = false
let timer: ReturnType<typeof setTimeout> | undefined
let observer: ResizeObserver | null = null
let scrolledAt = 0
let glide: { to: number; until: number } | null = null
let filling = false
/** Muda a cada salto: uma parte que chega depois dele não vale mais. */
let journey = 0

const top = () => (scroller.value?.getBoundingClientRect().top ?? 0) + TOP
const collect = () => { units = [...(scroller.value?.querySelectorAll<HTMLElement>('[data-n]') ?? [])] }
const numberOf = (element: HTMLElement | undefined) => Number(element?.dataset.n ?? 0)

/** Primeiro trecho que ainda não terminou naquela altura da tela, por busca binária. */
function unitBelow(y: number): number {
  let low = 0
  let high = units.length - 1
  while (low < high) {
    const middle = (low + high) >> 1
    if (units[middle]!.getBoundingClientRect().bottom > y) high = middle
    else low = middle + 1
  }
  return low
}

function readPlace(): Place {
  const unit = units[unitBelow(top() + 1)] // a rolagem arredonda frações de pixel
  if (!unit) return here
  const box = unit.getBoundingClientRect()
  return { unit: numberOf(unit), offset: box.height ? Math.min(0.999, Math.max(0, (top() - box.top) / box.height)) : 0 }
}

function settle(place: Place) {
  const box = scroller.value
  const unit = units.find((u) => numberOf(u) >= place.unit) ?? units.at(-1)
  if (!box || !unit) return
  const area = unit.getBoundingClientRect()
  const inside = numberOf(unit) === place.unit ? place.offset * area.height : 0
  box.scrollTo({ top: box.scrollTop + area.top - top() + inside, behavior: 'instant' })
}

function report(jump = false) {
  const box = scroller.value
  if (!box || !units.length) return
  here = readPlace()
  emit('place', here, numberOf(units[unitBelow(box.getBoundingClientRect().bottom - 24)]), jump)
}

/** Troca o conteúdo sem mexer no que está na tela. */
async function change(action: () => void) {
  const box = scroller.value
  const mark = units[unitBelow(top())]
  const before = mark?.getBoundingClientRect().top ?? 0
  action()
  await nextTick()
  if (closed || !box) return
  if (mark?.isConnected) {
    const moved = mark.getBoundingClientRect().top - before
    if (Math.abs(moved) > 0.5) {
      box.scrollTo({ top: box.scrollTop + moved, behavior: 'instant' })
      // O acerto interrompe a rolagem suave em curso: ela recomeça até o mesmo ponto.
      if (glide && performance.now() < glide.until) {
        glide.to += moved
        box.scrollTo({ top: glide.to, behavior: 'smooth' })
      }
    }
  }
  collect()
}

/** Mantém carregado um pouco antes e depois da tela. */
async function fill() {
  const box = scroller.value
  if (filling || closed || !box || !loaded.value.length) return
  filling = true
  const trip = journey
  try {
    for (let turn = 0; turn < MAX_LOADED && !closed && trip === journey; turn += 1) {
      const first = loaded.value[0]!.part
      const last = loaded.value.at(-1)!.part
      const after = box.scrollHeight - box.scrollTop - box.clientHeight
      const wantsNext = last + 1 < total && after < box.clientHeight * 2
      const wantsPrevious = !wantsNext && first > 0 && box.scrollTop < box.clientHeight
      if (!wantsNext && !wantsPrevious) break
      const part = wantsNext ? last + 1 : first - 1
      const html = await props.finder.part(part)
      if (closed || trip !== journey) break
      await change(() => {
        const next = wantsNext ? [...loaded.value, { part, html }] : [{ part, html }, ...loaded.value]
        loaded.value = next.length <= MAX_LOADED ? next : wantsNext ? next.slice(1) : next.slice(0, -1)
      })
    }
  } catch {
    // sem conexão: a próxima rolagem tenta de novo
  } finally {
    filling = false
  }
}

async function goTo(place: Place, anchor = '') {
  const trip = (journey += 1)
  const part = partOfUnit(props.finder.index, place.unit)
  glide = null
  if (!loaded.value.some((p) => p.part === part)) {
    const html = await props.finder.part(part)
    if (closed || trip !== journey) return
    loaded.value = [{ part, html }]
    await nextTick()
    collect()
  }
  const target = anchor ? scroller.value?.querySelector<HTMLElement>(`#${CSS.escape(anchor)}`) : null
  if (target) scroller.value!.scrollTop += target.getBoundingClientRect().top - top()
  else settle(place)
  await fill()
  if (!closed && trip === journey) report(true)
}

function turnScreen(step: -1 | 1) {
  const box = scroller.value
  if (!box) return
  const from = glide && performance.now() < glide.until ? glide.to : box.scrollTop
  const to = Math.min(Math.max(0, from + step * screenStep(box.clientHeight)), box.scrollHeight - box.clientHeight)
  const soft = !window.matchMedia('(prefers-reduced-motion: reduce)').matches
  glide = soft ? { to, until: performance.now() + 700 } : null
  box.scrollTo({ top: to, behavior: soft ? 'smooth' : 'instant' })
}

function onScroll() {
  scrolledAt = performance.now()
  timer ??= setTimeout(() => { timer = undefined; report(); void fill() }, 120)
}

/** Ligações do livro: notas, remissões e sumário interno. A volta fica guardada. */
function onClick(event: MouseEvent) {
  const link = event.target instanceof Element ? event.target.closest('a') : null
  if (!link) return
  event.preventDefault()
  const anchor = link.getAttribute('href')?.slice(1)
  if (!anchor) return
  trail.value = [...trail.value.slice(-19), readPlace()]
  const other = link.dataset.parte
  const part = other === undefined ? partOfUnit(props.finder.index, numberOf(link.closest<HTMLElement>('[data-n]') ?? undefined)) : Number(other)
  goTo({ unit: props.finder.index.parts[part]!.unit, offset: 0 }, anchor).catch((error: unknown) => emit('missed', error))
}

function goBack() {
  const place = trail.value.at(-1)
  trail.value = trail.value.slice(0, -1)
  if (place) goTo(place).catch((error: unknown) => emit('missed', error))
  focus()
}

const focus = () => scroller.value?.focus({ preventScroll: true })

// Toque para avançar, com as mesmas regras do PDF (spec 135, FR-011 e FR-012).
const press = { x: 0, y: 0, at: 0, pointers: 0, selected: false, sinceScroll: 0 }
const active = new Set<number>()
const hasSelection = () => Boolean(window.getSelection()?.toString())

function onDown(event: PointerEvent) {
  active.add(event.pointerId)
  if (active.size > 1) press.pointers = active.size
  else Object.assign(press, { x: event.clientX, y: event.clientY, at: event.timeStamp, pointers: 1, selected: hasSelection(), sinceScroll: performance.now() - scrolledAt })
}

function onUp(event: PointerEvent) {
  active.delete(event.pointerId)
  const box = scroller.value
  if (!props.settings.tap || !box || active.size || event.type !== 'pointerup' || event.button !== 0) return
  if (event.target instanceof Element && event.target.closest('a, button')) return
  const area = box.getBoundingClientRect()
  if (event.clientX > area.left + box.clientWidth) return // barra de rolagem
  const step = tapStep({
    y: event.clientY - area.top, height: area.height, moved: Math.hypot(event.clientX - press.x, event.clientY - press.y),
    ms: event.timeStamp - press.at, pointers: press.pointers, selected: press.selected || hasSelection(), sinceScroll: press.sinceScroll,
  })
  if (step) turnScreen(step)
}

// Letra, coluna ou aparelho girado: o mesmo trecho continua no alto da tela (FR-006).
watch(() => [props.settings.letter, props.settings.font, props.settings.spacing, props.settings.column], async () => {
  const place = here
  await nextTick()
  settle(place)
  void fill()
})

onMounted(async () => {
  try {
    await goTo(props.start)
    if (closed) return
    emit('ready')
    width = scroller.value!.clientWidth
    observer = new ResizeObserver(() => {
      const next = scroller.value?.clientWidth ?? 0
      if (next === width) return
      width = next
      settle(here)
      void fill()
    })
    observer.observe(scroller.value!)
  } catch (error) {
    if (!closed) emit('failed', error)
  }
})

onBeforeUnmount(() => {
  closed = true
  clearTimeout(timer)
  observer?.disconnect()
})

defineExpose({ goTo, turnScreen, focus, place: () => here })
</script>

<template>
  <div class="publib-text-view" :class="`is-${settings.paper}`">
    <div
      ref="scroller" class="publib-book-scroll" role="region" :aria-label="label" tabindex="0"
      @scroll.passive="onScroll" @click="onClick" @pointerdown.passive="onDown" @pointerup.passive="onUp" @pointercancel.passive="onUp"
      @pointerleave.passive="onUp"
    >
      <article
        class="publib-book" :class="[`font-${settings.font}`, `lines-${settings.spacing}`, `column-${settings.column}`]"
        :style="{ '--letter': `${settings.letter}px` }" :lang="language" :dir="rtl ? 'rtl' : undefined"
      >
        <!-- eslint-disable-next-line vue/no-v-html -->
        <section v-for="item in loaded" :key="item.part" class="publib-book-part" v-html="item.html" />
      </article>
      <footer v-if="loaded.at(-1)?.part === total - 1" class="publib-book-end"><slot name="end" /></footer>
    </div>
    <button v-if="trail.length" type="button" class="publib-trail" @click="goBack">Voltar ao ponto de leitura</button>
  </div>
</template>

<style>
/* Sem `scoped`: o texto do livro vem pronto do servidor. Nomes com prefixo próprio; as classes `lt-*` são de `book_style.py`. */
.publib-text-view {
  --paper: #fdfcf9;
  --ink: #1f1d1a;
  --ink-soft: #625d55;
  --ink-line: #d8d3c8;
  --ink-link: #1f4e79;
  position: relative;
  flex: 1;
  min-height: 0;
  display: flex;
  background: var(--paper);
  color: var(--ink);
}

.publib-text-view.is-sepia {
  --paper: #f3e7d0;
  --ink: #3a2c1b;
  --ink-soft: #6d5a41;
  --ink-line: #d9c6a3;
  --ink-link: #7a3e12;
}

.publib-text-view.is-escuro {
  --paper: #16171a;
  --ink: #d9d6cf;
  --ink-soft: #a19d94;
  --ink-line: #3a3b40;
  --ink-link: #9cc4ec;
}

.publib-book-scroll {
  position: relative;
  flex: 1;
  min-width: 0;
  overflow: hidden auto;
  overflow-anchor: none; /* a posição é acertada no código */
  padding: 1.25rem 1.15rem 3rem;
  touch-action: pan-y pinch-zoom;
}

.publib-book-scroll:focus-visible {
  outline-offset: -3px;
}

/* O estilo do site não entra no livro; as imagens ficam de fora para manter largura e altura. */
.publib-book :not(img, math, math *) {
  all: revert;
}

.publib-book {
  max-width: 36em;
  margin-inline: auto;
  font-size: var(--letter);
  font-family: Georgia, "Times New Roman", serif;
  line-height: 1.6;
  letter-spacing: normal;
  overflow-wrap: break-word;
  hyphens: auto;
}

.publib-book.font-sem-serifa { font-family: "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
.publib-book.lines-justo { line-height: 1.4; }
.publib-book.lines-amplo { line-height: 1.9; }
.publib-book.column-estreita { max-width: 28em; }
.publib-book.column-larga { max-width: 48em; }

.publib-book p,
.publib-book ul,
.publib-book ol,
.publib-book dl { margin: 0 0 0.85em; }
.publib-book p.lt-j { margin-bottom: 0; }
.publib-book p.lt-j:not(.lt-ri, .lt-c, .lt-d) { margin-bottom: 0.15em; }
.publib-book p.lt-ri { text-indent: 1.4em; }
.publib-book p.lt-ri:is(.lt-c, .lt-d) { text-indent: 0; }

.publib-book h1,
.publib-book h2,
.publib-book h3,
.publib-book h4,
.publib-book h5,
.publib-book h6 {
  margin: 2em 0 0.8em;
  font-size: 1.1em;
  font-weight: 700;
  line-height: 1.25;
  text-align: center;
  hyphens: manual;
}
.publib-book h1 { font-size: 1.6em; }
.publib-book h2 { font-size: 1.35em; }
.publib-book h3 { font-size: 1.2em; }
.publib-book-part:first-child > :first-child { margin-top: 0; }

.publib-book blockquote { margin: 1em 0 1em 1.4em; }
.publib-book hr { width: 40%; margin: 1.6em auto; border: 0; border-top: 1px solid var(--ink-line); }
.publib-book pre { white-space: pre-wrap; font-size: 0.9em; }
.publib-book a { color: inherit; text-decoration: none; }
.publib-book a[href] { color: var(--ink-link); cursor: pointer; }
.publib-book a[href]:hover { text-decoration: underline; }
.publib-book a:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }
.publib-book sup,
.publib-book sub { line-height: 0; }
.publib-book img { max-width: 100%; height: auto; }
.publib-book figure { margin: 1em 0; text-align: center; }
.publib-book li { margin-bottom: 0.25em; }
.publib-book math { max-width: 100%; overflow-x: auto; }

.publib-book .lt-tab { max-width: 100%; margin: 1em 0; overflow-x: auto; }
.publib-book .lt-tab table { margin-inline: auto; border-collapse: collapse; font-size: 0.92em; }
.publib-book .lt-tab :is(td, th) { padding: 0.2em 0.5em; vertical-align: top; }

.publib-book .lt-c { text-align: center; }
.publib-book .lt-d { text-align: end; }
.publib-book .lt-e { text-align: start; }
.publib-book .lt-i { font-style: italic; }
.publib-book .lt-n { font-style: normal; }
.publib-book .lt-b { font-weight: 700; }
.publib-book .lt-sc { font-variant: small-caps; }
.publib-book .lt-u { text-decoration: underline; }
.publib-book .lt-g { letter-spacing: 0.12em; }
.publib-book .lt-gr { font-size: 1.2em; }
.publib-book .lt-pq { font-size: 0.88em; }
.publib-book .lt-bl { display: block; }
.publib-book .lt-es { margin-top: 1.1em; }
.publib-book .lt-pd { padding-inline-start: 1.4em; text-indent: -1.4em; }
/* Recuo pela metade em tela estreita, para o verso não virar uma coluna de uma palavra. */
.publib-book { --step: min(1em, 2.4vw); }
.publib-book .lt-m1 { margin-inline-start: var(--step); }
.publib-book .lt-m2 { margin-inline-start: calc(2 * var(--step)); }
.publib-book .lt-m3 { margin-inline-start: calc(3 * var(--step)); }
.publib-book .lt-m4 { margin-inline-start: calc(4 * var(--step)); }
.publib-book .lt-m5 { margin-inline-start: calc(5 * var(--step)); }
.publib-book .lt-m6 { margin-inline-start: calc(6 * var(--step)); }
.publib-book .lt-m7 { margin-inline-start: calc(7 * var(--step)); }
.publib-book .lt-m8 { margin-inline-start: calc(8 * var(--step)); }
.publib-book .lt-oculto { display: none; }
/* Número de página da edição de origem: escondido, mas ainda é destino do índice. */
.publib-book .lt-pg { position: absolute; visibility: hidden; font-size: 0; }

.publib-book-end {
  max-width: 36rem;
  margin: 3rem auto 0;
  padding-top: 1.25rem;
  border-top: 1px solid var(--ink-line);
  color: var(--ink-soft);
  font-size: 0.95rem;
}
.publib-book-end p { margin: 0 0 0.6rem; }
.publib-book-end a { color: var(--ink-link); }

.publib-trail {
  position: absolute;
  inset-inline: 0;
  bottom: 0.9rem;
  width: max-content;
  min-height: 44px;
  margin-inline: auto;
}
</style>
