/**
 * Lembretes de anotação no leitor (spec 138): liga a regra do convite, o que fica no navegador, o cartão e a janela de anotação.
 *
 * Sem sessão nada daqui roda, e nenhuma rota com conta é consultada (SC-007).
 */
import { computed, ref, shallowRef, watch, type Ref } from 'vue'
import type { ReadingChapter } from '../utils/readingPosition.ts'
import { titleAt } from '../utils/readingPosition.ts'
import { createNoteReminder, type Answer, type Invite, type NoteReminder, type ReminderMode } from '../utils/noteReminder.ts'
import { useNoteReminders } from './useNoteReminders.ts'
import type { ReaderSettings } from './useReaderSettings.ts'

export interface NoteCard extends Invite { title: string; offerOff: boolean }
/** Para onde vai a anotação. `null`: livro sem capítulos, que usa um capítulo só. */
export type NoteAnchor = string | null
export interface Movement { page: number; unit: number | null; end: boolean; jump?: boolean; at?: number }

interface Options {
  workId: Ref<number | null>
  signedIn: Ref<boolean>
  settings: Ref<ReaderSettings>
  /** `null` enquanto não se sabe; vazia no livro sem capítulos reconhecidos. */
  chapters: Ref<readonly ReadingChapter[] | null>
  /** A posição como a pessoa a vê: "p. 12" ou "31%". */
  label: (page: number) => string
  store?: ReturnType<typeof useNoteReminders>
  now?: () => number
}

const OFFER_OFF_AFTER = 3

export function useReadingNotes({ workId, signedIn, settings, chapters, label, store = useNoteReminders(), now = Date.now }: Options) {
  const card = ref<NoteCard | null>(null)
  const open = ref(false)
  /** Capítulo proposto ao abrir a janela. */
  const target = ref<NoteAnchor>(null)
  const reminder = shallowRef<NoteReminder | null>(null)
  const here = ref<{ page: number; chapter: number | null }>({ page: 1, chapter: null })
  /** Onde a leitura em sequência entrou em cada capítulo. */
  const entries = new Map<number, number>()
  let since = 1
  let invited: Invite | null = null

  const book = computed(() => (workId.value === null ? null : store.find(workId.value)))
  const list = computed(() => chapters.value ?? [])
  const mode = computed<ReminderMode | null>(() => {
    if (!signedIn.value || !book.value || book.value.off || settings.value.reminders === 'desligados' || chapters.value === null) return null
    return settings.value.reminders === 'capitulo' && list.value.length ? 'capitulo' : 'paginas'
  })
  const pending = computed(() => list.value.filter((c) => book.value?.chapters[c.anchor] === 'pendente').map((c) => c.anchor))

  watch([workId, mode, () => settings.value.every, chapters], () => {
    card.value = null
    invited = null
    reminder.value = mode.value === null ? null : createNoteReminder({
      mode: mode.value, every: settings.value.every, handled: (i) => book.value?.chapters[list.value[i]?.anchor ?? ''] !== undefined,
    })
    // A contagem começa de onde a pessoa está.
    reminder.value?.move({ page: here.value.page, chapter: here.value.chapter, end: false, at: now(), jump: true })
  }, { immediate: true, flush: 'sync' })

  const chapterAt = (unit: number | null) => (unit === null || !list.value.length ? null : titleAt(list.value, unit))

  function setPending(index: number) {
    const anchor = list.value[index]?.anchor
    if (anchor && workId.value !== null && !book.value?.chapters[anchor]) store.mark(workId.value, anchor, 'pendente')
  }

  function track(step: Movement) {
    const found = chapterAt(step.unit)
    const chapter = found ?? here.value.chapter
    if (step.jump) {
      since = step.page
      entries.clear()
    }
    if (chapter !== null && !entries.has(chapter)) entries.set(chapter, step.page)
    here.value = { page: step.page, chapter }
    if (!reminder.value || open.value) return
    const out = reminder.value.move({ page: step.page, chapter: found, end: step.end, at: step.at ?? now(), jump: step.jump })
    if (out.ignored) refused('ignorado', false)
    if (out.short !== undefined) setPending(out.short)
    if (out.invite) {
      invited = out.invite
      card.value = {
        ...out.invite, title: out.invite.kind === 'capitulo' ? list.value[out.invite.chapter]!.title : '',
        offerOff: (book.value?.refused ?? 0) >= OFFER_OFF_AFTER,
      }
    }
  }

  /** O convite acabou sem anotação. */
  function refused(how: Exclude<Answer, 'anotou'>, tell = true) {
    const what = invited
    card.value = null
    invited = null
    if (!what || workId.value === null) return
    store.refuse(workId.value)
    const anchor = list.value[what.chapter]?.anchor
    if (what.kind === 'capitulo' && anchor) store.mark(workId.value, anchor, how === 'pulou' ? 'pulado' : 'pendente')
    if (tell) reminder.value?.answered(how)
  }

  /** Capítulo em leitura; antes do primeiro, o primeiro. */
  const current = (): NoteAnchor => list.value[Math.max(0, here.value.chapter ?? 0)]?.anchor ?? null

  function annotate() {
    target.value = invited ? list.value[Math.max(0, invited.chapter)]?.anchor ?? null : current()
    card.value = null
    open.value = true
  }

  function close() {
    open.value = false
    if (invited) refused('depois') // fechou sem salvar: fica para depois
  }

  function saved(anchor: NoteAnchor) {
    open.value = false
    invited = null
    since = here.value.page
    if (workId.value === null) return
    store.noted(workId.value)
    if (anchor) store.mark(workId.value, anchor, 'anotado')
    reminder.value?.answered('anotou')
  }

  function turnOff() {
    card.value = null
    invited = null
    if (workId.value !== null) store.setOff(workId.value, true)
  }

  /** Páginas lidas do capítulo, como localização do estudo. Vazia quando a pessoa não o leu agora. */
  function location(anchor: NoteAnchor): string {
    const index = list.value.findIndex((c) => c.anchor === anchor)
    const now = here.value
    let from = since
    let to = now.page
    if (index >= 0) {
      const entered = entries.get(index)
      if (entered === undefined) return ''
      from = entered
      const next = [...entries].filter(([i]) => i > index).map(([, page]) => page)
      if (next.length) to = Math.max(from, Math.min(...next) - 1)
    }
    return label(from) === label(to) ? label(to) : `${label(from)} a ${label(to)}`
  }

  return {
    card, open, target, mode, pending, track, annotate, close, saved, turnOff, location,
    skip: () => refused('pulou'), later: () => refused('depois'),
    isOff: computed(() => book.value?.off === true),
    turnOn: () => { if (workId.value !== null) store.setOff(workId.value, false) },
  }
}
