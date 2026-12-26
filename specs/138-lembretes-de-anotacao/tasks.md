# Tasks — Lembretes de anotação

**Input**: [spec.md](spec.md) e [plan.md](plan.md). Cada tarefa de código começa pelos testes que falham. Testes só com dados fictícios e bancos
em pasta temporária.

**Situação**: aprovada e executada em 2026-12-26. Falta a T016, com o usuário.

## Base

- [x] T001 Prova nos livros guardados da biblioteca (só contagens, sem abrir banco): capítulos por livro, abertura sem marca, folha de rosto,
  capítulos com menos de 3 páginas e nomes repetidos. Registrar em `research.md` e ajustar a regra da lista (SC-001).
- [x] T002 `reading.py` e `ReadingIndexOut`: lista de capítulos, nomes juntados e `VERSION` 2 (FR-001).
- [x] T003 Migração `0044` e modelos: subir e descer com dados fictícios, `alembic check` e índices (FR-006, SC-006).
- [x] T004 `library_to_study.py` e rota de destino: procura pelo número, edições iguais, renomeados, lixeira, ordem, nome igual, livro sem
  capítulos, simultâneos, outra pessoa, sem sessão e livro fora do ar (FR-007, FR-008, SC-005).

## Fatia 1 — convite, pensamento rápido e texto (US1, US2, US3)

- [x] T005 `noteReminder.ts`: roteiros de leitura seguida, folheada, com saltos, capítulos curtos, fim do livro e por páginas (FR-003, SC-002).
- [x] T006 `useNoteReminders.ts` e opção em "Exibição": escolha, pendências, desligar neste livro e navegador sem armazenamento (FR-002, FR-005).
- [x] T007 `NoteInvite.vue` ligado ao leitor nos modos PDF e Texto, só com sessão (FR-004, SC-003, SC-007).
- [x] T008 `ReadingNote.vue`: destino, pendentes, pensamento rápido, 4 seções, rascunho, falhas e "Anotar agora" (FR-009, SC-004).

## Fatia 2 — foto e volta ao livro (US4, US5)

- [x] T009 "Digitalizar caderno" com o destino do leitor, motor ausente e "Voltar à leitura" (FR-010).
- [x] T010 "Ler na biblioteca" e "Ler este capítulo" na página do livro; `?capitulo=` no leitor; vínculos ocultos para quem não é o dono (FR-012).

## Fecho

- [x] T011 Textos de "Seus dados" (FR-012) e guarda de nomes da spec 121.
- [x] T012 Testes novos e vizinhos: leitor (135, 136), estudos (137), captura (062, 104), digitalização (086, 089), livros e capítulos. Esta é
  a segunda feature desde o último fecho, então as suítes completas não vencem aqui. Depois, `npm run build`, nunca junto com o `pytest`.
- [x] T013 Navegador, com servidor de validação e livro fictício: 320, 375 e 1366 px, teclado, toque, três fundos e os 10 temas (SC-008).
- [x] T014 Versão (próximo `alpha` livre da 0.14), linha do tempo, `CHANGELOG`, HANDOFF (corrigir também o próximo número livre de spec) e
  RETOMADA; um commit (`feature — lembretes de anotação durante a leitura`); `main` e build. Sem push.
- [x] T015 Banco ativo: conferir a revisão atual, parar o serviço, migrar, verificar a cópia em `D:\Leitorum\backups` e subir (HANDOFF §3).
  Refazer em seguida o texto pronto dos livros publicados, para a primeira abertura não ficar lenta.
- [ ] T016 Com o usuário: ler dois capítulos com a própria conta, anotar pelos três caminhos e aprovar o ritmo (SC-009).
