# Tasks: Atualização das versões e evolução da leitura de manuscritos

**Input**: [spec.md](spec.md) e [plan.md](plan.md)

## Phase 1: Testes primeiro

- [x] T001 [US2][US3] `tests/feature-129-leitura.test.mjs`:
  * ordem e unicidade;
  * uma fase em andamento no máximo;
  * planejadas sem datas;
  * passos só na fase em andamento;
  * nenhum texto com "autor" ou "caderno do usuário".
- [x] T002 [US1] Ajustar o teste 114 para os *patches* e cobrir a 0.12.1 no cartão do 0.12.

## Phase 2: Dados e tela

- [x] T003 [US2] `src/data/readingHistory.ts` com as nove fases, conferidas contra os relatórios.
- [x] T004 [US1] `patches` em `versionHistory.ts` e a 0.12.1.
- [x] T005 [US1][US2] `VersionsView.vue`: atualizações depois do fecho e a linha do tempo da leitura.

## Phase 3: Versão e documentos

- [x] T006 [US1] `VERSION` e `package.json` em 0.12.1; `CHANGELOG.md`; `docs/releases/v0.12.1.md` e o índice;
  HANDOFF.

## Phase 4: Conferência e fechamento

- [x] T007 `npm run build`, `npm test` e `pytest` completos; a tela em 360 px e em computador (SC-001 a SC-003).
- [ ] T008 Commit, merge fast-forward na `main` e *tag* `v0.12.1` local; push e reinício do serviço com o
  usuário.
