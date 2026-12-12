# Tasks: Reescrita do histórico para tirar o Claude dos contribuintes

**Input**: [spec.md](spec.md) e [plan.md](plan.md)

## Phase 1: Backup

- [x] T001 [US3] Bundle de todas as refs em `D:/Leitorum/backups/cdl-historico-antes-da-reescrita-2026-12-11.bundle`;
  `git bundle verify` (SC-005).

## Phase 2: Reescrita (clone descartável)

- [x] T002 [US1] Clone descartável da `main` (`8bd4798`) no diretório temporário.
- [x] T003 [US1] `git filter-branch --msg-filter` apagando só as linhas `Co-Authored-By` com `noreply@anthropic.com`.
- [x] T004 [US2] Conferências: 331 commits; árvores iguais (SC-002); metadados iguais (SC-003); zero coautoria
  (SC-001); mensagens iguais depois da remoção. Gerar o mapa antigo → novo.

## Phase 3: Publicação

- [x] T005 [US1] `git push --force-with-lease=main:8bd4798 origin main`.
- [x] T006 Repositório local: `main` e a branch deste worktree movidas para a história nova com `git update-ref`;
  `git status` do checkout principal igual ao de antes.

## Phase 4: Documentos (um commit)

- [x] T007 [US4] `docs/contexto/MAPA-DE-HASHES-2026-12-11.md` com os 303 pares.
- [x] T008 [US4] Troca dos hashes antigos pelos novos nos `.md` fora de `document-intelligence/experiments/`.
- [x] T009 ADR-003 (reescrita), ADR-001 com a parte do histórico marcada como substituída, índice de ADRs,
  `AGENTS.md`, `CONTRIBUTING.md`, `CONVENCAO-GIT.md`, `HANDOFF.md` e `CHANGELOG.md`.
- [x] T010 Verificador de links (SC-006); commit `docs — histórico sem coautoria de IA`, sem coautoria; push normal.

## Phase 5: Fechamento

- [ ] T011 Nota compartilhada para a sessão do EXP-062 (rebase `--onto`, cópia de `.agents/` antes); memória
  `commits-sem-coautoria` atualizada.
- [ ] T012 [US1] Conferir Contributors na página do repositório (SC-004).
