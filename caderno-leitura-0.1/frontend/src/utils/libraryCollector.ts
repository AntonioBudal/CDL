import { formatDateTime } from '../i18n/format.ts'
import { languageName } from './libraryFormat.ts'

export const OTHERS = 'outras'

export const groupName = (code: string): string => (code === OTHERS ? 'Outras línguas' : languageName(code))

/** Uma linha por língua, da maior meta para a menor; língua sem meta mas com livro publicado também aparece. */
export function languageRows(goals: Record<string, number>, done: Record<string, number>) {
  return [...new Set([...Object.keys(goals), ...Object.keys(done)])]
    .map((code) => ({ code, name: groupName(code), goal: goals[code] ?? 0, done: done[code] ?? 0 }))
    .filter((row) => row.goal > 0 || row.done > 0)
    .sort((a, b) => b.goal - a.goal || a.name.localeCompare(b.name))
}

export const weightsTotal = (weights: Record<string, number>): number =>
  Object.values(weights).reduce((sum, value) => sum + (Number.isFinite(value) && value > 0 ? value : 0), 0)

export const runDate = (value: string): string => formatDateTime(value)
