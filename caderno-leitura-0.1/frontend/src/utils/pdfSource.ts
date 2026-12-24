/**
 * Abertura do PDF, comum às páginas e à busca de um trecho (specs 130 e 136). O pdf.js 6 não usa `eval`; aqui também fica sem
 * WebAssembly, sem formulários e sem scripts do PDF.
 */
import { getDocument, GlobalWorkerOptions } from 'pdfjs-dist/legacy/build/pdf.min.mjs'
import type { PDFDocumentProxy } from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url'

GlobalWorkerOptions.workerSrc = workerUrl

export function openPdf(url: string): ReturnType<typeof getDocument> {
  return getDocument({
    url, enableXfa: false, useWasm: false,
    wasmUrl: '/pdfjs/wasm/', cMapUrl: '/pdfjs/cmaps/', cMapPacked: true, standardFontDataUrl: '/pdfjs/standard_fonts/', iccUrl: '/pdfjs/iccs/',
    disableAutoFetch: true, disableStream: true, rangeChunkSize: 262_144,
  })
}

/** Texto de uma página (a primeira é 1). */
export async function pageText(doc: PDFDocumentProxy, page: number): Promise<string> {
  const content = await (await doc.getPage(page)).getTextContent()
  return content.items.map((item) => ('str' in item ? item.str : '')).join(' ')
}
