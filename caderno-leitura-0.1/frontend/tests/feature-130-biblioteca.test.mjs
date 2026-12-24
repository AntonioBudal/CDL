import './helpers/normalize-eol.mjs'
import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import {
  apiQuery, clearFilters, countFilters, readFilters, toggleFilter, treeRows, writeFilters,
} from '../src/utils/libraryFilters.ts'
import { fileSize, lifeYears, workIdFromSlug } from '../src/utils/libraryFormat.ts'
import { normalizeText, parseYear, splitNames, workToInput } from '../src/utils/libraryAdmin.ts'
import { createReadingProgress, MAX_BOOKS, parseProgress, PROGRESS_KEY } from '../src/composables/useReadingProgress.ts'
import { detailMessage } from '../src/services/api.ts'
import { resolveNavigation } from '../src/router/guard.ts'

const read = (rel) => fs.readFileSync(path.resolve(process.cwd(), 'src', rel), 'utf-8')

test('130: filtros vão e voltam pelo endereço sem perda', () => {
  const query = { q: 'casa verde', tema: 'genealogia,heraldica', lugar: 'portugal', autor: '12', ordem: 'titulo', pagina: '3' }
  assert.deepEqual(writeFilters(readFilters(query)), query)
  assert.deepEqual(writeFilters(readFilters({})), {})
})

test('130: endereço adulterado não quebra a busca', () => {
  const f = readFilters({ q: ['a', 'b'], tema: '<script>,ok,ok,"x', ordem: 'constructor', pagina: '-4', lingua: null })
  assert.deepEqual([f.q, f.tema, f.ordem, f.pagina, f.lingua], ['a', ['ok'], 'relevancia', 1, []])
  assert.equal(readFilters({ pagina: '999999' }).pagina, 2000)
})

test('130: marcar filho desmarca o pai, e o contrário', () => {
  const parents = { europa: null, portugal: 'europa', lisboa: 'portugal', asia: null }
  let f = readFilters({ lugar: 'europa,asia', pagina: '4' })
  f = toggleFilter(f, 'lugar', 'lisboa', parents)
  assert.deepEqual([f.lugar, f.pagina], [['asia', 'lisboa'], 1])
  assert.deepEqual(toggleFilter(f, 'lugar', 'europa', parents).lugar, ['asia', 'europa'])
  assert.deepEqual(toggleFilter(f, 'lugar', 'asia', parents).lugar, ['lisboa'])
  assert.deepEqual(toggleFilter(f, 'lugar', 'a', { a: 'b', b: 'a' }).lugar, ['asia', 'lisboa', 'a']) // ciclo não trava
  assert.equal(countFilters(clearFilters(f)), 0)
})

test('130: página de tema soma temas; página de categoria estreita na subcategoria', () => {
  const tema = readFilters({ tema: 'heraldica' })
  assert.equal(new URLSearchParams(apiQuery(tema, { key: 'tema', value: 'genealogia' })).get('tema'), 'genealogia,heraldica')
  const area = readFilters({ categoria: 'arqueologia' })
  assert.equal(new URLSearchParams(apiQuery(area, { key: 'categoria', value: 'historia' })).get('categoria'), 'arqueologia')
  assert.equal(apiQuery(readFilters({}), { key: 'categoria', value: 'historia' }), 'categoria=historia')
})

test('130: árvore abre o ramo do que está marcado', () => {
  const o = (value, parent = null) => ({ value, label: value, count: 1, parent })
  const options = [o('europa'), o('portugal', 'europa'), o('lisboa', 'portugal'), o('asia'), o('orfao', 'sumiu')]
  assert.deepEqual(treeRows(options, [], new Set()).map((r) => r.value), ['europa', 'asia', 'orfao'])
  assert.deepEqual(treeRows(options, ['lisboa'], new Set()).map((r) => [r.value, r.depth]),
    [['europa', 0], ['portugal', 1], ['lisboa', 2], ['asia', 0], ['orfao', 0]])
  assert.deepEqual(treeRows(options, [], new Set(['europa'])).map((r) => r.value), ['europa', 'portugal', 'asia', 'orfao'])
})

function memory(initial = {}) {
  const data = new Map(Object.entries(initial))
  return { data, getItem: (k) => data.get(k) ?? null, setItem: (k, v) => void data.set(k, v), removeItem: (k) => void data.delete(k) }
}
const book = (id, page = 5) => ({ id, slug: `${id}-livro`, title: `Livro ${id}`, page, pages: 100, zoom: 0 })

test('130: progresso guarda página, zoom e marcadores, e limita a 50 livros', () => {
  const storage = memory()
  let clock = 0
  const progress = createReadingProgress(storage, () => (clock += 1))
  progress.save(book(1, 40))
  progress.toggleMark(1, 12)
  progress.toggleMark(1, 3)
  progress.toggleMark(1, 12)
  progress.save({ ...book(1, 41), zoom: 1.2 })
  assert.deepEqual(createReadingProgress(storage).find(1), { ...book(1, 41), zoom: 1.2, marks: [3], at: 5 })
  for (let id = 2; id <= MAX_BOOKS + 5; id += 1) progress.save(book(id))
  assert.equal(progress.books.value.length, MAX_BOOKS)
  assert.equal(progress.find(1), undefined)
  progress.clear()
  assert.equal(storage.data.size, 0)
})

