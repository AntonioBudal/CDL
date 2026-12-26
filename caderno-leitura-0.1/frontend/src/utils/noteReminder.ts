/**
 * Quando convidar a anotar (spec 138, FR-003). Regra pura: recebe por onde a leitura passou e diz se é hora do convite.
 *
 * Só conta a leitura em sequência. Um salto, ou páginas passadas depressa, recomeça a contagem.
 */
export type ReminderMode = 'capitulo' | 'paginas'

export interface Step {
  /** Posição em páginas; no modo Texto, estimada pelo avanço no livro. */
  page: number
  /** Capítulo no alto da tela, -1 antes do primeiro; `null` quando não se sabe. */
  chapter: number | null
  /** A última página ou o último trecho está na tela. */
  end: boolean
  at: number
  /** Sumário, marcador, ligação, número da página ou troca de modo. */
  jump?: boolean
}
export interface Invite {
  /** O que anotar: o capítulo que acabou ou, por páginas, o que está em leitura. -1: sem capítulo. */
  chapter: number
  kind: ReminderMode
}
export interface Outcome {
  invite?: Invite
  /** O cartão ficou sem resposta e deve sair. */
  ignored?: boolean
  /** Capítulo curto demais para um convite: fica pendente para o próximo. */
  short?: number
}
export interface ReminderRules {
  mode: ReminderMode
  every: number
  /** Capítulo já anotado, pulado ou pendente não gera outro convite. */
  handled: (chapter: number) => boolean
}
export type Answer = 'anotou' | 'pulou' | 'depois' | 'ignorado'

export const MIN_PAGES = 3
export const MIN_SECONDS_PER_PAGE = 15
export const IGNORED_AFTER = 2
export const LATER_AFTER = 3
/** Avanço maior do que isto num só movimento é salto. */
const LONGEST_STEP = 3
/** Uma página parada na tela por muito tempo não paga as que passaram depressa. */
const MAX_SECONDS_PER_PAGE = 2 * MIN_SECONDS_PER_PAGE

export function createNoteReminder(rules: ReminderRules) {
  let last: Step | null = null
  /** Ponto mais avançado da leitura em sequência: voltar para reler não conta de novo. */
  let furthest = 0
  let checked = { page: 0, at: 0 }
  let samples: { pages: number; seconds: number }[] = []
  let chapter: number | null = null
  /** A pessoa entrou lendo no capítulo, e não por um salto no meio dele. */
  let entered = false
  let shownAt: number | null = null
  let wait = rules.mode === 'paginas' ? rules.every : MIN_PAGES
  let ended = false

  const total = (key: 'pages' | 'seconds') => samples.reduce((sum, sample) => sum + sample[key], 0)
  const read = () => total('pages') + Math.max(0, furthest - checked.page)
  const calm = () => samples.length > 0 && total('seconds') >= total('pages') * MIN_SECONDS_PER_PAGE

  function restart(page: number, at: number) {
    checked = { page, at }
    furthest = page
    samples = []
  }

  /** Fecha cada página lida. Se as últimas passaram depressa, a contagem recomeça. */
  function count(step: Step) {
    furthest = Math.max(furthest, step.page)
    const pages = furthest - checked.page
    if (pages < 1) return
    samples.push({ pages, seconds: Math.min((step.at - checked.at) / 1000, pages * MAX_SECONDS_PER_PAGE) })
    checked = { page: furthest, at: step.at }
    let recent = 0
    let seconds = 0
    for (let i = samples.length - 1; i >= 0 && recent < MIN_PAGES; i -= 1) {
      recent += samples[i]!.pages
      seconds += samples[i]!.seconds
    }
    if (recent >= MIN_PAGES && seconds < recent * MIN_SECONDS_PER_PAGE) samples = []
  }

  function invite(what: Invite): Outcome {
    shownAt = furthest
    return { invite: what }
  }

  function jumped(step: Step): Outcome {
    restart(step.page, step.at)
    if (shownAt !== null) shownAt = step.page // o cartão continua: as páginas valem a partir daqui
    if (step.chapter !== null && step.chapter !== chapter) {
      chapter = step.chapter
      entered = false
    }
    ended = step.end
    return {}
  }

  function move(step: Step): Outcome {
    const jump = last === null || step.jump === true || Math.abs(step.page - last.page) > LONGEST_STEP
    last = step
    if (jump) return jumped(step)
    count(step)
    const passed = step.chapter !== null && chapter !== null && step.chapter > chapter
    const finished = passed ? step.chapter! - 1 : step.end && !ended ? chapter ?? -1 : -1
    const wasEntered = entered
    if (step.chapter !== null) chapter = step.chapter
    if (passed) entered = true
    if (step.end) ended = true
    const due = rules.mode === 'capitulo' && finished >= 0 && !rules.handled(finished)
    if (shownAt !== null) {
      // Com o cartão na tela não nasce outro; o capítulo que acaba nesse meio-tempo espera o próximo.
      const waiting: Outcome = due && calm() ? { short: finished } : {}
      if (furthest - shownAt < IGNORED_AFTER) return waiting
      answered('ignorado')
      return { ...waiting, ignored: true }
    }
    if (rules.mode === 'paginas') return read() >= wait && calm() ? invite({ chapter: chapter ?? -1, kind: 'paginas' }) : {}
    if (!due || !calm()) return {}
    if (read() >= wait) return invite({ chapter: finished, kind: 'capitulo' })
    return wasEntered ? { short: finished } : {}
  }

  /** Resposta ao cartão, ou uma anotação feita sem ele. A contagem recomeça do ponto atual. */
  function answered(how: Answer) {
    shownAt = null
    if (rules.mode === 'paginas') wait = how === 'depois' ? LATER_AFTER : rules.every
    if (last) restart(furthest, last.at)
  }

  return { move, answered }
}

export type NoteReminder = ReturnType<typeof createNoteReminder>
