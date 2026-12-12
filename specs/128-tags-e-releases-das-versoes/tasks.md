# Tasks: Tags e Releases das versões

**Input**: [spec.md](spec.md) e [plan.md](plan.md)

## Phase 1: Conferência

- [x] T001 Anotar `git rev-parse main` (SC-002).
- [x] T002 [US1] Conferir a tabela do plano (mensagem, data, specs da seção já contidas no commit).

## Phase 2: Tags e notas

- [x] T003 [US2] Gerar `docs/releases/vX.Y.Z.md` a partir do `CHANGELOG` (+ linha de precisão) e o índice.
- [x] T004 [US1] Criar as *tags* anotadas com esses arquivos como mensagem; conferir alvos (SC-001) e
  `git rev-parse main` igual (SC-002).

## Phase 3: Regra para as próximas versões

- [x] T005 [US3] `CONVENCAO-GIT.md` e `CONTRIBUTING.md`; `CHANGELOG.md` e `HANDOFF.md`.
- [x] T006 Verificador de links (SC-004); commit `docs — tags e notas das versões`, passando pelo hook; merge na
  `main`.

## Phase 4: Publicação (com o aceite)

- [ ] T007 Push da `main` e `git push origin --tags`; conferir com `git ls-remote --tags origin` (SC-003).
- [ ] T008 [US2] *Releases*: na R1, o usuário cola cada `docs/releases/vX.Y.Z.md` na página do GitHub (ou eu
  pelo navegador, se ele pedir e já estiver logado); na R2, `gh release create` depois de instalar o `gh`.

## Relatório

* T002: os 12 commits do plano estão na `main`; nas versões 0.9 a 0.12, todas as specs listadas no `CHANGELOG` já
  estão no commit da *tag*. Nenhuma linha mudou.
* T004: 12 *tags* anotadas, alvos conferidos; `main` igual antes e depois (`a575a3a`).
* Links das notas apontam para a `main` no GitHub (as notas também são o texto das *Releases*).
