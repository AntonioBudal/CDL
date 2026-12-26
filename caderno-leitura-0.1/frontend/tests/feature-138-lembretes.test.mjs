import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import './helpers/normalize-eol.mjs'
import { ref } from 'vue'
import { libraryStudyApi } from '../src/api/publicLibrary.ts'
import { useDigitizeDraft } from '../src/composables/useDigitizeDraft.ts'
import { MAX_REMINDER_BOOKS, parseReminders, REMINDERS_KEY, useNoteReminders } from '../src/composables/useNoteReminders.ts'
import { parseSettings, useReaderSettings } from '../src/composables/useReaderSettings.ts'
import { useReadingNotes } from '../src/composables/useReadingNotes.ts'
import { createNoteReminder } from '../src/utils/noteReminder.ts'
import { clearNoteDrafts, emptySections, readNoteDraft, writeNoteDraft } from '../src/utils/readingNoteDraft.ts'

const read = (path) => readFileSync(new URL(`../src/${path}`, import.meta.url), 'utf8').replaceAll('\r\n', '\n')

// ------------------------------------------------------------------------------------------------ roteiros de leitura (SC-002)

/** Livro fictício: cada capítulo começa numa página. */
const BOOK = { starts: [2, 10, 20, 21, 22, 30], pages: 40 }
const chapterOf = (page) => BOOK.starts.filter((start) => start <= page).length - 1

/** Lê de página em página e devolve o que aconteceu: `[página, tipo, capítulo]`. */
function walk(options = {}) {
  const handled = new Set()
  const reminder = createNoteReminder({ mode: 'capitulo', every: 10, handled: (c) => handled.has(c), ...options })
  const seen = []
  let now = 0
  const at = (page, seconds = 40, jump = false) => {
    now += seconds * 1000
    const out = reminder.move({ page, chapter: options.unknown ? null : chapterOf(page), end: page >= BOOK.pages, at: now, jump })
    if (out.invite) seen.push([page, 'convite', out.invite.chapter])
    if (out.ignored) seen.push([page, 'ignorado'])
    if (out.short !== undefined) { seen.push([page, 'curto', out.short]); handled.add(out.short) }
    return out
  }
  const run = (from, to, seconds, step = 1) => { for (let p = from; p <= to; p += step) at(p, seconds) }
  const answer = (how, chapter) => { reminder.answered(how); if (chapter !== undefined) handled.add(chapter) }
  return { at, run, answer, seen, handled }
}

test('138: leitura seguida convida ao entrar no capítulo seguinte', () => {
  const w = walk()
  w.run(1, 10)
  assert.deepEqual(w.seen, [[10, 'convite', 0]])
})

test('138: o fim do livro convida para o último capítulo', () => {
  const w = walk()
  w.run(31, 40)
  assert.deepEqual(w.seen, [[40, 'convite', 5]])
})

test('138: folhear depressa não convida; voltar a ler com calma, sim', () => {
  const w = walk()
  w.run(1, 25, 2)
  assert.deepEqual(w.seen, [])
  w.run(26, 30)
  assert.deepEqual(w.seen, [[30, 'convite', 4]])
})

test('138: uma pausa longa não paga as páginas que passaram depressa', () => {
  const w = walk()
  w.at(6)
  w.at(7, 3600)
  w.run(8, 10, 1)
  assert.deepEqual(w.seen, [])
})

test('138: saltos não contam, venham de um botão ou de um avanço grande', () => {
  for (const jump of [true, false]) {
    const w = walk()
    w.run(3, 8)
    w.at(20, 60, jump)
    w.at(21, 60)
    assert.deepEqual(w.seen, [], `salto ${jump}`)
  }
  const w = walk()
  w.run(3, 8)
  w.at(9, 40, true) // sumário, mesmo para a página vizinha
  w.at(10)
  assert.deepEqual(w.seen, [])
})

test('138: capítulos curtos esperam o próximo convite', () => {
  const w = walk()
  w.run(12, 20)
  assert.deepEqual(w.seen, [[20, 'convite', 1]])
  w.answer('pulou', 1)
  w.run(21, 30)
  assert.deepEqual(w.seen.slice(1), [[21, 'curto', 2], [22, 'curto', 3], [30, 'convite', 4]])
})

test('138: sem resposta, o cartão sai depois de duas páginas', () => {
  const w = walk()
  w.run(4, 14)
  assert.deepEqual(w.seen, [[10, 'convite', 0], [12, 'ignorado']])
})

