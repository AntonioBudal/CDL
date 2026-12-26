/** Biblioteca pública (spec 130): nenhuma chamada pública depende de conta. */
import { request } from '../services/api.ts'
import type {
  AdminTerm, AdminTermInput, AdminWork, AdminWorkRow, CollectorSettings, CollectorState, LibraryHome, LibraryState, LibrarySummary,
  RemovalReason, RemovalRequest, SubjectRow, TermDetail, TermKind, WorkDetail, WorkInput, WorkList,
} from '../types/publicLibrary.ts'
import type { ReadingIndex } from '../utils/readingPosition.ts'

const send = (method: string, body?: unknown): RequestInit =>
  body === undefined ? { method } : { method, body: JSON.stringify(body) }

export const publicLibraryApi = {
  state: (signal?: AbortSignal) => request<LibraryState>('/biblioteca/estado', { signal }),
  home: (signal?: AbortSignal) => request<LibraryHome>('/biblioteca/inicio', { signal }),
  works: (query: string, signal?: AbortSignal) => request<WorkList>(`/biblioteca/obras${query ? `?${query}` : ''}`, { signal }),
  work: (id: number, signal?: AbortSignal) => request<WorkDetail>(`/biblioteca/obras/${id}`, { signal }),
  textIndex: (id: number) => request<ReadingIndex>(`/biblioteca/obras/${id}/texto`),
  textPart: (id: number, part: number) => request<{ html: string }>(`/biblioteca/obras/${id}/texto/${part}`),
  term: (kind: string, slug: string, signal?: AbortSignal) =>
    request<TermDetail>(`/biblioteca/termos/${kind}/${encodeURIComponent(slug)}`, { signal }),
  requestRemoval: (payload: { work_id: number; reason: RemovalReason; message: string; contact: string }) =>
    request<{ detail: string }>('/biblioteca/pedidos-de-remocao', send('POST', payload)),
}

/** Só com sessão (spec 137): copia o livro para o acervo da pessoa. */
export const libraryStudyApi = {
  find: (workId: number) => request<{ book_id: number | null }>(`/books/from-library/${workId}`),
  /** Livro e capítulo dos estudos para uma anotação (spec 138). O navegador manda só a posição; `null`: livro sem capítulos. */
  chapter: (workId: number, anchor: string | null) =>
    request<{ book_id: number; chapter_id: number }>(`/books/from-library/${workId}/chapters`, send('POST', { anchor })),
  take: (workId: number) => request<{ book_id: number; created: boolean; cover_copied: boolean }>(`/books/from-library/${workId}`, send('POST')),
}

const ADMIN = '/admin/biblioteca'

export const libraryAdminApi = {
  summary: () => request<LibrarySummary>(`${ADMIN}/resumo`),
  works: (params: { estado: string; q: string; pagina: number }) =>
    request<{ total: number; items: AdminWorkRow[] }>(
      `${ADMIN}/obras?estado=${params.estado}&q=${encodeURIComponent(params.q)}&pagina=${params.pagina}`),
  work: (id: number) => request<AdminWork>(`${ADMIN}/obras/${id}`),
  createWork: (payload: WorkInput) => request<AdminWork>(`${ADMIN}/obras`, send('POST', payload)),
  updateWork: (id: number, payload: WorkInput) => request<AdminWork>(`${ADMIN}/obras/${id}`, send('PUT', payload)),
  uploadFile: (id: number, file: File) => {
    const form = new FormData()
    form.append('arquivo', file)
    return request<AdminWork>(`${ADMIN}/obras/${id}/arquivo`, { method: 'POST', body: form })
  },
  publish: (id: number, justification: string) =>
    request<AdminWork>(`${ADMIN}/obras/${id}/publicar`, send('POST', { justification })),
  withdraw: (id: number, reason: string) => request<AdminWork>(`${ADMIN}/obras/${id}/retirar`, send('POST', { reason })),
  terms: () => request<AdminTerm[]>(`${ADMIN}/termos`),
  createTerm: (payload: AdminTermInput & { kind: TermKind }) => request<AdminTerm>(`${ADMIN}/termos`, send('POST', payload)),
  updateTerm: (id: number, payload: AdminTermInput & { is_active: boolean }) =>
    request<AdminTerm>(`${ADMIN}/termos/${id}`, send('PUT', payload)),
  mergeTerm: (id: number, targetId: number) =>
    request<AdminTerm>(`${ADMIN}/termos/${id}/juntar`, send('POST', { target_id: targetId })),
  requests: (closed: boolean) => request<RemovalRequest[]>(`${ADMIN}/pedidos?encerrados=${closed}`),
  closeRequest: (id: number, outcome: string, note: string) =>
    request<RemovalRequest>(`${ADMIN}/pedidos/${id}/encerrar`, send('POST', { outcome, note })),
  fileUrl: (id: number) => `/api${ADMIN}/obras/${id}/arquivo`,
  collector: () => request<CollectorState>(`${ADMIN}/coletor`),
  saveCollector: (payload: CollectorSettings) => request<CollectorState>(`${ADMIN}/coletor/configuracao`, send('PUT', payload)),
  unblockCollector: () => request<CollectorState>(`${ADMIN}/coletor/religar`, send('POST')),
  simulateCollector: () => request<{ detail: string }>(`${ADMIN}/coletor/simular`, send('POST')),
  subjects: () => request<SubjectRow[]>(`${ADMIN}/coletor/assuntos`),
  decideSubject: ({ scheme, value, term_ids }: { scheme: string; value: string; term_ids: number[] }) =>
    request<{ reclassified: number; published: number }>(`${ADMIN}/coletor/assuntos`, send('POST', { scheme, value, term_ids })),
  fileListUrl: `/api${ADMIN}/lista-de-arquivos.csv`,
}
