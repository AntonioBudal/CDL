/** Preferências do leitor (spec 135, FR-014): valem para todos os livros e ficam só neste navegador. */
import { ref } from 'vue'
import type { FitMode } from '../utils/readerLayout'

export const SETTINGS_KEY = 'leitorum_leitor'
const VERSION = 1
const MODES: readonly FitMode[] = ['largura', 'pagina', 'duas']

export interface ReaderSettings { mode: FitMode; crop: boolean; tap: boolean }
type Store = Pick<Storage, 'getItem' | 'setItem'>

export function parseSettings(raw: string | null, touch: boolean): ReaderSettings {
  const settings: ReaderSettings = { mode: 'largura', crop: true, tap: touch }
  try {
    const data = JSON.parse(raw ?? 'null') as Record<string, unknown> | null
    if (data?.v !== VERSION) return settings
    if (MODES.includes(data.modo as FitMode)) settings.mode = data.modo as FitMode
    if (typeof data.corte === 'boolean') settings.crop = data.corte
    if (typeof data.toque === 'boolean') settings.tap = data.toque
  } catch {
    // conteúdo adulterado: valem os padrões
  }
  return settings
}

function browserStorage(): Store | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage
  } catch {
    return null
  }
}

const hasTouch = () => typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches

export function useReaderSettings(storage: Store | null = browserStorage(), touch: boolean = hasTouch()) {
  let raw: string | null = null
  try {
    raw = storage?.getItem(SETTINGS_KEY) ?? null
  } catch {
    // bloqueado: valem os padrões
  }
  const settings = ref(parseSettings(raw, touch))

  function update(change: Partial<ReaderSettings>): void {
    settings.value = { ...settings.value, ...change }
    const { mode, crop, tap } = settings.value
    try {
      storage?.setItem(SETTINGS_KEY, JSON.stringify({ v: VERSION, modo: mode, corte: crop, toque: tap }))
    } catch {
      // sem espaço ou bloqueado: vale só nesta página
    }
  }

  return { settings, update }
}
