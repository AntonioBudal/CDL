import './helpers/normalize-eol.mjs'
import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { READING_HISTORY } from '../src/data/readingHistory.ts'

const about = fs.readFileSync(path.resolve(process.cwd(), 'src/views/AboutView.vue'), 'utf-8')

test('140: a tela "Sobre" cita as três bases e o modelo de partida, sem fins comerciais', () => {
  for (const citation of [/Neto, A\. F\. S\..*ICDAR 2024/, /Freitas, C\..*2008/, /Lee, A\. W\. C\..*ICDAR 2021/, /PaddleOCR/]) {
    assert.match(about, citation)
  }
  assert.match(about, /Leitura de manuscritos/)
  assert.match(about, /sem fins comerciais/)
  assert.match(about, /precisa de revisão/)
  assert.doesNotMatch(about.split('<style')[0], /\d+(,\d+)? ?%/, 'sem prometer taxa de acerto')
})

test('140: a Leitura 0.6 traz o leitor novo no site e a meta de 5 % em aberto', () => {
  const entry = READING_HISTORY.find((e) => e.version === '0.6.0')
  assert.equal(entry.status, 'in_progress')
  const text = entry.highlights.join(' ')
  assert.match(text, /No site: .*21,1 % para 7,2 %.*12,5 % para 11,7 %/)
  assert.doesNotMatch(text, /Ainda não está no site/)
  const step = (pattern) => entry.steps.find((s) => pattern.test(s.title))
  assert.equal(step(/Leitor novo no site/).done, true)
  assert.equal(step(/Meta de 5 %/).done, false)
})
