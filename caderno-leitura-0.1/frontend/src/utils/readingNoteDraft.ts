/** Rascunho da anotação feita no leitor (spec 138, FR-009): só nesta aba, e apagado ao salvar ou sair da conta. */
export const NOTE_DRAFT_KEY = 'leitorum_anotacao'
export type NotePath = 'pensamento' | 'texto' | 'foto'
export const NOTE_SECTIONS = ['summary', 'explanation', 'concepts', 'references'] as const
export type NoteSections = Record<(typeof NOTE_SECTIONS)[number], string>
export interface NoteDraft {
  /** De quem é: outra conta na mesma aba não vê. */
  user: string
  work: number
  /** Capítulo de destino escolhido quando o texto começou; `null` no livro sem capítulos. */
  anchor: string | null
  path: NotePath
  thought: string
  sections: NoteSections
}
type Store = Pick<Storage, 'getItem' | 'setItem' | 'removeItem'>

export const emptySections = (): NoteSections => ({ summary: '', explanation: '', concepts: '', references: '' })
export const hasSections = (sections: NoteSections) => NOTE_SECTIONS.some((key) => sections[key].trim() !== '')
export const hasDraft = (draft: NoteDraft) => draft.thought.trim() !== '' || hasSections(draft.sections)

function tabStorage(): Store | null {
  try {
    return typeof window === 'undefined' ? null : window.sessionStorage
  } catch {
    return null
  }
}

const text = (value: unknown) => (typeof value === 'string' ? value : '')

/** Um rascunho por livro. Sem armazenamento, ele vale enquanto o leitor estiver aberto. */
const memory = new Map<number, NoteDraft>()

export function readNoteDraft(user: string, work: number, storage: Store | null = tabStorage()): NoteDraft {
  const blank: NoteDraft = { user, work, anchor: null, path: 'pensamento', thought: '', sections: emptySections() }
  const kept = memory.get(work)
  if (kept?.user === user) return { ...kept, sections: { ...kept.sections } }
  try {
    const data = JSON.parse(storage?.getItem(`${NOTE_DRAFT_KEY}:${work}`) ?? 'null') as Partial<NoteDraft> | null
    if (!data || data.user !== user) return blank
    const sections = emptySections()
    for (const key of NOTE_SECTIONS) sections[key] = text(data.sections?.[key])
    return { ...blank, anchor: text(data.anchor) || null, path: data.path === 'texto' ? 'texto' : 'pensamento', thought: text(data.thought), sections }
  } catch {
    return blank
  }
}

export function writeNoteDraft(draft: NoteDraft, storage: Store | null = tabStorage()): void {
  if (!hasDraft(draft)) return clearNoteDrafts(draft.work, storage)
  memory.set(draft.work, { ...draft, sections: { ...draft.sections } })
  try {
    storage?.setItem(`${NOTE_DRAFT_KEY}:${draft.work}`, JSON.stringify(draft))
  } catch {
    // sem espaço ou bloqueado: vale a memória
  }
}

/** Apaga o de um livro ou, ao sair da conta, todos. */
export function clearNoteDrafts(work?: number, storage: (Store & Partial<Pick<Storage, 'length' | 'key'>>) | null = tabStorage()): void {
  if (work === undefined) memory.clear()
  else memory.delete(work)
  try {
    if (!storage) return
    if (work !== undefined) return storage.removeItem(`${NOTE_DRAFT_KEY}:${work}`)
    const keys = Array.from({ length: storage.length ?? 0 }, (_, i) => storage.key?.(i) ?? '')
    for (const key of keys) if (key.startsWith(`${NOTE_DRAFT_KEY}:`)) storage.removeItem(key)
  } catch {
    // bloqueado: não havia nada gravado
  }
}