test('138: voltar para reler não conta de novo, e capítulo respondido não volta', () => {
  const w = walk()
  w.run(5, 9)
  for (const page of [8, 7, 8, 9]) w.at(page)
  w.at(10)
  assert.deepEqual(w.seen, [[10, 'convite', 0]])
  w.answer('pulou', 0)
  for (const page of [9, 8, 9, 10, 11, 12, 13]) w.at(page)
  assert.equal(w.seen.length, 1)
})

test('138: por páginas, Pular recomeça a contagem e Depois convida em três', () => {
  const w = walk({ mode: 'paginas', every: 5 })
  w.run(1, 6)
  assert.deepEqual(w.seen, [[6, 'convite', 0]])
  w.answer('pulou')
  w.run(7, 11)
  assert.deepEqual(w.seen.at(-1), [11, 'convite', 1])
  w.answer('depois')
  w.run(12, 14)
  assert.deepEqual(w.seen.at(-1), [14, 'convite', 1])
  w.run(15, 16)
  assert.deepEqual(w.seen.at(-1), [16, 'ignorado'])
  w.run(17, 21)
  assert.deepEqual(w.seen.at(-1), [21, 'convite', 3])
})

test('138: livro sem capítulos conhecidos ainda convida por páginas', () => {
  const w = walk({ mode: 'paginas', every: 5, unknown: true })
  w.run(1, 6)
  assert.deepEqual(w.seen, [[6, 'convite', -1]])
})

test('138: no modo Texto, telas menores do que uma página dão o mesmo resultado', () => {
  const calm = walk()
  calm.run(5, 10.2, 12, 0.3)
  assert.deepEqual(calm.seen.map((s) => s.slice(1)), [['convite', 0]])
  const fast = walk()
  fast.run(5, 10.2, 1, 0.3)
  assert.deepEqual(fast.seen, [])
})

test('138: duas páginas lado a lado contam as duas', () => {
  const w = walk()
  w.run(4, 10, 60, 2)
  assert.deepEqual(w.seen, [[10, 'convite', 0]])
})

// ------------------------------------------------------------------------------------------------ o que fica no navegador (FR-002, FR-005)

function memoryStorage() {
  const data = new Map()
  return {
    data, get length() { return data.size }, key: (i) => [...data.keys()][i] ?? null,
    getItem: (k) => data.get(k) ?? null, setItem: (k, v) => void data.set(k, String(v)), removeItem: (k) => void data.delete(k),
  }
}
const blocked = { getItem() { throw new Error('bloqueado') }, setItem() { throw new Error('bloqueado') }, removeItem() { throw new Error('bloqueado') } }

test('138: lembretes nascem desligados, com 10 páginas, e a escolha é guardada', () => {
  const device = { touch: false, dark: false }
  const clean = parseSettings(null, device)
  assert.deepEqual([clean.reminders, clean.every], ['desligados', 10])
  const odd = parseSettings('{"v":1,"lembretes":"sempre","cada":7}', device)
  assert.deepEqual([odd.reminders, odd.every], ['desligados', 10])
  const store = memoryStorage()
  useReaderSettings(store, device).update({ reminders: 'paginas', every: 20 })
  const again = useReaderSettings(store, device).settings.value
  assert.deepEqual([again.reminders, again.every], ['paginas', 20])
})

test('138: pendências por livro, no limite de 50, e capítulo anotado continua anotado', () => {
  const store = memoryStorage()
  let now = 0
  const notes = useNoteReminders(store, () => (now += 1))
  notes.mark(1, 't-a', 'pendente')
  notes.mark(1, 't-a', 'anotado')
  notes.mark(1, 't-a', 'pulado')
  notes.setOff(1, true)
  const again = useNoteReminders(store).find(1)
  assert.deepEqual([again.chapters, again.off], [{ 't-a': 'anotado' }, true])
  for (let id = 2; id <= MAX_REMINDER_BOOKS + 1; id += 1) notes.refuse(id)
  assert.equal(parseReminders(store.data.get(REMINDERS_KEY)).length, MAX_REMINDER_BOOKS)
  assert.equal(notes.find(1).off, false)
  assert.deepEqual(parseReminders('{"v":1,"books":[{"id":"x"},null,{"id":3,"chapters":{"t-a":"lixo"},"refused":-2}]}'), [{ id: 3, off: false, chapters: {}, refused: 0, at: 0 }])
  assert.deepEqual(parseReminders('{lixo'), [])
})

test('138: sem armazenamento, os lembretes valem até fechar a página', () => {
  const notes = useNoteReminders(blocked)
  notes.mark(1, 't-a', 'pulado')
  notes.mark(1, 't-b', 'pendente')
  assert.deepEqual(notes.find(1).chapters, { 't-a': 'pulado', 't-b': 'pendente' })
})

