# Implementation Plan: Reescrita do histórico para tirar o Claude dos contribuintes

**Branch**: `126-reescrita-do-historico-sem-coautoria` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

## Summary

A `main` é reescrita num clone descartável: as mensagens perdem as linhas `Co-Authored-By` do Claude e nada mais
muda. Depois de conferir árvores e metadados commit a commit, a `main` nova vai para o GitHub com push forçado
protegido. Em seguida, um commit normal traz esta spec, o mapa de hashes, o ADR-003, as regras atualizadas e a troca
dos hashes citados nos documentos vivos.

## Technical Context

* **Ferramentas:** `git bundle` (backup), `git clone` local, `git filter-branch --msg-filter` (já vem com o git; o
  `git-filter-repo` não está instalado e não faz falta para 331 commits), Python 3.13 para o mapa, a troca de hashes
  e as conferências (scripts no diretório temporário da sessão, fora do Git).
* **Dependências novas:** nenhuma.
* **Testing:** conferências SC-001 a SC-003 antes do push; verificador de links depois do commit de documentos. Não há
  mudança de código, então as suítes não rodam (a próxima rodada completa segue a regra de 5 features).
* **Constraints:** Windows, CRLF/LF preservados (a reescrita não toca árvores), stash compartilhado (não usar).

## Constitution Check

| Princípio | Situação |
| :--- | :--- |
| Proteção do acervo | OK: só metadados do git e documentos do projeto |
| Banco ativo | Não tocado |
| Spec-driven | Esta spec, com plano e tarefas, aprovada antes de qualquer reescrita |
| Reescrita de histórico | Só com aprovação explícita desta spec (regra do projeto) |
| Escopo do `document-intelligence/` | `experiments/` intocado; só hashes em documentos fora dele e a linha da regra no `CLAUDE.md` |
| 1 feature = 1 commit | A reescrita não cria commit; os documentos vão num commit `docs — histórico sem coautoria de IA` |
| Push | Aprovado junto com esta spec (o push forçado é o objetivo) |

## Sequência

1. **Backup:** `git bundle create D:/Leitorum/backups/cdl-historico-antes-da-reescrita-2026-12-11.bundle --all` no
   repositório local; `git bundle verify`.
2. **Clone descartável:** `git clone --no-local <repo> <scratch>/reescrita`, na `main` (`8bd4798`).
3. **Reescrita:** `git filter-branch --msg-filter <script> -- main`. O script lê a mensagem, apaga as linhas
   `^Co-Authored-By: .*<noreply@anthropic\.com>\s*$` e tira as linhas em branco do fim.
4. **Conferências:** listas `git rev-list --reverse` antiga e nova (331 cada), pareadas na ordem; árvores iguais;
   autor/committer/datas iguais; zero `Co-Authored-By`; mensagens iguais depois de apagar a linha. Gera o mapa.
5. **Push:** `git fetch origin` e `git push --force-with-lease=main:8bd4798 origin main`.
6. **Refs locais:** no repositório principal, `git fetch origin`; `main` passa para a ponta nova com
   `git update-ref` (árvore igual, disco intocado). A branch deste worktree vai junto.
7. **Commit de documentos:** spec 126, mapa, ADR-003, ADR-001 com status atualizado, índice de ADRs, `AGENTS.md`,
   `CONTRIBUTING.md`, `CONVENCAO-GIT.md`, `HANDOFF.md`, `CHANGELOG.md` (Não lançado) e a troca de hashes nos `.md`
   vivos. Verificador de links. Commit sem coautoria; push normal (fast-forward).
8. **Avisos:** nota compartilhada para a sessão do EXP-062 com o comando de rebase; memória atualizada.
9. **Contribuidores:** conferir a página do repositório; se o Claude ainda aparecer, registrar e conferir de novo
   mais tarde.

## Volta atrás

`git clone <bundle> restauro && git -C restauro push --force origin main` devolve a `main` antiga.
