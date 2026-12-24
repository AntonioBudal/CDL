import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { createBookFinder } from '../src/utils/bookFinder.ts'
import {
  buildStream, fractionAt, lettersOf, locate, outward, pageLetters, partOfUnit, placeAt, positionOf, probesOf, titleAt,
} from '../src/utils/readingPosition.ts'
import { firstView, isDark, parseSettings, SETTINGS_KEY, useReaderSettings } from '../src/composables/useReaderSettings.ts'
import { parseProgress, createReadingProgress } from '../src/composables/useReadingProgress.ts'

const read = (path) => readFileSync(new URL(`../src/${path}`, import.meta.url), 'utf8')

/** Livro fictício: 3 partes de 40 parágrafos; o PDF tem 24 páginas de 5 parágrafos, com o número no começo ou no fim. */
let seed = 136
const next = () => (seed = (seed * 48271) % 2147483647)
const word = () => Array.from({ length: 5 }, () => 'abcdefghijklmnopqrstuvwxyz'[next() % 26]).join('')
const paragraph = () => Array.from({ length: 16 }, word).join(' ') + '.'
const UNITS = Array.from({ length: 120 }, paragraph)
const lengths = UNITS.map((u) => lettersOf(u).length)
const sum = (to) => lengths.slice(0, to).reduce((a, b) => a + b, 0)
const INDEX = {
  parts: [0, 40, 80].map((unit) => ({ unit, letters: sum(unit) })), units: 120, letters: sum(120),
  toc: [{ title: 'Um', depth: 0, anchor: 't-1', part: 0, unit: 0 }, { title: 'Dois', depth: 0, anchor: 't-2', part: 1, unit: 50 }],
}
const pageOf = (n) => UNITS.slice((n - 1) * 5, n * 5).join('\n').replaceAll('ab', 'a-\nb')
const source = { pages: 24, text: async (n) => (n % 2 ? `${n} ${pageOf(n)}` : `${pageOf(n)} ${n}`) }
const finder = (load = async (part) => String(part)) =>
  createBookFinder(INDEX, load, (html) => UNITS.slice(Number(html) * 40, Number(html) * 40 + 40))

test('136: letras comparáveis entre PDF e texto, em qualquer escrita', () => {
  assert.equal(lettersOf('A ﬁm de con-\ntar: Ação!'), 'afimdecontaração')
  assert.equal(lettersOf('滾滾長江，東逝水。'), '滾滾長江東逝水')
  assert.equal(pageLetters('12 Texto da página', 12), 'textodapágina')
  assert.equal(pageLetters('Texto da página 12', 12), 'textodapágina')
  assert.equal(pageLetters('Texto da página 12', 7), 'textodapágina12')
})

test('136: amostra achada na ocorrência mais perto, também quando só a continuação está ali', () => {
  const text = 'a'.repeat(50) + 'trechorepetidonolivro' + 'b'.repeat(200) + 'trechorepetidonolivro' + 'c'.repeat(20)
  const probe = [{ text: 'trechorepetidonolivro', at: 0 }]
  assert.equal(locate(text, probe, 0), 50)
  assert.equal(locate(text, probe, 260), 271)
  assert.equal(locate(text, [{ text: 'nadaaqui', at: 0 }], 0), null)
  assert.equal(locate('continuacaodotrecho', [{ text: 'continuacao', at: 24 }], 0), -24)
  assert.deepEqual(probesOf('curto'), [])
})

test('136: posição por trecho e fração, também dentro de um parágrafo enorme', () => {
  const stream = buildStream(10, ['aaaa', '', 'b'.repeat(1000)])
  assert.deepEqual(placeAt(stream, 504), { unit: 12, offset: 0.5 })
  assert.equal(positionOf(stream, { unit: 12, offset: 0.5 }), 504)
  assert.equal(partOfUnit(INDEX, 0), 0)
  assert.equal(partOfUnit(INDEX, 79), 1)
  assert.equal(partOfUnit(INDEX, 119), 2)
  assert.equal(fractionAt(INDEX, { unit: 0, offset: 0 }), 0)
  assert.ok(Math.abs(fractionAt(INDEX, { unit: 60, offset: 0 }) - 0.5) < 0.03)
  assert.equal(titleAt(INDEX.toc, 49), 0)
  assert.equal(titleAt(INDEX.toc, 50), 1)
  assert.deepEqual(outward(1, 4, 9), [1, 2, 0, 3])
})

test('136: trocar de modo cai no mesmo trecho em todas as páginas e em todos os parágrafos', async () => {
  const known = finder()
  for (let page = 1; page <= 24; page += 1) assert.deepEqual(await known.placeOfPage(source, page), { unit: (page - 1) * 5, offset: 0 }, `página ${page}`)
  for (let unit = 0; unit < 120; unit += 1) assert.equal(await known.pageOfPlace(source, { unit, offset: 0 }), Math.floor(unit / 5) + 1, `trecho ${unit}`)
})

test('136: página sem correspondência volta ao começo do capítulo; página só com figura usa a seguinte', async () => {
  const strange = { pages: 24, text: async () => '1234567890'.repeat(30) }
  assert.deepEqual(await finder().placeOfPage(strange, 18), { unit: 50, offset: 0 })
  assert.equal(await finder().pageOfPlace(strange, { unit: 70, offset: 0 }), null)
  const picture = { pages: 24, text: async (n) => (n === 9 ? '9' : source.text(n)) }
  assert.deepEqual(await finder().placeOfPage(picture, 9), { unit: 45, offset: 0 })
})

