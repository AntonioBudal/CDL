/**
 * O que cada livro já teve de convite (spec 138, FR-005): capítulos anotados, pulados e pendentes.
 *
 * Fica só neste navegador, como a página em que a pessoa parou. Bloqueado o armazenamento, vale até fechar a página.
 */
import { ref } from 'vue'

export const REMINDERS_KEY = 'leitorum_lembretes'
export const MAX_REMINDER_BOOKS = 50
const MAX_CHAPTERS = 500
const VERSION = 1

export type ChapterState = 'anotado' | 'pulado' | 'pendente'
export interface BookReminders {
  id: number
  /** "Desligar neste livro". */
  off: boolean
  /** Âncora do capítulo no livro -> o que houve com ele. */
  chapters: Record<string, ChapterState>
  /** Convites seguidos sem anotação. */
  refused: number
  at: number
}
type Store = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>

const STATES: readonly unknown[] = ['anotado', 'pulado', 'pendente']

function browserStorage(): Store | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage
  } catch {
    return null
  }
}

/** Aceita só entradas bem formadas: o conteúdo pode ter sido editado. */
export function parseReminders(raw: string | null): BookReminders[] {
  try {
    const data = JSON.parse(raw ?? 'null') as { v?: unknown; books?: unknown } | null
    if (data?.v !== VERSION || !Array.isArray(data.books)) return []
    return data.books.flatMap((item): BookReminders[] => {
      const b = item as Partial<BookReminders> | null
      if (!b || !Number.isInteger(b.id) || b.id! <= 0) return []
      const chapters = Object.entries(b.chapters ?? {}).filter(([anchor, state]) => anchor.length <= 210 && STATES.includes(state))
      return [{
        id: b.id!, off: b.off === true, chapters: Object.fromEntries(chapters.slice(0, MAX_CHAPTERS)),
        refused: Number.isInteger(b.refused) && b.refused! > 0 ? b.refused! : 0, at: Number.isFinite(b.at) ? b.at! : 0,
      }]
    }).sort((x, y) => y.at - x.at).slice(0, MAX_REMINDER_BOOKS)
  } catch {
    return []
  }
}

export function useNoteReminders(storage: Store | null = browserStorage(), now: () => number = Date.now) {
  const books = ref<BookReminders[]>([])
  let persistent = storage !== null

  function reload(): void {
    if (!persistent) return
    try {
      books.value = parseReminders(storage!.getItem(REMINDERS_KEY))
    } catch {
      persistent = false
    }
  }

  const find = (id: number): BookReminders =>
    books.value.find((b) => b.id === id) ?? { id, off: false, chapters: {}, refused: 0, at: 0 }

  function save(id: number, change: (book: BookReminders) => Partial<BookReminders>): void {
    reload() // outra aba pode ter gravado outro livro
    const book = find(id)
    books.value = [{ ...book, ...change(book), at: now() }, ...books.value.filter((b) => b.id !== id)].slice(0, MAX_REMINDER_BOOKS)
    if (!storage) return
    try {
      storage.setItem(REMINDERS_KEY, JSON.stringify({ v: VERSION, books: books.value }))
      persistent = true
    } catch {
      persistent = false // sem espaço ou bloqueado: vale só nesta página
    }
  }

  function mark(id: number, anchor: string, state: ChapterState): void {
    // O que já foi anotado continua anotado.
    save(id, (book) => (book.chapters[anchor] === 'anotado' ? {} : { chapters: { ...book.chapters, [anchor]: state } }))
  }

  const setOff = (id: number, off: boolean) => save(id, () => ({ off, refused: 0 }))
  const refuse = (id: number) => save(id, (book) => ({ refused: book.refused + 1 }))
  const noted = (id: number) => save(id, () => ({ refused: 0 }))

  reload()
  return { books, find, mark, setOff, refuse, noted }
}
