import './helpers/normalize-eol.mjs'
import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { groupName, languageRows, weightsTotal } from '../src/utils/libraryCollector.ts'

const read = (rel) => fs.readFileSync(path.resolve(process.cwd(), 'src', rel), 'utf-8')

test('131: andamento por língua na ordem da meta, com as que passaram da conta', () => {
  const rows = languageRows({ pt: 30, en: 25, it: 0, outras: 5 }, { en: 26, ru: 2 })
  assert.deepEqual(rows.map((r) => [r.code, r.done, r.goal]), [['pt', 0, 30], ['en', 26, 25], ['outras', 0, 5], ['ru', 2, 0]])
  assert.equal(groupName('outras'), 'Outras línguas')
  assert.deepEqual(languageRows({}, {}), [])
})

test('131: soma dos pesos ignora campo vazio ou negativo', () => {
  assert.equal(weightsTotal({ pt: 30, en: '', es: -3, fr: Number.NaN }), 30)
  assert.equal(weightsTotal({}), 0)
})

test('131: a página pública explica o robô, a fonte e os limites', () => {
  const page = read('views/library/LibraryAboutView.vue')
  for (const text of ['LeitorumBot', 'Project Gutenberg', '5 segundos', 'não envia nenhum dado', 'não tem ligação']) assert.ok(page.includes(text), text)
})

test('131: nada publica sozinho sem o administrador ligar', () => {
  const panel = read('components/admin/library/CollectorPanel.vue')
  assert.match(panel, /v-model="form\.auto_publish"/)
  assert.match(panel, /Desligado, todo livro novo espera a sua aprovação/)
  assert.match(panel, /id="adcol-pause"[^>]*min="5"/)
})

test('131: conferência abre o PDF pela rota do administrador e permite recusar', () => {
  assert.match(read('api/publicLibrary.ts'), /fileUrl: \(id: number\) => `\/api\$\{ADMIN\}\/obras\/\$\{id\}\/arquivo`/)
  const works = read('components/admin/library/LibraryWorksPanel.vue')
  assert.match(works, /libraryAdminApi\.fileUrl\(current\.id\)/)
  assert.match(works, /'Recusar'/)
})