test('136: parte é baixada uma vez só, e de novo depois de uma falha', async () => {
  let calls = 0
  const known = finder(async (part) => { calls += 1; if (calls === 1) throw new Error('sem rede'); return String(part) })
  await assert.rejects(known.part(1))
  await Promise.all([known.part(1), known.part(1), known.stream(1)])
  assert.equal(calls, 2)
})

test('136: primeira abertura e última escolha', () => {
  assert.equal(firstView(null, null, true, true), 'texto')
  assert.equal(firstView(null, null, false, true), 'pdf')
  assert.equal(firstView(null, 'pdf', true, true), 'pdf')
  assert.equal(firstView('texto', 'pdf', false, true), 'texto')
  assert.equal(firstView('texto', 'texto', true, false), 'pdf')
})

test('136: ajustes do texto toleram conteúdo adulterado e ficam só no navegador', () => {
  const dark = parseSettings(null, { touch: false, dark: true })
  assert.equal(dark.paper, 'escuro')
  assert.equal(dark.view, null)
  const odd = parseSettings('{"v":1,"letra":900,"fonte":"x","linhas":4,"coluna":"larga","papel":"sepia","leitor":"outro"}', { touch: true, dark: false })
  assert.deepEqual([odd.letter, odd.font, odd.spacing, odd.column, odd.paper, odd.view], [32, 'serifa', 'normal', 'larga', 'sepia', null])
  const data = new Map()
  const store = { getItem: (k) => data.get(k) ?? null, setItem: (k, v) => void data.set(k, v) }
  const device = { touch: true, dark: false }
  useReaderSettings(store, device).update({ letter: 24, paper: 'sepia', view: 'texto' })
  assert.deepEqual([...data.keys()], [SETTINGS_KEY])
  const again = useReaderSettings(store, device).settings.value
  assert.deepEqual([again.letter, again.paper, again.view, again.crop], [24, 'sepia', 'texto', true])
})

test('136: fundo inicial segue o tema do site, até a pessoa escolher', () => {
  assert.equal(isDark(['rgba(0, 0, 0, 0)', 'rgb(245, 245, 245)']), false) // fundo do body transparente não é preto
  assert.equal(isDark(['rgba(0, 0, 0, 0)', 'rgb(18, 18, 20)']), true)
  assert.equal(isDark([]), false)
  const data = new Map()
  const store = { getItem: (k) => data.get(k) ?? null, setItem: (k, v) => void data.set(k, v) }
  const paper = (dark) => useReaderSettings(store, { touch: false, dark }).settings.value.paper
  useReaderSettings(store, { touch: false, dark: true }).update({ letter: 22 })
  assert.deepEqual([paper(true), paper(false)], ['escuro', 'claro'])
  useReaderSettings(store, { touch: false, dark: false }).update({ paper: 'sepia' })
  useReaderSettings(store, { touch: false, dark: true }).update({ letter: 20 })
  assert.deepEqual([paper(true), paper(false)], ['sepia', 'sepia'])
})

test('136: progresso antigo continua valendo; trecho e marcadores do texto são guardados e conferidos', () => {
  const old = { id: 1, slug: '1-livro-de-teste', title: 'Livro de Teste', page: 5, pages: 10, zoom: 0, marks: [5], at: 1 }
  assert.deepEqual(parseProgress(JSON.stringify({ v: 1, books: [old] })), [old])
  const [odd] = parseProgress(JSON.stringify({ v: 1, books: [{ ...old, text: { unit: -4, offset: 0 }, textMarks: [{ unit: 3 }, { unit: 9, label: 'x' }, 'lixo'] }] }))
  assert.equal(odd.text, undefined)
  assert.deepEqual(odd.textMarks, [{ unit: 9, label: 'x' }])

  const data = new Map()
  const store = { getItem: (k) => data.get(k) ?? null, setItem: (k, v) => void data.set(k, v), removeItem: (k) => void data.delete(k) }
  const progress = createReadingProgress(store, () => 7)
  const base = { id: 1, slug: '1-livro-de-teste', title: 'Livro de Teste', page: 5, pages: 10, zoom: 0 }
  progress.save({ ...base, text: { unit: 12, offset: 0.25 } })
  progress.toggleMark(1, 5)
  progress.toggleTextMark(1, { unit: 12, label: 'Um, 10%' }, 20)
  progress.save({ ...base, text: { unit: 30, offset: 0 } })
  let book = createReadingProgress(store).books.value[0]
  assert.deepEqual([book.text, book.marks, book.textMarks], [{ unit: 30, offset: 0 }, [5], [{ unit: 12, label: 'Um, 10%' }]])
  progress.save(base) // voltou a ler no PDF: o trecho antigo não vale mais, os marcadores ficam
  progress.toggleTextMark(1, { unit: 10, label: 'y' }, 15) // o marcador 12 está na tela: sai
  book = createReadingProgress(store).books.value[0]
  assert.deepEqual([book.text, book.marks, book.textMarks], [undefined, [5], undefined])
})

test('136: o texto do livro só entra pela rota do servidor e as ligações não saem da página', () => {
  const view = read('components/public-library/BookText.vue')
  assert.equal(view.match(/v-html/g).length, 2) // a marca do eslint e o uso
  assert.match(view, /event\.preventDefault\(\)/)
  assert.doesNotMatch(view, /window\.open|location\.href|innerHTML/)
  assert.match(read('api/publicLibrary.ts'), /\/biblioteca\/obras\/\$\{id\}\/texto/)
  const reader = read('views/library/LibraryReaderView.vue')
  assert.match(reader, /rightsSentence\(work\.rights\)/)
  assert.doesNotMatch(reader + view, /document\.cookie/)
})
