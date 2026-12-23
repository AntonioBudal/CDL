import { formatNumber, uiLocale } from '../i18n/format.ts'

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

/** Id no começo do endereço da obra ("12-dom-casmurro"). */
export function workIdFromSlug(slug: unknown): number | null {
  const match = typeof slug === 'string' ? /^(\d{1,15})(?:-|$)/.exec(slug) : null
  return match ? Number(match[1]) : null
}