test('138: o rascunho fica na aba, é de quem escreveu e some ao salvar ou sair', () => {
  const store = memoryStorage()
  const draft = { user: 'ana', work: 7, anchor: 't-a', path: 'texto', thought: 'Ideia de teste', sections: { ...emptySections(), summary: 'Resumo' } }
  writeNoteDraft(draft, store)
  assert.deepEqual(readNoteDraft('ana', 7, store), draft)
  assert.equal(readNoteDraft('beto', 7, store).thought, '')
  writeNoteDraft({ ...draft, thought: ' ', sections: emptySections() }, store)
  assert.equal(store.data.size, 0)
  writeNoteDraft(draft, store)
  store.setItem('outra', '1')
  clearNoteDrafts(undefined, store)
  assert.deepEqual([...store.data.keys()], ['outra'])
  assert.equal(readNoteDraft('ana', 7, store).thought, '')
  writeNoteDraft(draft, blocked)
  assert.equal(readNoteDraft('ana', 7, blocked).thought, 'Ideia de teste')
  clearNoteDrafts(undefined, null)
  assert.match(read('stores/auth.ts'), /finally \{\n      clearNoteDrafts\(\)/)
})

// ------------------------------------------------------------------------------------------------ cartão, destino e localização

const CHAPTERS = [2, 10, 20, 30].map((unit, i) => ({ title: `Capítulo ${i + 1}`, anchor: `t-c${i + 1}`, part: 0, unit }))

function reader(options = {}) {
  let now = 0
  const signedIn = ref(options.signedIn ?? true)
  const settings = ref({ ...parseSettings(null, { touch: false, dark: false }), reminders: options.reminders ?? 'capitulo', every: 5 })
  const chapters = ref(options.chapters ?? CHAPTERS)
  const store = useNoteReminders(memoryStorage())
  const notes = useReadingNotes({ workId: ref(7), signedIn, settings, chapters, label: (p) => `p. ${p}`, store, now: () => now })
  const go = (from, to) => { for (let page = from; page <= to; page += 1) { now += 40_000; notes.track({ page, unit: page, end: page >= 40, jump: page === from && from !== options.follow }) } }
  return { notes, store, settings, signedIn, go, next: (from, to) => { options.follow = from; go(from, to) } }
}

test('138: do convite à anotação salva, com destino e páginas certos', () => {
  const r = reader()
  r.go(3, 10)
  assert.deepEqual([r.notes.card.value.title, r.notes.card.value.offerOff], ['Capítulo 1', false])
  r.notes.annotate()
  assert.deepEqual([r.notes.open.value, r.notes.card.value, r.notes.target.value, r.notes.location('t-c1')], [true, null, 't-c1', 'p. 3 a p. 9'])
  assert.equal(r.notes.location('t-c4'), '')
  r.notes.saved('t-c1')
  assert.deepEqual([r.notes.open.value, r.store.find(7).chapters], [false, { 't-c1': 'anotado' }])
})

test('138: fechar a janela sem salvar deixa o capítulo pendente; Pular, não', () => {
  const r = reader()
  r.go(3, 10)
  r.notes.annotate()
  r.notes.close()
  assert.deepEqual(r.notes.pending.value, ['t-c1'])
  r.next(11, 20)
  assert.equal(r.notes.card.value.title, 'Capítulo 2')
  r.notes.skip()
  assert.deepEqual([r.notes.pending.value, r.store.find(7).chapters['t-c2']], [['t-c1'], 'pulado'])
})

test('138: depois de três convites sem anotação, o cartão oferece desligar neste livro', () => {
  const r = reader({ reminders: 'paginas' })
  r.go(1, 6)
  for (const [from, to] of [[7, 11], [12, 16], [17, 21]]) {
    assert.equal(r.notes.card.value.offerOff, false)
    r.notes.skip()
    r.next(from, to)
  }
  assert.equal(r.notes.card.value.offerOff, true)
  r.notes.turnOff()
  assert.deepEqual([r.notes.card.value, r.notes.isOff.value, r.notes.mode.value], [null, true, null])
  r.next(22, 40)
  assert.equal(r.notes.card.value, null)
  r.notes.turnOn()
  assert.equal(r.notes.mode.value, 'paginas')
})

test('138: sem capítulos vale a opção por páginas, e a anotação vai para um só', () => {
  const r = reader({ chapters: [] })
  assert.equal(r.notes.mode.value, 'paginas')
  r.go(1, 6)
  r.notes.annotate()
  assert.deepEqual([r.notes.target.value, r.notes.location(null)], [null, 'p. 1 a p. 6'])
})

test('138: sem sessão não há convite, e quem sai no meio deixa de receber', () => {
  const r = reader({ signedIn: false })
  r.go(3, 25)
  assert.deepEqual([r.notes.mode.value, r.notes.card.value], [null, null])
  const other = reader()
  other.go(3, 10)
  other.signedIn.value = false
  assert.equal(other.notes.card.value, null)
})

test('138: "Anotar agora" vale com os lembretes desligados', () => {
  const r = reader({ reminders: 'desligados' })
  r.go(12, 14)
  r.notes.annotate()
  assert.deepEqual([r.notes.target.value, r.notes.location('t-c2')], ['t-c2', 'p. 12 a p. 14'])
  r.notes.close()
  assert.deepEqual(r.notes.pending.value, [])
})

// ------------------------------------------------------------------------------------------------ servidor e telas (FR-004, FR-007, FR-010, SC-007)

test('138: o navegador manda só o número do livro e a posição do capítulo', async (t) => {
  const calls = []
  t.mock.method(globalThis, 'fetch', async (url, options = {}) => {
    calls.push([String(url), options.method, options.body])
    return new Response('{"book_id":7,"chapter_id":9}', { headers: { 'content-type': 'application/json' } })
  })
  assert.deepEqual(await libraryStudyApi.chapter(12, 't-c1'), { book_id: 7, chapter_id: 9 })
  await libraryStudyApi.chapter(12, null)
  assert.deepEqual(calls, [
    ['/api/books/from-library/12/chapters', 'POST', '{"anchor":"t-c1"}'], ['/api/books/from-library/12/chapters', 'POST', '{"anchor":null}']])
})

test('138: sem sessão, o leitor não monta nada de anotação', () => {
  const page = read('views/library/LibraryReaderView.vue')
  assert.match(page, /<ReadingNote\s+v-if="isAuthenticated && work"/)
  assert.match(page, /<button v-if="isAuthenticated"[^>]*@click="openNote"/)
  assert.doesNotMatch(page, /libraryStudyApi|createStudy|createInboxCapture/)
  assert.match(read('components/public-library/ReaderDisplay.vue'), /<fieldset v-if="signedIn"[^>]*>\s*<legend>Lembretes de anotação/)
})

test('138: o cartão fica no fluxo do leitor, é anunciado e não pega o foco', () => {
  const page = read('views/library/LibraryReaderView.vue')
  assert.match(page, /<div aria-live="polite">\s*<NoteInvite/)
  const card = read('components/public-library/NoteInvite.vue')
  assert.doesNotMatch(card, /position: (fixed|absolute)|focus\(|autofocus/)
  for (const label of ['Anotar', 'Depois', 'Pular', 'Desligar neste livro']) assert.ok(card.includes(`>${label}</button>`), label)
})

const PREVIEW = { text: 'Texto de teste', lines: [], low_confidence_count: 0, warnings: [], engine: {}, elapsed_ms: 1 }

test('138: digitalizar com o destino do leitor cria livro e capítulo só ao salvar', async () => {
  const calls = []
  let fail = true
  const draft = useDigitizeDraft({
    status: async () => ({ available: true, reason: null }), preview: async () => PREVIEW,
    readerDestination: async () => { calls.push('destino'); if (fail) throw new Error('Sem conexão.'); return { book_id: 7, chapter_id: 9 } },
    createStudy: async (payload) => { calls.push(payload.chapter_id); return { id: 1, title: payload.title } },
  }, { createObjectURL: () => 'blob:x', revokeObjectURL() {}, today: () => new Date(2026, 0, 1) })
  await draft.checkStatus()
  draft.state.fromReader = true
  await draft.choose(new File(['x'], 'a.png', { type: 'image/png' }))
  assert.deepEqual([calls, draft.canSave.value], [[], true])
  assert.equal(await draft.save(), null)
  assert.deepEqual([draft.state.phase, draft.state.text, calls], ['review', 'Texto de teste', ['destino']])
  assert.match(draft.state.error.message, /Sem conexão\. O texto continua aqui\./)
  fail = false
  assert.ok(await draft.save())
  assert.deepEqual([calls, draft.state.bookId], [['destino', 'destino', 9], '7'])
})

test('138: voltar ao livro usa o número, e nunca um endereço vindo da URL', () => {
  const page = read('views/DigitizeNotebookView.vue')
  assert.match(page, /const readerWork = workIdFromSlug\(route\.query\.obra/)
  assert.match(page, /`\/biblioteca\/obra\/\$\{readerWork\}\/ler`/)
  const book = read('views/BookView.vue')
  assert.match(book, /v-if="libraryChapter"[^>]*>Ler este capítulo</)
  assert.match(book, /library_work_id \? `\/biblioteca\/obra\/\$\{book\.value\.library_work_id\}\/ler`/)
})
