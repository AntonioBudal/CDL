# ADR-004: Padrão de commits conferido por hook e histórico padronizado

* **Status:** ACCEPTED
* **Data:** 2026-12-11
* **Decisores:** Usuário
* **Origem:** [spec 127](../../specs/127-padronizar-historico-de-commits/spec.md)

---

## 1. Contexto e problema

O histórico tinha dois formatos de mensagem e vários desvios:

* `fix —`, `refactor —`, `revisão —`, mensagens sem tipo e `experimento — EXP-027 …`;
* 103 commits do subprojeto na notação antiga `Fnn(document-inteligence) [EXP-0NN] …`;
* 15 micro-commits de acompanhamento: ajuste de lint, status do roadmap, complemento de aceite.

Nada conferia a mensagem na hora do commit.

## 2. Critérios

* Nenhum arquivo muda: só mensagens e a junção de vizinhos imediatos da mesma tarefa.
* Os IDs de experimento (`EXP-0NN`) ficam nas mensagens.
* Os commits não são agrupados por data e assuntos diferentes não se misturam.
* Os próximos commits seguem o padrão sem depender de memória.
* Dá para voltar atrás.

## 3. Opções consideradas

* **Só escrever a regra:** nenhum custo, mas o histórico continua misturado e nada impede o próximo desvio.
* **Regra + hook, sem mexer no histórico:** resolve o futuro e deixa o passado como está.
* **Regra + hook + histórico padronizado** (escolhida pelo usuário, escopo "Incluir DI antigo").

## 4. Decisão

* **Padrão** (extraído dos commits recentes, não inventado):
  * no app: `feature — …`, `correção — …`, `docs — …` ou `teste — …`;
  * no subprojeto: `EXP-0NN(document-inteligence) …`, `F-DI-NN.NN(document-inteligence) …` ou
    `docs(document-inteligence) …`.
* **Sem micro-commits:** um ajuste pequeno da mesma tarefa, ainda local, entra no mesmo commit (`--amend`).
* **Hook:** `.githooks/commit-msg`, ativado com `git config core.hooksPath .githooks`. Recusa mensagem fora do padrão
  e coautoria ou assinatura de IA.
* **Histórico:** reconstruído com `git commit-tree` a partir das árvores antigas, num clone descartável.
  * 128 mensagens foram renomeadas e 15 micro-commits unidos ao anterior; de 332 commits ficaram 317.
  * A lista exata está no [anexo da spec](../../specs/127-padronizar-historico-de-commits/anexo-mensagens.md).
  * Ficaram como estavam 12 exceções conhecidas: os 4 marcos `versão 0.N`, os 6 `[contrato-ldf]`, o `[086]` e o
    aceite conjunto dos EXP-008, 009 e 010.
* **Conferências feitas antes do push:** diff vazio contra o histórico antigo; 317 de 317 commits com árvore, autor,
  committer e datas iguais ao commit antigo correspondente (num grupo, ao último do grupo); nenhuma coautoria.
* A `main` passou de `2906b2b` para `5f2873c`. O histórico de antes ficou na branch `backup/historico-original`, no
  GitHub, e no bundle `D:/Leitorum/backups/cdl-historico-antes-da-padronizacao-2026-12-11.bundle`.

## 5. Consequências

* **Positivas:**
  * um formato só por área, e o `git log --oneline` lê como uma lista de entregas;
  * o filtro do subprojeto fica simples: `git log --grep='(document-inteligence)'`.
* **Negativas e custos:**
  * segunda troca de hashes no mesmo dia. O [mapa](../contexto/MAPA-DE-HASHES-2026-12-11.md) agora tem três
    colunas (original, spec 126 e atual), e os `.md` vivos foram atualizados;
  * o ADR-003, a spec 126, `document-intelligence/experiments/` e o código continuam citando hashes da época;
  * branches criados antes precisam de `git rebase --onto <main nova> <base antiga>`;
  * `git commit --no-verify` ainda passa por cima do hook, e só deve ser usado em emergência.
* **Volta atrás:** `git push --force origin backup/historico-original:main`, ou restaurar pelo bundle.
