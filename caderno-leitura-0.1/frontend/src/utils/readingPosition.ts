/**
 * Ponto de leitura do modo Texto e a passagem entre texto e PDF (spec 136, FR-006 e FR-007). Funções puras.
 *
 * O PDF e o texto saem do mesmo HTML, então têm as mesmas letras na mesma ordem. Só as letras e os números são comparados: hífen de
 * fim de linha, espaços, ligaduras e pontuação variam entre os dois.
 */
export interface Place {
  /** Número do trecho (parágrafo, verso, linha de tabela) no livro inteiro. */
  unit: number
  /** Quanto do trecho já passou, de 0 a 1. */
  offset: number
}
export interface ReadingPartStart { unit: number; letters: number }
export interface ReadingTitle { title: string; depth: number; anchor: string; part: number; unit: number }
/** Começo de capítulo (spec 138): menos do que o sumário, que traz todos os títulos. */
export type ReadingChapter = Omit<ReadingTitle, 'depth'>
export interface ReadingIndex { parts: ReadingPartStart[]; units: number; letters: number; toc: ReadingTitle[]; chapters: ReadingChapter[] }
/** Letras de uma parte e onde cada trecho começa nelas. */
export interface PartStream { first: number; text: string; starts: number[] }
export interface Probe { text: string; at: number }

const PROBE = 28
const SHORTEST = 12
const PROBE_STARTS = [0, 24, 48, 90, 140, 200]

export const lettersOf = (text: string) => text.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '')

/** Letras de uma página do PDF, sem o número dela, que o Leitorum imprime no rodapé. */
export function pageLetters(text: string, page: number): string {
  const all = lettersOf(text)
  const number = String(page)
  // O PDF do Edge traz o rodapé antes do texto; outros trazem depois.
  if (all.startsWith(number)) return all.slice(number.length)
  return all.endsWith(number) ? all.slice(0, -number.length) : all
}

export function buildStream(first: number, units: readonly string[]): PartStream {
  const starts: number[] = []
  let text = ''
  for (const unit of units) {
    starts.push(text.length)
    text += lettersOf(unit)
  }
  return { first, text, starts }
}

/** Amostras curtas do começo de um trecho. Várias, porque uma delas pode cair num ponto que o PDF desenha diferente. */
export function probesOf(text: string): Probe[] {
  return PROBE_STARTS.map((at) => ({ at, text: text.slice(at, at + PROBE) })).filter((p) => p.text.length >= (p.at ? PROBE : SHORTEST))
}

function nearest(haystack: string, needle: string, around: number): number {
  const after = haystack.indexOf(needle, Math.max(0, Math.round(around)))
  const before = haystack.lastIndexOf(needle, Math.max(0, Math.round(around)))
  if (after < 0 || before < 0) return Math.max(after, before)
  return after - around < around - before ? after : before
}

/**
 * Onde começa o trecho das amostras, na ocorrência mais perto do ponto esperado; `null` se nenhuma aparece. Negativo quando só a
 * continuação está aqui: o começo ficou antes deste texto.
 */
export function locate(haystack: string, probes: readonly Probe[], around: number): number | null {
  for (const probe of probes) {
    const found = nearest(haystack, probe.text, around + probe.at)
    if (found >= 0) return found - probe.at
  }
  return null
}

/** Último índice cujo valor não passa do pedido. */
function lastUpTo(count: number, value: (index: number) => number, limit: number): number {
  let low = 0
  let high = count - 1
  while (low < high) {
    const middle = Math.ceil((low + high) / 2)
    if (value(middle) <= limit) low = middle
    else high = middle - 1
  }
  return Math.max(0, low)
}

export const partOfUnit = (index: ReadingIndex, unit: number) => lastUpTo(index.parts.length, (i) => index.parts[i]!.unit, unit)
export const partOfLetters = (index: ReadingIndex, letters: number) => lastUpTo(index.parts.length, (i) => index.parts[i]!.letters, letters)

export function placeAt(stream: PartStream, position: number): Place {
  const i = lastUpTo(stream.starts.length, (n) => stream.starts[n]!, position)
  const start = stream.starts[i] ?? 0
  const length = (stream.starts[i + 1] ?? stream.text.length) - start
  return { unit: stream.first + i, offset: length > 0 ? Math.min(1, (position - start) / length) : 0 }
}

export function positionOf(stream: PartStream, place: Place): number {
  const i = Math.min(Math.max(0, place.unit - stream.first), stream.starts.length - 1)
  const start = stream.starts[i] ?? 0
  return Math.floor(start + place.offset * ((stream.starts[i + 1] ?? stream.text.length) - start))
}

/** Quanto do livro ficou para trás, de 0 a 1. */
export function fractionAt(index: ReadingIndex, place: Place): number {
  if (!index.letters) return 0
  const part = partOfUnit(index, place.unit)
  const from = index.parts[part]!
  const to = index.parts[part + 1] ?? { unit: index.units, letters: index.letters }
  const inside = to.unit > from.unit ? Math.min(1, (place.unit + place.offset - from.unit) / (to.unit - from.unit)) : 0
  return Math.min(1, (from.letters + inside * (to.letters - from.letters)) / index.letters)
}

/** Título em que o trecho está; -1 antes do primeiro. */
export function titleAt(toc: readonly Pick<ReadingTitle, 'unit'>[], unit: number): number {
  let found = -1
  for (const [i, entry] of toc.entries()) if (entry.unit <= unit) found = i
  return found
}

/** Do ponto esperado para fora: 5, 6, 4, 7, 3… */
export function outward(center: number, count: number, reach: number): number[] {
  const middle = Math.min(Math.max(0, Math.round(center)), count - 1)
  const order = [middle]
  for (let step = 1; step <= reach; step += 1) order.push(middle + step, middle - step)
  return order.filter((i) => i >= 0 && i < count)
}
