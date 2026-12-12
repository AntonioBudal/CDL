# ADR-003: Histórico reescrito sem a coautoria de IA

* **Status:** ACCEPTED
* **Data:** 2026-12-11
* **Decisores:** Usuário
* **Origem:** [spec 126](../../specs/126-reescrita-do-historico-sem-coautoria/spec.md)
* **Substitui:** a parte "o histórico anterior não é reescrito" do [ADR-001](ADR-001-commits-sem-coautoria-de-ia.md)

---

## 1. Contexto e problema

Depois do ADR-001, os commits novos deixaram de levar `Co-Authored-By: Claude …`. A página do repositório, porém,
continuava mostrando o Claude em Contributors, por causa dos 248 commits antigos que tinham a linha. O usuário pediu
para tirar o Claude dessa lista.

## 2. Critérios

* O Claude sai de Contributors.
* Código, documentos, autores e datas não mudam.
* Dá para voltar atrás.

## 3. Opções consideradas

* **Manter o ADR-001 como estava:** sem risco, mas o Claude continua na lista.
* **Reescrever a `main`:** é a opção B do ADR-001. Tira a linha das mensagens e manda a `main` com push forçado.

## 4. Decisão

Reescrever a `main`, como descrito na spec 126:

* backup com todas as refs em `D:/Leitorum/backups/cdl-historico-antes-da-reescrita-2026-12-11.bundle`;
* `git filter-branch --msg-filter` num clone descartável, apagando só as linhas `Co-Authored-By` com
  `noreply@anthropic.com`;
* conferência dos 331 commits, um a um: árvore, autor, committer, datas e pais iguais, e mensagem igual depois de
  tirar a linha;
* push com `--force-with-lease`, que só aceita se a `main` do GitHub ainda for a esperada.

A `main` passou de `8bd4798` (antiga) para `23c8707` (nova).

## 5. Consequências

* **Positivas:** nenhum commit da `main` tem coautoria de IA; o Claude sai de Contributors quando o GitHub
  recalcular a lista.
* **Negativas e custos:**
  * os hashes de 303 commits mudaram. O [mapa](../contexto/MAPA-DE-HASHES-2026-12-11.md) liga cada hash antigo ao
    novo. Os `.md` vivos foram atualizados; `document-intelligence/experiments/`, o código e as mensagens de commit
    continuam citando hashes antigos;
  * branches criados antes da reescrita precisam de `git rebase --onto <main nova> <base antiga>` antes de voltar
    para a `main`;
  * a página do PR #1 continua mostrando o commit antigo.
* **Volta atrás:** `git clone <bundle> restauro` e `git -C restauro push --force origin main`.
