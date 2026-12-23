import type { AdminWork, PersonInput, WorkInput, WorkStatus } from '../types/publicLibrary.ts'

export const STATUS_LABELS: Record<WorkStatus, string> = {
  rascunho: 'Rascunho', conferencia: 'Em conferência', publicada: 'Publicado', retirada: 'Retirado',
}

export function normalizeText(text: string): string {
  return text.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/\s+/g, ' ').trim()
}

export function emptyPerson(): PersonInput {
  return { name: '', role: 'autor', birth_year: null, death_year: null, aliases: '', is_anonymous: false }
}

export function emptyWork(): WorkInput {
  return {
    title: '', subtitle: '', original_title: '', language: 'pt', year: null, description: '', group_key: '',
    license_code: '', license_url: '', source_name: '', source_url: '', people: [emptyPerson()], term_ids: [],
  }
}

/** Só os campos que a edição envia. */
export function workToInput(work: AdminWork): WorkInput {
  const { title, subtitle, original_title, language, year, description, group_key, license_code, license_url, source_name, source_url } = work
  return {
    title, subtitle, original_title, language, year, description, group_key, license_code, license_url, source_name, source_url,
    people: work.people.map((p) => ({ ...p })), term_ids: work.terms.map((t) => t.id),
  }
}

/** Campo de ano: vazio vira `null`; um número negativo é antes de Cristo. */
export function parseYear(value: unknown): number | null {
  const text = String(value ?? '').trim()
  if (!text) return null
  const year = Number(text)
  return Number.isInteger(year) ? year : null
}

export const splitNames = (text: string): string[] => [...new Set(text.split(/[;\n]/).map((s) => s.trim()).filter(Boolean))]
