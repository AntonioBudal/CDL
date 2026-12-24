import './helpers/normalize-eol.mjs'
import test from 'node:test'
import assert from 'node:assert/strict'
import {
  AUTO_MAX, baseScale, bookBoxes, contentBox, effectiveMode, FULL, isRtl, layoutPages, rowCount, rowOf, rowPages, samplePages,
  screenStep, tapStep, visibleBox,
} from '../src/utils/readerLayout.ts'
import { parseSettings, SETTINGS_KEY, useReaderSettings } from '../src/composables/useReaderSettings.ts'

const W = 100
const H = 140
/** Página fictícia: fundo e retângulos [x0, y0, x1, y1, cor]. */
function picture(rects, back = 255) {
  const data = new Uint8ClampedArray(W * H * 4).fill(back)
  for (const [x0, y0, x1, y1, tone = 0] of rects) {
    for (let y = y0; y < y1; y += 1) for (let x = x0; x < x1; x += 1) data.fill(tone, (y * W + x) * 4, (y * W + x) * 4 + 3)
  }
  return contentBox(data, W, H)
}
const near = (a, b, slack = 0.021) => assert.ok(Math.abs(a - b) <= slack, `${a} != ${b}`)
const sample = (...boxes) => boxes.map((box, i) => ({ index: i + 1, box }))
const box = (x0, y0, x1, y1) => ({ x0, y0, x1, y1 })
const TOUCH = { touch: true, dark: false }
const MOUSE = { touch: false, dark: false }
const A5 = { width: 420, height: 595 }

test('135: a área ocupada nunca fica menor que o conteúdo', () => {
  const found = picture([[10, 12, 90, 120], [48, 130, 52, 133]])
  assert.ok(found.x0 <= 0.1 && found.x1 >= 0.9 && found.y0 <= 12 / H && found.y1 >= 133 / H)
  near(found.x0, 0.1)
  near(found.y1, 133 / H)
})

test('135: página vazia, fundo irregular e digitalização com borda', () => {
  assert.equal(picture([]), undefined)
  assert.equal(picture([[0, 0, 100, 20]]), null) // faixa colorida no alto, como na capa
  assert.equal(picture([[0, 0, 6, 140]]), null) // sombra só de um lado
  const scan = picture([[8, 8, 92, 132, 250]], 20) // borda escura por igual: o papel é o conteúdo
  near(scan.x0, 0.08)
})

test('135: a amostra evita capa e última e alterna pares e ímpares', () => {
  for (const count of [8, 35, 100, 2087]) {
    const picks = samplePages(count)
    assert.ok(picks.length >= 3 && picks.length <= 5 && picks.every((i) => i >= 1 && i <= count - 2), String(picks))
    assert.equal(new Set(picks.map((i) => i % 2)).size, 2)
  }
  assert.deepEqual([samplePages(0), samplePages(1), samplePages(2), samplePages(4)], [[], [], [], [1, 2]])
})

test('135: área do livro com folga, igual para as duas paridades', () => {
  const [even, odd] = bookBoxes(sample(box(0.1, 0.09, 0.9, 0.96), box(0.1, 0.09, 0.9, 0.96), box(0.12, 0.3, 0.8, 0.96)))
  assert.deepEqual(even, odd)
  near(even.x0, 0.08, 0.001)
  near(even.x1, 0.92, 0.001)
})

test('135: margens alternadas têm áreas próprias com a mesma largura', () => {
  const [even, odd] = bookBoxes(sample(box(0.18, 0.1, 0.92, 0.9), box(0.08, 0.1, 0.82, 0.9), box(0.18, 0.1, 0.92, 0.9), box(0.08, 0.1, 0.82, 0.9)))
  assert.ok(odd.x0 > even.x0 + 0.05)
  near(odd.x1 - odd.x0, even.x1 - even.x0, 1e-9)
  assert.ok(odd.x0 <= 0.18 && odd.x1 >= 0.92 && even.x0 <= 0.08 && even.x1 >= 0.82)
})

test('135: versos curtos não encolhem a área', () => {
  const [, odd] = bookBoxes(sample(box(0.1, 0.1, 0.5, 0.5), box(0.1, 0.1, 0.45, 0.4), box(0.1, 0.1, 0.55, 0.45)))
  assert.ok(odd.x1 >= 0.9 && odd.y1 >= 0.85)
})

test('135: sem medida confiável, ou sem margem, não há corte', () => {
  assert.equal(bookBoxes([]), null)
  assert.equal(bookBoxes(sample(box(0.1, 0.1, 0.9, 0.9))), null)
  assert.equal(bookBoxes(sample(null, null, null, box(0.1, 0.1, 0.9, 0.9), box(0.1, 0.1, 0.9, 0.9), null)), null)
  assert.equal(bookBoxes(sample(box(0, 0, 1, 1), box(0.01, 0, 1, 1))), null)
})

