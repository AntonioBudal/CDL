/** Texto de um livro, baixado em partes, e a procura do mesmo trecho no PDF e no texto (spec 136). */
import {
  buildStream, fractionAt, locate, outward, pageLetters, partOfLetters, partOfUnit, placeAt, positionOf, probesOf, titleAt,
  type PartStream, type Place, type ReadingIndex,
} from './readingPosition.ts'

const PART_REACH = 6
const PAGE_REACH = 150
/** O que não aparece no PDF: número de página da edição de origem e trechos escondidos. */
const HIDDEN = '.lt-pg, .lt-oculto'

export interface PageSource { pages: number; text: (page: number) => Promise<string> }

export function unitTexts(html: string): string[] {
  const root = new DOMParser().parseFromString(html, 'text/html')
  for (const node of root.querySelectorAll(HIDDEN)) node.remove()
  return [...root.querySelectorAll('[data-n]')].map((node) => node.textContent ?? '')
}

export function createBookFinder(index: ReadingIndex, load: (part: number) => Promise<string>, split: (html: string) => string[] = unitTexts) {
  const parts = new Map<number, Promise<string>>()
  const streams = new Map<number, Promise<PartStream>>()

  function part(number: number): Promise<string> {
    let found = parts.get(number)
    if (!found) {
      found = load(number)
      parts.set(number, found)
      found.catch(() => parts.delete(number)) // falha de rede: a próxima tentativa pede de novo
    }
    return found
  }

  function stream(number: number): Promise<PartStream> {
    let found = streams.get(number)
    if (!found) {
      found = part(number).then((html) => buildStream(index.parts[number]!.unit, split(html)))
      streams.set(number, found)
      found.catch(() => streams.delete(number))
    }
    return found
  }

  const expectedAt = (source: PageSource, page: number) => ((page - 1) / Math.max(1, source.pages)) * index.letters

  /** Trecho do texto que abre uma página do PDF; `null` sem correspondência segura. */
  async function findPage(source: PageSource, page: number): Promise<Place | null> {
    if (page <= 1 || !index.units) return { unit: 0, offset: 0 }
    const expected = expectedAt(source, page)
    for (const candidate of [page, page + 1, page + 2]) { // página só com figura: vale a seguinte
      if (candidate > source.pages) break
      const probes = probesOf(pageLetters(await source.text(candidate), candidate))
      if (!probes.length) continue
      for (const number of outward(partOfLetters(index, expected), index.parts.length, PART_REACH)) {
        const found = await stream(number)
        const position = locate(found.text, probes, expected - index.parts[number]!.letters)
        if (position !== null) return placeAt(found, Math.max(0, position))
      }
    }
    return null
  }

  /** O mesmo, mas sempre com resposta: na dúvida, o começo do capítulo provável. */
  async function placeOfPage(source: PageSource, page: number): Promise<Place> {
    const found = await findPage(source, page)
    if (found) return found
    const likely = index.parts[partOfLetters(index, expectedAt(source, page))]!.unit
    return { unit: index.toc[titleAt(index.toc, likely)]?.unit ?? likely, offset: 0 }
  }

  /** Página do PDF em que está um trecho do texto; `null` se não achar. */
  async function pageOfPlace(source: PageSource, place: Place): Promise<number | null> {
    if (place.unit <= 0 && place.offset === 0) return 1
    const number = partOfUnit(index, place.unit)
    const here = await stream(number)
    let ahead = here.text.slice(positionOf(here, place))
    if (ahead.length < 300 && number + 1 < index.parts.length) ahead += (await stream(number + 1)).text.slice(0, 300)
    const probes = probesOf(ahead)
    if (!probes.length) return null
    const cache = new Map<number, Promise<string>>()
    const letters = (page: number) => {
      if (page > source.pages) return Promise.resolve('')
      let text = cache.get(page)
      if (!text) cache.set(page, (text = source.text(page).then((t) => pageLetters(t, page))))
      return text
    }
    for (const i of outward(fractionAt(index, place) * (source.pages - 1), source.pages, PAGE_REACH)) {
      const own = await letters(i + 1)
      // O trecho pode começar no fim de uma página e continuar na outra.
      const position = locate(own + (await letters(i + 2)).slice(0, 60), probes, 0)
      if (position !== null && position < own.length) return position < 0 && i > 0 ? i : i + 1
    }
    return null
  }

  return { index, part, stream, findPage, placeOfPage, pageOfPlace }
}

export type BookFinder = ReturnType<typeof createBookFinder>
