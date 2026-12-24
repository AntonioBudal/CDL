import { formatNumber, uiLocale } from '../i18n/format.ts'
import type { WorkDetail } from '../types/publicLibrary.ts'

/** Nome da língua no idioma da interface; o código, se o navegador não a conhecer. */
export function languageName(code: string): string {
  try {
    const name = new Intl.DisplayNames([uiLocale()], { type: 'language' }).of(code)
    return name ? name.charAt(0).toLocaleUpperCase(uiLocale()) + name.slice(1) : code
  } catch {
    return code
  }
}

export function fileSize(bytes: number): string {
  if (bytes < 1_000_000) return `${formatNumber(Math.max(1, Math.round(bytes / 1000)))} KB`
  if (bytes < 1_000_000_000) return `${formatNumber(bytes / 1_000_000, { maximumFractionDigits: 1 })} MB`
  return `${formatNumber(bytes / 1_000_000_000, { maximumFractionDigits: 1 })} GB`
}

export function plural(count: number, one: string, many: string): string {
  return `${formatNumber(count)} ${count === 1 ? one : many}`
}

/** "1839–1908", "†1908", "nasc. 1839" ou vazio; anos negativos viram "a.C.". */
export function lifeYears(birth: number | null, death: number | null): string {
  const year = (value: number) => (value < 0 ? `${-value} a.C.` : String(value))
  if (birth !== null && death !== null) return `${year(birth)}–${year(death)}`
  if (death !== null) return `†${year(death)}`
  return birth !== null ? `nasc. ${year(birth)}` : ''
}

export function rightsSentence(rights: WorkDetail['rights'] | undefined): string {
  if (!rights) return ''
  if (rights.basis === 'licenca_aberta') return 'Publicado com licença livre, que permite copiar e distribuir.'
  if (rights.basis === 'dominio_publico') return 'Em domínio público no Brasil: todas as pessoas que criaram esta edição morreram há mais de 70 anos.'
  return 'Publicação conferida pela administração da biblioteca.'
}

/** Id no começo do endereço da obra ("12-dom-casmurro"). */
export function workIdFromSlug(slug: unknown): number | null {
  const match = typeof slug === 'string' ? /^(\d{1,15})(?:-|$)/.exec(slug) : null
  return match ? Number(match[1]) : null
}
