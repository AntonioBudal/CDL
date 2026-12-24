/** Biblioteca pública (spec 130). Os nomes seguem `backend/app/schemas/library.py`. */
export type PersonRole = 'autor' | 'tradutor' | 'organizador' | 'ilustrador' | 'prefaciador'
export type TermKind = 'categoria' | 'tema' | 'epoca' | 'lugar' | 'genero'

export interface LibraryState { enabled: boolean; available: boolean }
export interface TermRef { kind: TermKind; slug: string; label: string }
export interface TermWithCount extends TermRef { count: number }
export interface WorkCardData {
  id: number; slug: string; title: string; subtitle: string; authors: string[]
  language: string; year: number | null; pages: number | null; cover: string
}
export interface FacetOption { value: string; label: string; count: number; parent: string | null }
export interface WorkList {
  total: number; page: number; pages: number; items: WorkCardData[]
  facets: Record<string, FacetOption[]>; selected: Record<string, FacetOption[]>; suggestions: TermWithCount[]
}
export interface CategoryNode { slug: string; label: string; count: number; children: CategoryNode[] }
export interface LibraryShortcut { slug: string; label: string; filters: Record<string, string[]> }
export interface LibraryHome {
  total: number; categories: CategoryNode[]; themes: TermWithCount[]; shortcuts: LibraryShortcut[]; recent: WorkCardData[]
}
export interface WorkFile { url: string; size: number; pages: number | null; is_generated: boolean }
export interface WorkPerson {
  id: number; name: string; role: PersonRole; birth_year: number | null; death_year: number | null; is_anonymous: boolean
}
export interface WorkDetail extends WorkCardData {
  original_title: string; description: string; people: WorkPerson[]; terms: TermRef[]; file: WorkFile | null
  rights: { basis: string; license_code: string; license_url: string; reviewed: boolean }
  source_name: string; source_url: string; published_at: string | null
  editions: WorkCardData[]; similar: WorkCardData[]; has_text?: boolean
}
export interface TermDetail extends TermWithCount {
  synonyms: string[]; parent: TermRef | null; children: TermWithCount[]; related: TermWithCount[]
}
export type RemovalReason = 'direitos' | 'dados_errados' | 'arquivo_ruim' | 'outro'

// ---------------------------------------------------------------- administração
export type WorkStatus = 'rascunho' | 'conferencia' | 'publicada' | 'retirada'
export interface PersonInput {
  name: string; role: PersonRole; birth_year: number | null; death_year: number | null; aliases: string; is_anonymous: boolean
}
export interface WorkInput {
  title: string; subtitle: string; original_title: string; language: string; year: number | null; description: string
  group_key: string; license_code: string; license_url: string; source_name: string; source_url: string
  people: PersonInput[]; term_ids: number[]
}
export interface AdminWorkRow {
  id: number; title: string; authors: string[]; language: string; status: WorkStatus; status_reason: string
  downloads: number; updated_at: string
}
export interface AdminWork extends AdminWorkRow, Omit<WorkInput, 'term_ids'> {
  slug: string; terms: (TermRef & { id: number })[]; file: WorkFile | null; file_missing: boolean; file_warnings: string
  rights: { status: 'livre' | 'conferir' | 'recusado'; basis: string; reasons: string[] }
  rights_note: string; rights_reviewed_by: string; rights_reviewed_at: string | null
}
export interface AdminTerm {
  id: number; kind: TermKind; slug: string; label: string; names: Record<string, string>; synonyms: Record<string, string[]>
  parent_id: number | null; related_ids: number[]; is_active: boolean; count: number
}
export interface AdminTermInput {
  names: Record<string, string>; synonyms: Record<string, string[]>; parent_id: number | null; related_ids: number[]
}
export interface RemovalRequest {
  id: number; work_id: number; work_title: string; work_status: WorkStatus; reason: RemovalReason; message: string
  contact: string; created_at: string; closed_at: string | null; outcome: string; outcome_note: string
}
export interface LibrarySummary {
  by_status: Partial<Record<WorkStatus, number>>; files: number; used_bytes: number; max_bytes: number
  free_bytes: number; open_requests: number; missing_files: number[]
}

// ---------------------------------------------------------------- coletor (spec 131)
export interface CollectorSettings {
  weekly_enabled: boolean; auto_publish: boolean; weekly_goal: number; weights: Record<string, number>
  start_hour: number; end_hour: number; pause_seconds: number; review_quota: number; min_free_memory_mb: number
}
export interface CollectorRun {
  kind: string; started_at: string; finished_at: string | null; running: boolean; outcome: string
  report: {
    escolhidos_por_lingua?: Record<string, number>
    escolhidos?: { codigo: string; titulo: string; autor: string; lingua: string; conferir: boolean }[]
  }
}
export interface CollectorState {
  settings: CollectorSettings; blocked: boolean; blocked_reason: string; not_before: string | null
  goals: Record<string, number>; week_published: Record<string, number>; week_stages: Record<string, number>
  total_stages: Record<string, number>; waiting_approval: number
  problems: { title: string; stage: string; reason: string }[]
  last_run: CollectorRun | null; simulation: CollectorRun | null
}
export interface SubjectRow { scheme: string; value: string; books: number }
