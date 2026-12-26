/** Preferências do leitor (specs 135, FR-014, e 136, FR-005): valem para todos os livros e ficam só neste navegador. */
import { ref } from 'vue'
import type { FitMode } from '../utils/readerLayout'

export const SETTINGS_KEY = 'leitorum_leitor'
export const MIN_LETTER = 14
export const MAX_LETTER = 32
const VERSION = 1
/** De quantas em quantas páginas convidar a anotar (spec 138). */
export const REMINDER_PAGES = [5, 10, 20, 30] as const
const MODES: readonly FitMode[] = ['largura', 'pagina', 'duas']

export type ReaderView = 'pdf' | 'texto'
export type LetterFont = 'serifa' | 'sem-serifa'
export type TextPaper = 'claro' | 'sepia' | 'escuro'
export type Spacing = 'justo' | 'normal' | 'amplo'
export type Column = 'estreita' | 'media' | 'larga'
export type Reminders = 'desligados' | 'capitulo' | 'paginas'

export interface ReaderSettings {
  mode: FitMode; crop: boolean; tap: boolean
  /** `null`: a pessoa ainda não escolheu. */
  view: ReaderView | null; letter: number; font: LetterFont; spacing: Spacing; column: Column; paper: TextPaper
  /** Lembretes de anotação (spec 138): só valem para quem está logado. */
  reminders: Reminders; every: number
}
/** O que o aparelho sugere na primeira visita. */
export interface ReaderDefaults { touch: boolean; dark: boolean }
type Store = Pick<Storage, 'getItem' | 'setItem'>

const CHOICES = {
  view: ['pdf', 'texto'], font: ['serifa', 'sem-serifa'], spacing: ['justo', 'normal', 'amplo'],
  column: ['estreita', 'media', 'larga'], paper: ['claro', 'sepia', 'escuro'], reminders: ['desligados', 'capitulo', 'paginas'],
} as const
const NAMES = { view: 'leitor', font: 'fonte', spacing: 'linhas', column: 'coluna', paper: 'papel', reminders: 'lembretes' } as const

export const clampLetter = (size: number) => Math.min(MAX_LETTER, Math.max(MIN_LETTER, Math.round(size)))

export function parseSettings(raw: string | null, { touch, dark }: ReaderDefaults): ReaderSettings {
  const settings: ReaderSettings = {
    mode: 'largura', crop: true, tap: touch,
    view: null, letter: touch ? 18 : 19, font: 'serifa', spacing: 'normal', column: 'media', paper: dark ? 'escuro' : 'claro',
    reminders: 'desligados', every: 10,
  }
  try {
    const data = JSON.parse(raw ?? 'null') as Record<string, unknown> | null
    if (data?.v !== VERSION) return settings
    if (MODES.includes(data.modo as FitMode)) settings.mode = data.modo as FitMode
    if (typeof data.corte === 'boolean') settings.crop = data.corte
    if (typeof data.toque === 'boolean') settings.tap = data.toque
    if (typeof data.letra === 'number' && Number.isFinite(data.letra)) settings.letter = clampLetter(data.letra)
    if ((REMINDER_PAGES as readonly unknown[]).includes(data.cada)) settings.every = data.cada as number
    for (const key of Object.keys(CHOICES) as (keyof typeof CHOICES)[]) {
      const value = data[NAMES[key]]
      if ((CHOICES[key] as readonly unknown[]).includes(value)) Object.assign(settings, { [key]: value })
    }
  } catch {
    // conteúdo adulterado: valem os padrões
  }
  return settings
}

/** Como abrir um livro: a última escolha; sem ela, como ele já estava sendo lido; no primeiro, Texto no celular (Q1 da spec 136). */
export function firstView(chosen: ReaderView | null, before: ReaderView | null, touch: boolean, hasText: boolean): ReaderView {
  if (!hasText) return 'pdf'
  return chosen ?? before ?? (touch ? 'texto' : 'pdf')
}

function browserStorage(): Store | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage
  } catch {
    return null
  }
}

/** Primeira cor de fundo que aparece de fato: elemento transparente não conta. */
export function isDark(backgrounds: readonly string[]): boolean {
  for (const color of backgrounds) {
    const [r, g, b, alpha = 1] = (color.match(/\d+(\.\d+)?/g) ?? []).map(Number)
    if (r === undefined || g === undefined || b === undefined || alpha === 0) continue
    return 0.299 * r + 0.587 * g + 0.114 * b < 110
  }
  return false
}

function deviceDefaults(): ReaderDefaults {
  if (typeof window === 'undefined' || typeof matchMedia !== 'function') return { touch: false, dark: false }
  return { touch: matchMedia('(pointer: coarse)').matches, dark: isDark([document.body, document.documentElement].map((e) => getComputedStyle(e).backgroundColor)) }
}

export function useReaderSettings(storage: Store | null = browserStorage(), defaults: ReaderDefaults = deviceDefaults()) {
  let raw: string | null = null
  try {
    raw = storage?.getItem(SETTINGS_KEY) ?? null
  } catch {
    // bloqueado: valem os padrões
  }
  const settings = ref(parseSettings(raw, defaults))
  /** Sem escolha, o fundo do texto acompanha o tema do site a cada visita. */
  let paperChosen = raw !== null && parseSettings(raw, { ...defaults, dark: true }).paper === parseSettings(raw, { ...defaults, dark: false }).paper

  function update(change: Partial<ReaderSettings>): void {
    settings.value = { ...settings.value, ...change }
    if (change.paper) paperChosen = true
    const s = settings.value
    try {
      storage?.setItem(SETTINGS_KEY, JSON.stringify({
        v: VERSION, modo: s.mode, corte: s.crop, toque: s.tap,
        leitor: s.view, letra: s.letter, fonte: s.font, linhas: s.spacing, coluna: s.column, papel: paperChosen ? s.paper : undefined,
        lembretes: s.reminders, cada: s.every,
      }))
    } catch {
      // sem espaço ou bloqueado: vale só nesta página
    }
  }

  return { settings, update, touch: defaults.touch }
}
