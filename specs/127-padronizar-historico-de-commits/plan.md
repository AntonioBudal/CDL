# Implementation Plan: Padronizar o histórico de commits

**Branch**: `127-padronizar-historico-de-commits` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

## Summary

A história nova é construída por um script com `git commit-tree`, a partir das árvores antigas, num clone
descartável. Esse caminho é mais previsível que um `rebase -i`: não reaplica patches, então não há conflito possível
e cada árvore é idêntica por construção. Depois das conferências, a branch vira a `main` com push forçado protegido,
e um commit de documentos fecha a regra, o hook e o mapa.

## Technical Context

* **Ferramentas:** `git commit-tree`, `git bundle`, Python 3.13 (script de construção, conferências, mapa, troca de
  hashes), `bash` para o hook (o Git for Windows roda hooks em bash).
* **Entrada:** [anexo-mensagens.md](anexo-mensagens.md) e o plano em JSON gerado do histórico (diretório temporário).
* **Dependências novas:** nenhuma.
* **Testing:** conferências SC-001 a SC-004; teste do hook com mensagens boas e ruins (SC-005); verificador de links.
  Sem mudança de código do app, as suítes não rodam.

## Constitution Check

| Princípio | Situação |
| :--- | :--- |
| Proteção do acervo e banco ativo | Não tocados |
| Spec-driven | Esta spec, com plano e tarefas, aprovada antes de qualquer reescrita |
| Reescrita de histórico | Aprovação explícita desta spec; backup local, remoto e em bundle |
| `document-intelligence/` | Experimentos intocados; uma linha no `CLAUDE.md` |
| 1 feature = 1 commit | A reescrita não cria commit de feature; os documentos vão num commit só |

## Sequência

1. **Backup:** `git branch backup/historico-original 2906b2b`; bundle `cdl-historico-antes-da-padronizacao-2026-12-11.bundle`
   em `D:/Leitorum/backups/`, verificado.
2. **Construção:** clone descartável; o script percorre `git rev-list --reverse 2906b2b`. Para cada entrada do plano
   ele roda `git commit-tree <árvore> -p <pai novo>`, com as variáveis `GIT_AUTHOR_*` e `GIT_COMMITTER_*` do commit
   original e a mensagem nova (primeira linha trocada, corpo mantido). Nos grupos, usa a árvore do último commit.
   O resultado vai para `refs/heads/cleanup/padronizar-commits`.
3. **Conferências:** SC-001 a SC-004. Gera o mapa de três colunas.
4. **Publicação:** `git push origin backup/historico-original`; depois
   `git push --force-with-lease=main:2906b2b origin cleanup/padronizar-commits:main`; e
   `git push origin cleanup/padronizar-commits`.
5. **Refs locais:** `main` do checkout principal com `update-ref`, e o índice e o disco alinhados (as árvores da ponta
   são iguais, então nada muda no disco); a branch deste worktree também.
6. **Hook e documentos:** `.githooks/commit-msg`, `core.hooksPath`, regra no `AGENTS.md`, no `CONVENCAO-GIT` e no
   `CLAUDE.md` do DI, ADR-004, mapa, troca de hashes, CHANGELOG e HANDOFF. Verificador de links; commit (o próprio
   hook valida a mensagem); push normal.
7. **EXP-062:** rebase `--onto` da `pensive-merkle` na `main` nova, com as mesmas salvaguardas de hoje; nota
   compartilhada atualizada.

## Volta atrás

`git push --force origin backup/historico-original:main`, ou restaurar pelo bundle.
