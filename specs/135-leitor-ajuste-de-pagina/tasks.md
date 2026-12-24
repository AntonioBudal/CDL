# Tasks — Leitor: margens, modos de página e avanço por tela

**Input**: [spec.md](spec.md) e [plan.md](plan.md). Cada tarefa de código começa pelos testes que falham. PDFs de teste são fictícios.

- [x] T001 `readerLayout.ts`: área ocupada, união por paridade, página fora da caixa, escala por modo, pares e avanço.
- [x] T002 `useReaderSettings.ts`: leitura tolerante, padrão por tipo de tela e armazenamento bloqueado.
- [x] T003 `PdfPages.vue`: linhas, janela de recorte e medida em segundo plano, sem perder o ponto de leitura.
- [x] T004 Modos Página inteira e Duas páginas, com capa sozinha, direita para a esquerda e mudança de tamanho da janela.
- [x] T005 `ReaderDisplay.vue`, teclado e toque.
- [x] T006 Conferir os 20 livros do piloto e os PDFs fictícios (SC-001 a SC-004); registrar em `research.md`.
- [x] T007 Testes novos e vizinhos, `npm test`, `npm run build` e navegador nas cinco larguras e nos dois temas (SC-005).
- [x] T008 Versão (próximo `alpha` livre da 0.14), linha do tempo, `CHANGELOG`, HANDOFF e RETOMADA; um commit
  (`feature — leitor com corte de margens, página inteira e duas páginas`); `main` e build. Sem push.
