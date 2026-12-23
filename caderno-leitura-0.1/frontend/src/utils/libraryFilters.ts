/** Filtros da biblioteca no endereço da página (spec 130), sem Vue, para serem testados. */
export const FILTER_KEYS = ['tema', 'categoria', 'epoca', 'lugar', 'genero', 'lingua', 'autor'] as const
export type FilterKey = (typeof FILTER_KEYS)[number]
export type LibrarySort = 'relevancia' | 'recentes' | 'titulo' | 'ano'
export type LibraryFilters = Record<FilterKey, string[]> & { q: string; ordem: LibrarySort; pagina: number }

export const FILTER_LABELS: Record<FilterKey, string> = {
  tema: 'Tema', categoria: 'Área e categoria', epoca: 'Época', lugar: 'Lugar', genero: 'Gênero', lingua: 'Língua', autor: 'Autor',
}
export const SORT_LABELS: Record<LibrarySort, string> = {
  relevancia: 'Mais relevantes', recentes: 'Adicionados há pouco', titulo: 'Título', ano: 'Ano da edição',
}
const SAFE_VALUE = /^[a-z0-9][a-z0-9-]{0,119}$/

type Query = Record<string, unknown>

function first(value: unknown): string {
  const item = Array.isArray(value) ? value[0] : value
  return typeof item === 'string' ? item : ''
}

export function readFilters(query: Query): LibraryFilters {
  const filters = { q: first(query.q).slice(0, 200) } as LibraryFilters
  for (const key of FILTER_KEYS) {
    const values = first(query[key]).toLowerCase().split(',').map((v) => v.trim()).filter((v) => SAFE_VALUE.test(v))
    filters[key] = [...new Set(values)].slice(0, 20)
  }
  const sort = first(query.ordem) as LibrarySort
  filters.ordem = Object.hasOwn(SORT_LABELS, sort) ? sort : 'relevancia'
  const page = Number(first(query.pagina))
  filters.pagina = Number.isInteger(page) && page > 0 ? Math.min(page, 2000) : 1
  return filters
}

/** Só o que difere do padrão entra no endereço, sempre na mesma ordem. */
export function writeFilters(filters: LibraryFilters): Record<string, string> {
  const query: Record<string, string> = {}
  if (filters.q.trim()) query.q = filters.q.trim()
  for (const key of FILTER_KEYS) if (filters[key].length) query[key] = filters[key].join(',')
  if (filters.ordem !== 'relevancia') query.ordem = filters.ordem
  if (filters.pagina > 1) query.pagina = String(filters.pagina)
  return query
}

/** Consulta para a API; `fixed` é o tema ou a categoria da própria página. */
export function apiQuery(filters: LibraryFilters, fixed?: { key: FilterKey; value: string } | null): string {
  const merged = { ...filters }
  if (fixed) {
    // Na página de uma categoria, escolher uma subcategoria estreita a lista em vez de somar.
    const own = filters[fixed.key].filter((v) => v !== fixed.value)
    merged[fixed.key] = fixed.key === 'tema' || !own.length ? [fixed.value, ...own] : own
  }
  return new URLSearchParams(writeFilters(merged)).toString()
}

/**
 * Marca ou desmarca uma opção e volta à primeira página. Numa árvore, pai e filho não ficam marcados juntos:
 * "Europa" mais "Portugal" daria a Europa inteira, o contrário do que a pessoa quis.
 */
export function toggleFilter(
  filters: LibraryFilters, key: FilterKey, value: string, parents: Record<string, string | null> = {},
): LibraryFilters {
  const current = filters[key]
  const isAncestor = (candidate: string, of: string) => {
    for (let p = parents[of] ?? null, steps = 0; p && steps < 10; p = parents[p] ?? null, steps += 1) if (p === candidate) return true
    return false
  }
  const next = current.includes(value)
    ? current.filter((v) => v !== value)
    : [...current.filter((v) => !isAncestor(v, value) && !isAncestor(value, v)), value]
  return { ...filters, [key]: next, pagina: 1 }
}

export function clearFilters(filters: LibraryFilters): LibraryFilters {
  const cleared = { ...filters, pagina: 1 }
  for (const key of FILTER_KEYS) cleared[key] = []
  return cleared
}

export function countFilters(filters: LibraryFilters): number {
  return FILTER_KEYS.reduce((sum, key) => sum + filters[key].length, 0)
}

export interface TreeOption { value: string; label: string; count: number; parent: string | null }
export interface TreeRow extends TreeOption { depth: number; hasChildren: boolean; isOpen: boolean }

/** Árvore em linhas visíveis: um ramo abre quando a pessoa pede ou quando algo dentro dele está marcado. */
export function treeRows(options: TreeOption[], selected: string[], opened: ReadonlySet<string>): TreeRow[] {
  const known = new Set(options.map((o) => o.value))
  const children = new Map<string | null, TreeOption[]>()
  for (const option of options) {
    const parent = option.parent && known.has(option.parent) ? option.parent : null
    children.set(parent, [...(children.get(parent) ?? []), option])
  }
  const holdsSelection = (value: string): boolean =>
    (children.get(value) ?? []).some((c) => selected.includes(c.value) || holdsSelection(c.value))
  const rows: TreeRow[] = []
  const walk = (parent: string | null, depth: number) => {
    for (const option of children.get(parent) ?? []) {
      const hasChildren = children.has(option.value)
      const isOpen = hasChildren && (opened.has(option.value) || selected.includes(option.value) || holdsSelection(option.value))
      rows.push({ ...option, depth, hasChildren, isOpen })
      if (isOpen) walk(option.value, depth + 1)
    }
  }
  walk(null, 0)
  return rows
}
