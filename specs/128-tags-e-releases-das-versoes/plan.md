# Implementation Plan: Tags e Releases das versões

**Branch**: `128-tags-e-releases-das-versoes` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

## Summary

12 *tags* anotadas com o texto do `CHANGELOG`, notas em `docs/releases/`, a regra para as próximas versões na
convenção e, depois do aceite, push das *tags* e *Releases* no GitHub. Nenhum commit muda.

## Technical Context

* **Ferramentas:** `git tag -a -F <arquivo>`, `git push origin --tags`; Python 3.13 (stdlib) para cortar as
  seções do `CHANGELOG` e conferir os alvos (script no diretório temporário da sessão, fora do Git).
* **Dependências novas:** nenhuma (na R2, o `gh`, só com aprovação).
* **Constraints:** Windows; mensagens em UTF-8 com acentos; o hook `commit-msg` da spec 127 confere o commit
  desta feature.

## Constitution Check

* Nada do banco nem do acervo; só o `CHANGELOG` e metadados do Git.
* Push só com o aceite; nada é reescrito.

## Commits das tags (histórico atual, depois da spec 127)

| Tag | Commit | Mensagem do commit | Ponto |
| :--- | :--- | :--- | :--- |
| `v0.1.0` | `485b29a` | versão 0.1 — base inicial do acervo e estudos | exato |
| `v0.2.0` | `bad8099` | versão 0.2 — acesso em rede e personalização | exato |
| `v0.3.0` | `3d7fb06` | versão 0.3 — gestão, visualização e produtividade | exato |
| `v0.4.0` | `89dc0cd` | versão 0.4 — navegação espacial, relações e movimento | exato |
| `v0.5.0` | `661b2d7` | feature — notificações, temas e responsividade | aproximado (último fora do DI em 2026-09-26) |
| `v0.6.0` | `fc06fd3` | feature — redesenho da list view com busca rápida… | aproximado (2026-10-03) |
| `v0.7.0` | `fd74459` | feature — templates estruturados de estudo | aproximado (2026-10-09) |
| `v0.8.0` | `32b8201` | correção — menu de status, cabeçalho da lista… | aproximado (2026-10-12) |
| `v0.9.0` | `a35faf4` | feature — autorização antes de gerar backup | aproximado (última spec listada na 0.9; já contém o começo da 0.10) |
| `v0.10.0` | `a403439` | docs — fecho do lote 2 do 0.10 | exato |
| `v0.11.0` | `a4bb8c8` | docs — fecho do Roadmap 0.11 | exato |
| `v0.12.0` | `36357e3` | docs — fecho do Roadmap 0.12 | exato |

A T002 confere cada linha antes de criar a *tag*: mensagem, data, e que as specs listadas na seção do `CHANGELOG`
já estão no commit (`git merge-base --is-ancestor`). Divergência corrige a linha e vai para o relatório no fim
de `tasks.md`.

## Arquivos

| Arquivo | Mudança |
| :--- | :--- |
| `docs/releases/v0.1.0.md` … `v0.12.0.md` | novos: a seção do `CHANGELOG` + a linha de precisão (texto das *Releases*) |
| `docs/releases/README.md` | novo: índice e como criar uma *Release* pela página do GitHub |
| `docs/contexto/CONVENCAO-GIT.md`, `CONTRIBUTING.md` | regra da *tag* no fecho de versão |
| `CHANGELOG.md` | uma linha em "Não lançado" |
| `docs/contexto/HANDOFF.md` | estado |

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| *Tag* no commit errado | conferência da T002; *tags* locais podem ser apagadas e refeitas antes do push |
| Leitor tomar uma *tag* aproximada como exata | a mensagem e a *Release* dizem "aproximado" e por quê |
| *Tag* publicada errada | apagar no GitHub exige `git push --delete`; por isso a conferência vem antes do push |