test('130: duas abas não apagam o progresso uma da outra', () => {
  const storage = memory()
  const a = createReadingProgress(storage)
  const b = createReadingProgress(storage)
  a.save(book(1))
  b.save(book(2))
  assert.deepEqual(createReadingProgress(storage).books.value.map((x) => x.id).sort(), [1, 2])
})

test('130: sem armazenamento a leitura continua, só não é lembrada', () => {
  const blocked = { getItem() { throw new Error('bloqueado') }, setItem() { throw new Error('bloqueado') }, removeItem() { throw new Error('bloqueado') } }
  for (const storage of [null, blocked]) {
    const progress = createReadingProgress(storage)
    progress.save(book(1, 7))
    progress.save(book(1, 8))
    progress.toggleMark(1, 8)
    assert.equal(progress.persistent.value, false)
    assert.deepEqual([progress.find(1).page, progress.find(1).marks], [8, [8]])
    progress.clear()
  }
})

test('130: conteúdo estranho no armazenamento é ignorado', () => {
  for (const raw of ['', '{', '[]', 'null', '{"v":9,"books":[]}', '{"v":1,"books":{}}']) assert.deepEqual(parseProgress(raw), [])
  const books = [null, { ...book(1), slug: '//mal.test/x' }, { ...book(2), page: -1 }, { ...book(3), page: 900, zoom: 99, marks: ['a', 2, 2] }]
  const [only, ...rest] = parseProgress(JSON.stringify({ v: 1, books }))
  assert.deepEqual([only.id, only.page, only.zoom, only.marks, rest.length], [3, 100, 0, [2], 0])
  assert.equal(PROGRESS_KEY, 'leitorum_biblioteca')
})

test('130: formatos', () => {
  assert.equal(workIdFromSlug('12-dom-casmurro'), 12)
  assert.equal(workIdFromSlug('x-12'), null)
  assert.equal(lifeYears(1839, 1908), '1839–1908')
  assert.equal(lifeYears(-70, -19), '70 a.C.–19 a.C.')
  assert.equal(lifeYears(null, null), '')
  assert.match(fileSize(1_390_000), /^1,4 MB$/)
  assert.deepEqual([parseYear(''), parseYear('-19'), parseYear('1.5')], [null, -19, null])
  assert.deepEqual(splitNames(' a; b ;;a\nc'), ['a', 'b', 'c'])
  assert.equal(normalizeText('  Árvore  GENEALÓGICA '), 'arvore genealogica')
})

test('130: a edição só envia os campos da ficha', () => {
  const input = workToInput({
    id: 1, status: 'publicada', title: 'T', subtitle: '', original_title: '', language: 'pt', year: null, description: '', group_key: '',
    license_code: '', license_url: '', source_name: '', source_url: '', people: [], terms: [{ id: 7 }], rights: {},
  })
  assert.deepEqual(input.term_ids, [7])
  assert.ok(!('status' in input) && !('id' in input) && !('rights' in input))
})

test('130: erro com motivos aparece inteiro', () => {
  assert.equal(detailMessage({ detail: { message: 'Falhou.', reasons: ['Falta o PDF.', 3] } }, 422), 'Falhou. Falta o PDF.')
})

test('130: toda rota pública da biblioteca abre sem conta; a administração não', () => {
  const router = read('router/index.ts')
  const routes = [...router.matchAll(/path: '(\/biblioteca[^']*)'.*$/gm)]
  assert.equal(routes.length, 6)
  for (const [line, route] of routes) {
    assert.match(line, /public: true/, route)
    const base = { path: route, fullPath: route, isPublicMeta: true, requiresAdmin: false, isAdmin: false, ownerSetupRequired: false, homePreference: null }
    assert.equal(resolveNavigation({ ...base, isAuthenticated: false }), null)
  }
  assert.match(router, /'\/admin\/biblioteca'.*requiresAdmin: true/)
})

test('130: progresso não usa cookie nem é enviado; leitor sem WebAssembly e com arquivos do próprio site', () => {
  assert.doesNotMatch(read('composables/useReadingProgress.ts'), /document\.cookie|fetch\(|request/)
  const pages = read('components/public-library/PdfPages.vue') + read('utils/pdfSource.ts')
  assert.match(pages, /useWasm: false/)
  assert.match(pages, /enableXfa: false/)
  assert.match(pages, /disableAutoFetch: true/)
  assert.doesNotMatch(pages, /https?:\/\//)
  for (const file of ['LibraryView', 'LibraryTermView', 'LibraryWorkView', 'LibraryReaderView', 'LibraryAboutView']) {
    assert.doesNotMatch(read(`views/library/${file}.vue`), /v-html|\/login|\/registro/, file)
  }
})

test('130: filtros no endereço não recriam a tela, e o menu só mostra a biblioteca ligada', () => {
  assert.match(read('App.vue'), /route\.meta\.filtersInQuery \? route\.path : route\.fullPath/)
  for (const file of ['components/layout/GlobalHeader.vue', 'components/navigation/MobileMoreMenu.vue', 'components/landing/LibrarySection.vue', 'App.vue']) {
    assert.match(read(file), /v-if="(libraryEnabled|enabled)"/, file)
  }
  assert.match(read('App.vue'), /libraryMissing \? NotFoundView : Component/, 'desligada, o endereço direto mostra Página não encontrada')
})
