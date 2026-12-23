// A compilação "legacy" do pdf.js atende navegadores mais antigos e tem a mesma API da principal (spec 130).
declare module 'pdfjs-dist/legacy/build/pdf.min.mjs' {
  export * from 'pdfjs-dist'
}
