/**
 * Contas do leitor (spec 135): área ocupada da página, escala de cada modo, linhas de uma ou duas páginas e avanço por tela.
 * Funções puras. Caixas em frações da página, de 0 a 1.
 */
export type FitMode = 'largura' | 'pagina' | 'duas'
export interface Size { width: number; height: number }
export interface Box { x0: number; y0: number; x1: number; y1: number }
/** `null`: não dá para confiar (fundo irregular, figura até a borda). `undefined`: página vazia. */
export type Measure = Box | null | undefined
export interface PageLayout { scale: number; box: Box; width: number; height: number }
/** Áreas das páginas de índice par (1ª, 3ª…) e ímpar (2ª, 4ª…). */
export type BookBoxes = readonly [Box, Box]

export const FULL: Box = { x0: 0, y0: 0, x1: 1, y1: 1 }
export const AUTO_MAX = 1.6
export const SPREAD_MIN_WIDTH = 900
export const GAP = 8
const MAX_SCALE = 5
const SLACK = 0.02
const TOLERANCE = 20
const RTL = new Set(['ar', 'he', 'iw', 'fa', 'ur', 'yi', 'syr'])

const clamp = (value: number, low: number, high: number) => Math.min(high, Math.max(low, value))
export const isRtl = (language: string | undefined) => RTL.has((language ?? '').toLowerCase().split('-')[0]!)

/** Caixa dos pixels diferentes do fundo, que é a cor dos quatro cantos. */
export function contentBox(rgba: ArrayLike<number>, width: number, height: number): Measure {
  if (width < 8 || height < 8) return null
  const at = (x: number, y: number) => (y * width + x) * 4
  const corners = [at(1, 1), at(width - 2, 1), at(1, height - 2), at(width - 2, height - 2)]
  const back = [0, 1, 2].map((c) => rgba[corners[0]! + c]!)
  const differs = (i: number) => back.some((value, c) => Math.abs(rgba[i + c]! - value) > TOLERANCE)
  if (corners.some(differs)) return null
  let left = width
  let right = -1
  let top = height
  let bottom = -1
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      if (!differs(at(x, y))) continue
      if (x < left) left = x
      if (x > right) right = x
      if (y < top) top = y
      bottom = y
    }
  }
  if (right < 0) return undefined
  // Um ponto de sobra em cada lado: a miniatura arredonda.
  return {
    x0: Math.max(0, left - 1) / width, y0: Math.max(0, top - 1) / height,
    x1: Math.min(width, right + 2) / width, y1: Math.min(height, bottom + 2) / height,
  }
}

const union = (boxes: Box[]): Box => ({
  x0: Math.min(...boxes.map((b) => b.x0)), y0: Math.min(...boxes.map((b) => b.y0)),
  x1: Math.max(...boxes.map((b) => b.x1)), y1: Math.max(...boxes.map((b) => b.y1)),
})

/** Até 5 páginas espalhadas, sem a capa nem a última, alternando pares e ímpares. */
export function samplePages(count: number): number[] {
  if (count <= 7) return Array.from({ length: Math.max(0, count - 2) }, (_, i) => i + 1)
  const picks = [0.15, 0.35, 0.5, 0.65, 0.85].map((part, i) => {
    const index = Math.round(part * (count - 1))
    return index % 2 === i % 2 ? index : index + 1
  })
  return [...new Set(picks.map((index) => clamp(index, 1, count - 2)))]
}

/**
 * Área do livro a partir da amostra. As duas paridades ficam com a mesma largura e altura, para o texto não mudar de tamanho
 * a cada página. Linhas curtas (versos) não encolhem a área: um lado nunca perde mais do que o maior corte do lado oposto.
 */
export function bookBoxes(samples: readonly { index: number; box: Measure }[]): BookBoxes | null {
  const known = samples.filter((s): s is { index: number; box: Box } => Boolean(s.box))
  if (known.length < 2 || known.length * 2 < samples.filter((s) => s.box !== undefined).length) return null
  const all = union(known.map((s) => s.box))
  const pair = [0, 1].map((parity) => {
    const own = known.filter((s) => s.index % 2 === parity)
    return own.length ? union(own.map((s) => s.box)) : all
  })
  const leftCut = Math.max(...pair.map((b) => b.x0))
  const rightCut = Math.max(...pair.map((b) => 1 - b.x1))
  const topCut = Math.max(...pair.map((b) => b.y0))
  const capped = pair.map((b) => ({
    x0: Math.min(b.x0, rightCut), x1: Math.max(b.x1, 1 - leftCut), y0: b.y0, y1: Math.max(b.y1, 1 - topCut * 1.5),
  }))
  const top = Math.max(0, Math.min(...capped.map((b) => b.y0)) - SLACK)
  const bottom = Math.min(1, Math.max(...capped.map((b) => b.y1)) + SLACK)
  const width = Math.min(1, Math.max(...capped.map((b) => b.x1 - b.x0)) + 2 * SLACK)
  if (width > 0.96 && bottom - top > 0.96) return null
  const boxes = capped.map((b) => {
    const x0 = clamp((b.x0 + b.x1 - width) / 2, 0, 1 - width)
    return { x0, x1: x0 + width, y0: top, y1: bottom }
  })
  return [boxes[0]!, boxes[1]!]
}

