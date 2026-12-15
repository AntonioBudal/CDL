import './helpers/normalize-eol.mjs'
import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { isValidSemver, parseSemver } from '../src/utils/appVersion.ts'
import { VERSION_HISTORY } from '../src/data/versionHistory.ts'
import { READING_HISTORY } from '../src/data/readingHistory.ts'

const srcDir = path.resolve(process.cwd(), 'src')
const read = (rel) => fs.readFileSync(path.resolve(srcDir, rel), 'utf-8')
const VERSION = fs.readFileSync(path.resolve(process.cwd(), '..', 'VERSION'), 'utf-8').trim()

test('129: fases da leitura em ordem decrescente, números únicos e no máximo uma em andamento', () => {
  const minors = READING_HISTORY.map((e) => parseSemver(e.version).minor)
  assert.deepEqual(minors, [...minors].sort((a, b) => b - a))
  assert.equal(minors.length, new Set(minors).size)
  assert.ok(READING_HISTORY.filter((e) => e.status === 'in_progress').length <= 1)
  for (const entry of READING_HISTORY) {
    assert.ok(isValidSemver(entry.version) && entry.highlights.length > 0, entry.version)
    if (entry.status === 'planned') {
      assert.equal(entry.started, undefined, `${entry.version}: planejada sem início`)
      assert.equal(entry.closed, undefined, `${entry.version}: planejada sem fecho`)
    } else {
      assert.match(entry.started, /^\d{4}-\d{2}-\d{2}$/)
    }
    if (entry.status === 'closed') assert.match(entry.closed, /^\d{4}-\d{2}-\d{2}$/)
    if (entry.steps) assert.equal(entry.status, 'in_progress', `${entry.version}: passos só na fase em andamento`)
  }
})

test('129: nenhuma régua privada (a letra do usuário) nos textos da leitura', () => {
  const texts = READING_HISTORY.flatMap((e) => [e.title, ...e.highlights, ...(e.steps ?? []).map((s) => s.title)])
  for (const text of texts) {
    assert.doesNotMatch(text, /\bautor\b|caderno do usuário|sua letra/i, text)
  }
})

test('129: versão 0.12.1 como atualização depois do fecho do 0.12', () => {
  const entry = VERSION_HISTORY.find((e) => e.roadmap === '0.12')
  assert.equal(entry.status, 'closed')
  const patches = entry.patches ?? []
  assert.ok(patches.length > 0)
  for (const patch of patches) {
    assert.ok(isValidSemver(patch.version) && patch.version.startsWith('0.12.'), patch.version)
    assert.match(patch.date, /^\d{4}-\d{2}-\d{2}$/)
    assert.ok(patch.highlights.length > 0)
  }
  assert.equal(patches.at(-1).version, VERSION, 'o último patch é a versão atual')
})

test('129: a tela mostra as atualizações e a linha do tempo da leitura, sem rota nova', () => {
  const view = read('views/VersionsView.vue')
  assert.match(view, /READING_HISTORY/)
  assert.match(view, /Leitura de manuscritos/)
  assert.match(view, /Atualizações depois do fecho/)
  assert.match(view, /Planejado/)
  const router = read('router/index.ts')
  assert.equal((router.match(/\/sobre\/versoes/g) ?? []).length, 1)
})
