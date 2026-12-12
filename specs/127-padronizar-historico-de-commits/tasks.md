# Tasks: Padronizar o histórico de commits

**Input**: [spec.md](spec.md), [plan.md](plan.md), [anexo-mensagens.md](anexo-mensagens.md)

## Phase 1: Segurança

- [x] T001 [US3] `backup/historico-original` em `2906b2b`; bundle com todas as refs em `D:/Leitorum/backups/`,
  verificado.

## Phase 2: Construção (clone descartável)

- [x] T002 [US1] Script `commit-tree` a partir do plano: 317 commits na `cleanup/padronizar-commits`.
- [x] T003 [US2] Conferências: diff vazio (SC-001), contagem (SC-002), árvores par a par (SC-003), assuntos pelo hook
  (SC-004), nenhuma coautoria.

## Phase 3: Publicação

- [x] T004 Push de `backup/historico-original`; push forçado protegido da `main`; push de
  `cleanup/padronizar-commits`.
- [x] T005 Refs locais: `main` do checkout principal e branch deste worktree na história nova, disco intocado.

## Phase 4: Regra, hook e documentos (um commit)

- [x] T006 [US4] `.githooks/commit-msg` e teste com mensagens boas e ruins (SC-005); `git config core.hooksPath .githooks`.
- [x] T007 Regra no `AGENTS.md` §6, no `docs/contexto/CONVENCAO-GIT.md` e no `CONTRIBUTING.md` (ativação do hook),
  mais uma linha no `document-intelligence/CLAUDE.md`.
- [x] T008 [US3] Mapa de três colunas e troca dos hashes nos `.md` vivos.
- [x] T009 ADR-004, CHANGELOG (Não lançado), HANDOFF (próxima spec 128), índice de ADRs.
- [x] T010 Verificador de links (SC-006); commit `docs — padrão de commits e histórico padronizado`; push normal.

## Phase 5: Fechamento

- [x] T011 Rebase da `pensive-merkle` com as salvaguardas; nota compartilhada; memória.