/** Parte visível de uma página. Capa, página sem medida confiável e conteúdo fora da área: página inteira. */
export function visibleBox(index: number, book: BookBoxes | null, measured: ReadonlyMap<number, Measure>): Box {
  if (!book || index === 0) return FULL
  const area = book[index % 2 as 0 | 1]
  if (!measured.has(index)) return area
  const own = measured.get(index)
  if (own === undefined) return area
  if (own === null) return FULL
  return own.x0 >= area.x0 && own.y0 >= area.y0 && own.x1 <= area.x1 && own.y1 <= area.y1 ? area : FULL
}

export function effectiveMode(mode: FitMode, viewportWidth: number): FitMode {
  return mode === 'duas' && viewportWidth < SPREAD_MIN_WIDTH ? 'pagina' : mode
}

/** Linha de uma página: em duas páginas, a capa fica sozinha e as outras formam pares. */
export const rowOf = (index: number, mode: FitMode) => (mode === 'duas' ? Math.ceil(index / 2) : index)
export const rowCount = (pages: number, mode: FitMode) => (pages ? rowOf(pages - 1, mode) + 1 : 0)
export function rowPages(row: number, pages: number, mode: FitMode): number[] {
  if (mode !== 'duas' || row === 0) return row < pages ? [row] : []
  return [row * 2 - 1, row * 2].filter((index) => index < pages)
}

export interface LayoutInput {
  sizes: readonly Size[]
  boxes: readonly Box[]
  /** Página de tamanho comum no livro, já com o corte. */
  reference: Size
  /** Área livre da tela. */
  viewport: Size
  mode: FitMode
  /** 0 = automático. */
  zoom: number
}

/** Escala de referência, a que aparece na porcentagem. */
export function baseScale({ reference, viewport, mode, zoom }: Omit<LayoutInput, 'sizes' | 'boxes'>): number {
  if (zoom > 0) return zoom
  const width = Math.max(40, viewport.width - 2 * GAP)
  const height = Math.max(40, viewport.height - 2 * GAP)
  if (mode === 'largura') return clamp(Math.min(width / reference.width, AUTO_MAX), 0.1, MAX_SCALE)
  const across = mode === 'duas' ? (width - GAP) / 2 : width
  return clamp(Math.min(across / reference.width, height / reference.height), 0.1, MAX_SCALE)
}

export function layoutPages(input: LayoutInput): PageLayout[] {
  const { sizes, boxes, reference, viewport, mode, zoom } = input
  const base = baseScale(input)
  const height = Math.max(40, viewport.height - 2 * GAP)
  const target = base * reference.width
  return sizes.map((size, index) => {
    const box = boxes[index]!
    const visible = { width: size.width * (box.x1 - box.x0), height: size.height * (box.y1 - box.y0) }
    // Página mais larga que a comum (inteira, paisagem) encolhe para a mesma largura na tela.
    let scale = Math.min(base, target / visible.width)
    if (zoom === 0 && mode !== 'largura') scale = Math.min(scale, height / visible.height)
    return { scale, box, width: visible.width * scale, height: visible.height * scale }
  })
}

/** Avanço de uma tela, repetindo as últimas linhas. */
export const screenStep = (height: number) => Math.max(40, Math.round(height * 0.9))

export interface Tap { y: number; height: number; moved: number; ms: number; pointers: number; selected: boolean; sinceScroll: number }

/** 1 avança, -1 volta, 0 não é toque de virar: seleção, rolagem, pinça, toque longo ou o meio da tela. */
export function tapStep(tap: Tap): -1 | 0 | 1 {
  if (tap.pointers !== 1 || tap.selected || tap.moved > 10 || tap.ms > 350 || tap.sinceScroll < 250) return 0
  const place = tap.y / Math.max(1, tap.height)
  return place >= 0.7 ? 1 : place <= 0.2 ? -1 : 0
}
