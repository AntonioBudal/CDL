# Implementation Plan: Lembretes de anotação

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-26 | **Status**: Aprovado e executado em 2026-12-26

## Contexto técnico

FastAPI, SQLAlchemy 2, Alembic, SQLite e Vue 3, já em uso. Nenhuma dependência nova. Uma migração no banco do acervo (`0044`) e nenhuma no
`catalogo.db`. Exige reiniciar o serviço.

## Conferência das regras do projeto

| Regra | Situação |
|---|---|
| Dados do usuário nunca lidos | Testes e telas com dados fictícios. A T001 lê só os livros públicos da biblioteca e registra apenas contagens |
| Banco ativo | A migração só roda no fim, com a cópia verificada do procedimento do HANDOFF §3 |
| Rotas públicas sem acervo | As novas operações ficam em `library_study.py`, fora de `library_public.py` |
| Nada sai do servidor | Nenhuma saída de rede nova; a CSP e o `Permissions-Policy` não mudam |
| Número 13 | Não usado. A versão será o próximo `alpha` livre da 0.14 |

## Abordagens

| Convite | Prós | Contras | Decisão |
|---|---|---|---|
| **Cartão no rodapé** | Não corta a leitura | Chama menos atenção | Aceita (Q4) |
| Pop-up central | Impossível de ignorar | Interrompe, rouba o foco e o teclado | Recusada |

| Capítulos | Prós | Contras | Decisão |
|---|---|---|---|
| **Marcas do coletor, levadas ao índice** | Já existem em 110 de 116 livros | Os textos prontos são refeitos na próxima abertura | Recomendada |
| Todos os títulos do sumário | Sem mudança no servidor | Até 385 convites por livro | Recusada |
| Sumário do PDF | Serviria aos PDFs enviados à mão | Mistura níveis; outro sistema de posição | Recusada |

| Ligação com os estudos | Prós | Contras | Decisão |
|---|---|---|---|
| **Dois campos opcionais** | Resiste a renomear; permite voltar ao leitor | Migração | Aceita (Q3) |
| Título, autor e nome do capítulo | Sem migração | Cópias depois de renomear | Só como segunda tentativa |
| Tabela de vínculos separada | Não toca nas tabelas atuais | Mais código para uma relação de um para um | Recusada |

| Foto | Prós | Contras | Decisão |
|---|---|---|---|
| **Abrir "Digitalizar caderno" com o destino pronto** | Reaproveita recorte, revisão e as 4 seções | Sai do leitor por um momento | Recomendada; o ponto de leitura já fica guardado |
| Digitalização dentro do leitor | Não troca de tela | Duplicaria uma tela de mais de mil linhas | Recusada |

## Estrutura

```text
backend/
  migrations/versions/0044_library_links.py       books.library_work_id, chapters.library_anchor
  app/library/reading.py                          lista de capítulos no índice; VERSION 2
  app/schemas/library.py                          ReadingIndexOut.chapters
  app/services/library_to_study.py                procura pelo número, destino e ordem dos capítulos
  app/routers/library_study.py                    POST /api/books/from-library/{obra}/chapters
  app/schemas/book.py, chapter.py                 campos de vínculo, só para o dono
  tests/test_feature_138_lembretes.py
frontend/
  src/utils/noteReminder.ts                       regra do convite, em funções puras
  src/composables/useNoteReminders.ts             pendências por livro, no navegador
  src/utils/readingNoteDraft.ts                   rascunho da aba
  src/composables/useReadingNotes.ts              regra, cartão e destino, fora da tela do leitor
  src/components/public-library/NoteInvite.vue    cartão
  src/components/public-library/ReadingNote.vue   janela de anotação
  src/components/public-library/ReaderDisplay.vue opção dos lembretes
  src/views/library/LibraryReaderView.vue         ligação das partes
  src/views/DigitizeNotebookView.vue              destino vindo do leitor
  src/views/BookView.vue                          voltar à biblioteca
  tests/feature-138-lembretes.test.mjs
```

## Decisões

1. **Lista de capítulos.** `build()` já conhece as âncoras marcadas (`lt-capitulo`) e o trecho de cada uma. O índice ganha `chapters`. A abertura do
   livro entra como primeiro capítulo quando começa por um título e tem texto antes da primeira marca. Subir `VERSION` refaz cada livro na
   primeira abertura; o cache antigo é apagado como hoje.
2. **Regra do convite.** `noteReminder.ts` recebe posição, página, hora e tipo de movimento (seguido ou salto) e devolve o convite, sem tocar na tela.
   Assim os roteiros do SC-002 rodam sem navegador.
3. **Capítulo no modo PDF.** Com os lembretes ligados, a página parada na tela é localizada no texto por `placeOfPage`, já medida na spec 136. O
   resultado de cada página fica na memória. Sem lembretes, nada disso roda. Se a procura falhar, o convite daquele ponto é omitido.
4. **Destino.** `POST /api/books/from-library/{obra}/chapters` recebe `{ "anchor": "t-…" | null }` e devolve `{ book_id, chapter_id }`. `null` é o
   livro sem capítulos, guardado com a âncora `livro` (as reais começam por `t-`). Usa a trava de `take_to_studies`, porque o servidor é de
   processo único, e o índice único do banco como segunda proteção.
5. **Ordem.** O capítulo novo entra logo depois do último capítulo vinculado que o antecede no livro; sem ele, antes do primeiro que o sucede; sem
   nenhum, no fim. Capítulos criados à mão não mudam de ordem entre si.
6. **Mesmo nome.** Um capítulo sem vínculo e com o mesmo nome, comparado sem acento nem pontuação, recebe a âncora em vez de ganhar uma cópia. Se
   houver mais de um, nenhum é aproveitado.
7. **Janela.** Usa `createInboxCapture` e `createStudy`. Fica acima do leitor, prende o foco, fecha com Esc sem perder o texto e o devolve ao livro.
   Enquanto está aberta, as teclas do leitor não agem. O caminho de áudio da 139 entrará como quarta opção.
8. **Digitalizar.** Recebe `?obra=<número>&capitulo=<âncora>`. O destino só é resolvido ao salvar. "Voltar à leitura" usa o endereço do leitor,
   montado pelo número, e nunca um endereço vindo da URL.
9. **Voltar ao livro.** O leitor aceita `?capitulo=<âncora>`; âncora desconhecida abre no último ponto lido.
10. **Migração.** `ADD COLUMN` simples e anulável nas duas tabelas, sem chave estrangeira, porque a biblioteca é outro banco. Índice em
    `(user_id, library_work_id)`, não único por causa da lixeira, e índice único em `(book_id, library_anchor)`, que aceita vários nulos.

## Riscos

| Risco | Resposta |
|---|---|
| Convites demais ou fora de hora | Desligado por padrão; regras do FR-003; prova com o usuário (SC-009) |
| Marca de capítulo ruim em alguns livros | T001 mede todos; o livro ruim usa páginas |
| Folha de rosto contada como capítulo | Mínimo de 3 páginas; caso conferido na T001 |
| Celular lento ao localizar páginas do PDF | Só com lembretes ligados, uma página por vez e depois que ela para na tela |
| Código antigo com banco novo | `iniciar.py` já recusa a revisão errada; voltar atrás exige `downgrade` e a cópia verificada |
| Barra e cartão apertados em 320 px | Cartão em duas linhas; conferência em 320 px com letra 32 |