test('135: capa e página com conteúdo fora da área aparecem inteiras', () => {
  const book = [box(0.08, 0.08, 0.92, 0.98), box(0.08, 0.08, 0.92, 0.98)]
  const measured = new Map([[2, box(0.1, 0.1, 0.9, 0.9)], [3, box(0.02, 0.1, 0.9, 0.9)], [4, null], [5, undefined]])
  assert.equal(visibleBox(0, book, measured), FULL)
  assert.equal(visibleBox(1, book, measured), book[1])
  assert.equal(visibleBox(2, book, measured), book[0])
  assert.equal(visibleBox(3, book, measured), FULL)
  assert.equal(visibleBox(4, book, measured), FULL)
  assert.equal(visibleBox(5, book, measured), book[1])
  assert.equal(visibleBox(2, null, measured), FULL)
})

test('135: no celular o texto cresce ao menos 15 % com o corte', () => {
  const viewport = { width: 375, height: 700 }
  const full = baseScale({ reference: A5, viewport, mode: 'largura', zoom: 0 })
  const cut = baseScale({ reference: { width: A5.width * 0.84, height: A5.height * 0.9 }, viewport, mode: 'largura', zoom: 0 })
  assert.ok(cut / full >= 1.15)
})

test('135: a largura automática para em 160 % e o zoom manual vale por cima', () => {
  const viewport = { width: 1366, height: 650 }
  assert.equal(baseScale({ reference: A5, viewport, mode: 'largura', zoom: 0 }), AUTO_MAX)
  assert.equal(baseScale({ reference: A5, viewport, mode: 'duas', zoom: 4.2 }), 4.2)
})

test('135: página inteira e duas páginas cabem na tela', () => {
  const viewport = { width: 1366, height: 650 }
  const sizes = [A5, A5, A5, { width: 842, height: 595 }]
  for (const mode of ['pagina', 'duas']) {
    const pages = layoutPages({ sizes, boxes: sizes.map(() => FULL), reference: A5, viewport, mode, zoom: 0 })
    assert.ok(pages.every((p) => p.height <= 650 && p.width <= (mode === 'duas' ? 683 : 1366)))
    assert.ok(pages[1].width + pages[2].width <= 1366)
  }
})

test('135: página inteira no meio do corte mantém a largura na tela', () => {
  const cut = box(0.1, 0.1, 0.9, 0.9)
  const pages = layoutPages({
    sizes: [A5, A5, A5], boxes: [FULL, cut, FULL], reference: { width: 336, height: 476 }, viewport: { width: 375, height: 700 }, mode: 'largura', zoom: 0,
  })
  near(pages[0].width, pages[1].width, 0.01)
  near(pages[2].width, 359, 0.01)
})

test('135: linhas de uma e de duas páginas', () => {
  assert.deepEqual([0, 1, 2, 3].map((r) => rowPages(r, 6, 'duas')), [[0], [1, 2], [3, 4], [5]])
  assert.deepEqual([0, 5].map((r) => rowPages(r, 6, 'largura')), [[0], [5]])
  assert.deepEqual([rowCount(0, 'duas'), rowCount(1, 'duas'), rowCount(6, 'duas'), rowCount(6, 'pagina')], [0, 1, 4, 6])
  for (let i = 0; i < 6; i += 1) assert.ok(rowPages(rowOf(i, 'duas'), 6, 'duas').includes(i))
  assert.equal(effectiveMode('duas', 899), 'pagina')
  assert.equal(effectiveMode('duas', 900), 'duas')
  assert.deepEqual(['he', 'ar-EG', 'pt', undefined].map(isRtl), [true, true, false, false])
})

test('135: só o toque curto e parado vira a tela', () => {
  const tap = { y: 600, height: 700, moved: 2, ms: 90, pointers: 1, selected: false, sinceScroll: 5000 }
  assert.equal(tapStep(tap), 1)
  assert.equal(tapStep({ ...tap, y: 60 }), -1)
  for (const change of [{ y: 350 }, { moved: 30 }, { ms: 600 }, { pointers: 2 }, { selected: true }, { sinceScroll: 100 }]) {
    assert.equal(tapStep({ ...tap, ...change }), 0, JSON.stringify(change))
  }
  assert.ok(screenStep(700) < 700 && screenStep(700) > 560)
})

test('135: preferências toleram conteúdo adulterado e armazenamento bloqueado', () => {
  const pdf = ({ mode, crop, tap }) => ({ mode, crop, tap })
  assert.deepEqual(pdf(parseSettings(null, TOUCH)), { mode: 'largura', crop: true, tap: true })
  assert.deepEqual(pdf(parseSettings('{"v":1,"modo":"x","corte":"sim","toque":3}', MOUSE)), { mode: 'largura', crop: true, tap: false })
  assert.deepEqual(pdf(parseSettings('{lixo', MOUSE)), { mode: 'largura', crop: true, tap: false })
  const data = new Map()
  const store = { getItem: (k) => data.get(k) ?? null, setItem: (k, v) => void data.set(k, v) }
  useReaderSettings(store, MOUSE).update({ mode: 'duas', tap: true })
  assert.deepEqual([...data.keys()], [SETTINGS_KEY])
  assert.deepEqual(pdf(useReaderSettings(store, MOUSE).settings.value), { mode: 'duas', crop: true, tap: true })
  const blocked = { getItem() { throw new Error('x') }, setItem() { throw new Error('x') } }
  const { settings, update } = useReaderSettings(blocked, MOUSE)
  update({ crop: false })
  assert.equal(settings.value.crop, false)
})
