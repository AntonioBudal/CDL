# Tasks: Organização da Documentação do Repositório

**Input**: [spec.md](spec.md) e [plan.md](plan.md) (aprovação conjunta)

**Regras de toda a fatia**:

* nunca abrir `backend/data/caderno.db`, backups, fotos ou textos do acervo;
* nada é apagado do disco: cópia idêntica sai com `git rm`; pasta ignorada sai com `git rm --cached`;
* nenhum experimento do `document-intelligence/` é tocado; o EXP-062 segue pausado;
* sem reescrever histórico, sem force-push, sem push sem aprovação;
* o commit sai sem `Co-Authored-By`.

## Phase 1: Linha de base

- [x] T001 Rodar o verificador de links (script no diretório temporário) nos `.md` versionados e anotar quantos
  links quebrados já existem, para separar os antigos dos que esta feature criar.
- [x] T002 Rodar `git grep -n "NÃO INICIAD"` e `git grep -n -i "co-authored"` e guardar a lista (base do SC-002 e
  da FR-007).
- [x] T003 Conferir com `cmp` cada par de cópias do inventário (spec §5) e registrar quais são idênticas e quais
  divergem. Se o resultado diferir do inventário, parar e ajustar a spec antes de seguir.

## Phase 2: Duplicatas e movimentos

- [x] T004 [US1] Fundir as divergentes:
  * `AMBIENTE-E-VALIDACAO.md` do app em `docs/contexto/`;
  * `RETOMADA.md` da raiz como seção "Sessões até 2026-10-12" na do app (ou arquivar, conforme Clarifications);
  * spec `004-capas-livros`: manter a mais nova em `specs/` (decisão registrada no commit).
- [x] T005 [US1] `git mv`:
  * `caderno-leitura-0.1/docs/contexto/RETOMADA.md` → `docs/contexto/RETOMADA.md` (depois da T004);
  * `GOOGLE-AUTH-SETUP.md` e `SISTEMA-DE-AMIZADES.md` → `docs/contexto/`;
  * `LEIA-ME-TRANSICAO.md`, `AUDITORIA-INICIAL.md`, `ESTADO-E-DIAGNOSTICO.md`, `BRIEFING-*.md`,
    `CONTEXTO-RENOMEACAO-LEITORUM.md` e `handoffs/` → `docs/arquivo/`.
- [x] T006 [US1] `git rm` das cópias idênticas: `ROADMAP-0.3/0.4/0.5.md` e `FLUXO-SPECKIT.md` da raiz,
  `docs/CONTEXTO-RENOMEACAO-LEITORUM.md`, `caderno-leitura-0.1/docs/` (o que sobrou), `caderno-leitura-0.1/specs/`
  (001–016).
- [x] T007 [US1] Corrigir os links com o mapa de movimentos e rodar o verificador: zero links quebrados novos
  (SC-003).

## Phase 3: Documentos novos

- [x] T008 [US1] `README.md` da raiz (FR-001), com os comandos conferidos nos arquivos de instalação.
- [x] T009 [US1] `CHANGELOG.md` (FR-002), de `0.1.0` a `0.12.0` e "Não lançado".
- [x] T010 [US1] `docs/HISTORICO-ROADMAPS.md` ampliado (FR-004), com a tabela da spec §1 e os "a confirmar".
- [x] T011 [US1] `docs/README.md` (índice) e `docs/arquivo/README.md`.
- [x] T012 [US3] `CONTRIBUTING.md` (FR-003) e `docs/adr/` com README, modelo, ADR-001 e ADR-002 (FR-011).

## Phase 4: Regras

- [x] T013 [US2] `AGENTS.md` da raiz: §3 (estado vivo no HANDOFF; regra geral de ciclo aprovado), §4 (fluxo real),
  §6 (commits reais e sem coautoria). `caderno-leitura-0.1/AGENTS.md` vira ponteiro.
- [x] T014 [US2] Constituição IV.3 com a regra geral; versão `1.1.0` e data de emenda.
- [x] T015 [US2] Avisos no topo dos `ROADMAP-0.5` a `0.9` (FR-006); no 0.9, F05 a confirmar.
- [x] T016 [US2] `docs/contexto/HANDOFF.md`: cabeçalho com a data, §1 com o estado pós-0.12 e a spec 124, §2 sem a
  linha `Co-Authored-By`; `FLUXO-SPECKIT.md` e `CONVENCAO-GIT.md` atualizados.
- [x] T017 [US3] Regra sem coautoria no `document-intelligence/CLAUDE.md` (junto da regra de commits).
- [x] T018 Comentário de fontes do `versionHistory.ts` com os caminhos novos.

## Phase 5: `.agents/`

- [x] T019 [US4] `.gitignore`: `.agents/` e `caderno-leitura-0.1/.agents/` (mais `caderno-leitura-0.1/.specify/`,
  se confirmado). `git rm -r --cached` das pastas; conferir com `ls` que os arquivos seguem no disco (SC-004).
- [x] T020 [US4] Se confirmado: reescrever, só no disco, `.agents/rules/caderno-leitura.md` (raiz e app) como
  ponteiro para o `AGENTS.md`.

## Phase 6: Fechamento

- [x] T021 Conferências: `git grep "NÃO INICIAD"` revisado caso a caso (SC-002), verificador de links (SC-003),
  `git ls-files .agents caderno-leitura-0.1/.agents` vazio (SC-004).
- [x] T022 Memória do agente: nova memória `commits-sem-coautoria`, correção da `tests-every-5-features` e linha no
  `MEMORY.md`. Se aprovado, configuração `attribution` do Claude Code nas configurações do usuário.
- [x] T023 Suítes completas: `pytest` do backend, `npm test` e `npm run build`. Depois, o commit único
  `docs — organização da documentação`, sem `Co-Authored-By` (SC-005). Push só com aprovação.
