/**
 * Progresso de leitura da biblioteca pública (spec 130, FR-018).
 *
 * Fica só neste navegador, em `localStorage`, e nunca vai ao servidor: cookies iriam em todo pedido. Se o navegador
 * bloquear o armazenamento, a leitura funciona e apenas não é lembrada.
 */
import { ref } from 'vue'

export const PROGRESS_KEY = 'leitorum_biblioteca'
export const MAX_BOOKS = 50
export const MAX_MARKS = 200
const VERSION = 1

import type { Place } from '../utils/readingPosition.ts'

export interface TextMark { unit: number; label: string }

export interface BookProgress {
  id: number
  slug: string
  title: string
  page: number
  pages: number
  /** 0 = ajustar à largura. */
  zoom: number
  marks: number[]
  /** Só quando a última leitura foi no modo Texto (spec 136); aí `page` é uma estimativa. */
  text?: Place
  textMarks?: TextMark[]
  at: number
}

export interface StorageLike {
  getItem(key: string): string | null
  setItem(key: string, value: string): void
  removeItem(key: string): void
}

function browserStorage(): StorageLike | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage // alguns navegadores lançam erro só de ler
  } catch {
    return null
  }
}

const isPage = (value: unknown): value is number => Number.isInteger(value) && (value as number) > 0 && (value as number) < 100_000

function parsePlace(value: unknown): Place | undefined {
  const place = value as Partial<Place> | null
  if (!place || !Number.isInteger(place.unit) || place.unit! < 0 || typeof place.offset !== 'number') return undefined
  return { unit: place.unit!, offset: Math.min(1, Math.max(0, place.offset || 0)) }
}

function parseTextMarks(value: unknown): TextMark[] {
  if (!Array.isArray(value)) return []
  const marks = value.flatMap((item): TextMark[] => {
    const m = item as Partial<TextMark> | null
    return m && Number.isInteger(m.unit) && m.unit! >= 0 && typeof m.label === 'string' ? [{ unit: m.unit!, label: m.label.slice(0, 120) }] : []
  })
  return [...new Map(marks.map((m) => [m.unit, m])).values()].sort((x, y) => x.unit - y.unit).slice(0, MAX_MARKS)
}

/** Aceita só entradas bem formadas: o conteúdo pode ter sido editado ou ser de outra versão. */
export function parseProgress(raw: string | null): BookProgress[] {
  if (!raw) return []
  try {
    const data = JSON.parse(raw) as { v?: unknown; books?: unknown }
    if (data?.v !== VERSION || !Array.isArray(data.books)) return []
    return data.books.flatMap((item): BookProgress[] => {
      const b = item as Partial<BookProgress> | null
      if (!b || !isPage(b.id) || !isPage(b.page) || !isPage(b.pages)) return []
      if (typeof b.slug !== 'string' || !/^\d+-[a-z0-9-]+$/.test(b.slug) || typeof b.title !== 'string') return []
      const zoom = typeof b.zoom === 'number' && b.zoom >= 0.25 && b.zoom <= 5 ? b.zoom : 0
      const marks = Array.isArray(b.marks) ? [...new Set(b.marks.filter(isPage))].sort((x, y) => x - y).slice(0, MAX_MARKS) : []
      const text = parsePlace(b.text)
      const textMarks = parseTextMarks(b.textMarks)
      return [{
        id: b.id, slug: b.slug, title: b.title.slice(0, 500), page: Math.min(b.page, b.pages), pages: b.pages, zoom, marks,
        at: typeof b.at === 'number' && Number.isFinite(b.at) ? b.at : 0,
        ...(text ? { text } : {}), ...(textMarks.length ? { textMarks } : {}),
      }]
    }).sort((x, y) => y.at - x.at).slice(0, MAX_BOOKS)
  } catch {
    return []
  }
}

export function createReadingProgress(storage: StorageLike | null = browserStorage(), now: () => number = Date.now) {
  const books = ref<BookProgress[]>([])
  const persistent = ref(storage !== null)

  function reload(): void {
    try {
      const saved = parseProgress(storage?.getItem(PROGRESS_KEY) ?? null)
      if (storage) books.value = saved
    } catch {
      persistent.value = false
    }
  }

  function write(): void {
    if (!storage) return
    try {
      if (books.value.length) storage.setItem(PROGRESS_KEY, JSON.stringify({ v: VERSION, books: books.value }))
      else storage.removeItem(PROGRESS_KEY)
      persistent.value = true
    } catch {
      persistent.value = false // sem espaço ou bloqueado: vale só nesta página
    }
  }

  const find = (id: number) => books.value.find((b) => b.id === id)

  function save(entry: Omit<BookProgress, 'marks' | 'at'> & { marks?: number[] }): void {
    if (persistent.value) reload() // outra aba pode ter gravado outro livro
    const marks = entry.marks ?? find(entry.id)?.marks ?? []
    const textMarks = entry.textMarks ?? find(entry.id)?.textMarks
    books.value = [{ ...entry, marks, ...(textMarks?.length ? { textMarks } : { textMarks: undefined }), at: now() }, ...books.value.filter((b) => b.id !== entry.id)].slice(0, MAX_BOOKS)
    write()
  }

  function toggleMark(id: number, page: number): void {
    const book = find(id)
    if (!book) return
    const marks = book.marks.includes(page) ? book.marks.filter((p) => p !== page) : [...book.marks, page].sort((a, b) => a - b)
    save({ ...book, marks: marks.slice(0, MAX_MARKS) })
  }

  function toggleTextMark(id: number, mark: TextMark, lastUnit: number): void {
    const book = find(id)
    if (!book) return
    const old = book.textMarks ?? []
    const others = old.filter((m) => m.unit < mark.unit || m.unit > lastUnit) // desmarca o que está na tela
    const textMarks = others.length < old.length ? others : [...old, mark].sort((a, b) => a.unit - b.unit).slice(0, MAX_MARKS)
    save({ ...book, textMarks })
  }

  function remove(id: number): void {
    if (persistent.value) reload()
    books.value = books.value.filter((b) => b.id !== id)
    write()
  }

  function clear(): void {
    books.value = []
    write()
  }

  reload()
  return { books, persistent, find, save, toggleMark, toggleTextMark, remove, clear, reload }
}

let shared: ReturnType<typeof createReadingProgress> | null = null

export function useReadingProgress() {
  shared ??= createReadingProgress()
  return shared
}
