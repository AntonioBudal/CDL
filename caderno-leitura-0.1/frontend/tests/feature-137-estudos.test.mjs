import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { libraryStudyApi } from '../src/api/publicLibrary.ts'

const read = (path) => readFileSync(new URL(`../src/${path}`, import.meta.url), 'utf8')

test('137: o navegador manda só o número do livro', async (t) => {
  const calls = []
  t.mock.method(globalThis, 'fetch', async (url, options = {}) => {
    calls.push([String(url), options.method ?? 'GET', options.body])
    return new Response('{"book_id":7,"created":true,"cover_copied":true}', { headers: { 'content-type': 'application/json' } })
  })
  assert.equal((await libraryStudyApi.find(12)).book_id, 7)
  assert.equal((await libraryStudyApi.take(12)).book_id, 7)
  assert.deepEqual(calls, [['/api/books/from-library/12', 'GET', undefined], ['/api/books/from-library/12', 'POST', undefined]])
})

test('137: sem sessão o botão não aparece nem consulta o servidor; ler e baixar não dependem dele', () => {
  const button = read('components/public-library/StudyThisBook.vue')
  assert.match(button, /if \(!signedIn\) return/)
  assert.match(button, /v-if="isAuthenticated && known"/)
  const page = read('views/library/LibraryWorkView.vue')
  assert.doesNotMatch(page, /isAuthenticated|useAuth/)
  assert.ok(page.indexOf('?baixar=1') < page.indexOf('<StudyThisBook'))
})
