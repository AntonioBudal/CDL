# Implementation Plan: Leitor — margens, modos de página e avanço por tela

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-23 | **Status**: Aprovado em 2026-12-23

## Contexto técnico

Só frontend: Vue 3, TypeScript e `pdfjs-dist` 6, já em uso. Sem dependência nova, API, migração ou reinício do serviço.

## Abordagens para o corte

| Abordagem | Prós | Contras | Decisão |
|---|---|---|---|
| **Pixels de até 5 páginas, no navegador** | Vale para qualquer PDF, até digitalizado | Desenha essas páginas em miniatura | Recomendada |
| Posição do texto no PDF | Rápida | Não vê figuras nem digitalizações: cortaria conteúdo | Recusada |
| Medir no servidor e guardar | Nada a medir no navegador | Migração, e outra ferramenta para desenhar PDF | Recusada |
| PDFs do coletor sem margem | Simples | Pior para imprimir; não vale para os outros PDFs | Recusada |

## Estrutura

```text
frontend/src/
  utils/readerLayout.ts            área ocupada, escala por modo, pares de páginas e avanço (funções puras)
  composables/useReaderSettings.ts modo, corte e toque em `leitorum_leitor`
  components/public-library/PdfPages.vue      linhas de 1 ou 2 páginas, área visível
  components/public-library/ReaderDisplay.vue painel "Exibição"
  views/library/LibraryReaderView.vue         teclado, toque e painel
frontend/tests/feature-135-leitor.test.mjs
```

## Decisões

1. **Área ocupada:** desenhar as páginas da amostra com cerca de 200 px de largura e achar a caixa dos pixels diferentes do fundo, que
   é a cor dos quatro cantos. Páginas vazias não contam. A caixa do livro é a união das páginas da amostra, por paridade.
2. **Conferência por página:** cada página, ao ser desenhada, é medida também. Se passar da caixa, aparece inteira, reduzida para a
   mesma largura.
3. **Recorte só visual:** a página inteira continua desenhada, deslocada dentro de uma janela com `overflow: clip`. A camada de texto
   acompanha, então seleção e links não mudam.
4. **Linhas:** a busca binária e a altura passam a ser por linha (1 ou 2 páginas). Com `sizes` igual a hoje, o modo Largura fica igual.
5. **Primeira tela:** a página aparece com a margem; o corte entra quando a amostra termina, mantendo o ponto de leitura.
6. **Zoom manual** continua por livro e vale no lugar do modo até o leitor escolher outro.

## Riscos

| Risco | Resposta |
|---|---|
| Amostra baixa partes extras do arquivo | No máximo 5 páginas, em segundo plano, depois da primeira |
| Fundo colorido ou digitalização suja | Sem caixa confiável, o livro fica sem corte |
| Toque confundido com seleção | Só conta toque curto, parado e sem texto selecionado |
| Capas novas (spec 134) em andamento | Arquivos diferentes; a capa nunca é cortada |
