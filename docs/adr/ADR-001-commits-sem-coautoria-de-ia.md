# ADR-001: Commits e PRs sem coautoria de IA; o histórico anterior não é reescrito

* **Status:** ACCEPTED para os commits novos. A parte "o histórico anterior não é reescrito" foi SUPERSEDED por
  [ADR-003](ADR-003-reescrita-do-historico-sem-coautoria.md) em 2026-12-11.
* **Data:** 2026-12-11
* **Decisores:** Usuário, por proposta do agente
* **Origem:** [spec 125](../../specs/125-organizacao-da-documentacao/spec.md), §4

---

## 1. Contexto e problema

De 2026-09-30 (`2349e77`) até 2026-12-11, os commits feitos com agentes levavam a linha
`Co-Authored-By: Claude …`: 248 dos 330 commits (230 com "Opus 5.5" e 18 com "Fable 5.1"). Por causa dela, o
GitHub mostra o Claude como coautor de cada um desses commits e na lista de contribuidores do repositório. A regra
de pôr a linha estava no `docs/contexto/HANDOFF.md` §2. O usuário pediu para tirar o Claude como contribuidor.

O histórico inteiro já está publicado em `origin/main`, e documentos e specs citam hashes curtos de commit (96
linhas em 49 arquivos `.md`).

## 2. Critérios

* Não arriscar o histórico publicado nem as referências a ele.
* Custo baixo e efeito imediato nos commits novos.
* Reversível.

## 3. Opções consideradas

### Opção A: parar de pôr a linha daqui em diante

* **Descrição:** regra nova nos lugares onde vivem as instruções de commit; os commits antigos ficam como estão.
* **A favor:** custo baixo, sem risco, reversível.
* **Contra:** o Claude **continua** na lista de contribuidores, por causa dos 248 commits antigos.

### Opção B: reescrever o histórico

* **Descrição:** `git filter-repo` tira a linha das mensagens, e a `main` é enviada com `push --force`.
* **A favor:** tira o Claude da lista de contribuidores quando o GitHub a recalcular.
* **Contra:**
  * muda o hash de quase todos os commits, e as 96 citações teriam de ser trocadas;
  * clones, worktrees e branches remotos deixam de bater com a `main`;
  * os commits antigos seguem acessíveis pelo hash no GitHub até a coleta de lixo dele, o que pode exigir pedido
    ao suporte;
  * exige uma ferramenta nova (`git filter-repo`).

## 4. Decisão

Escolhida a **Opção A**. Ela atende o pedido ("não pôr mais") sem tocar no histórico publicado. A opção B continua
possível. Se o objetivo passar a ser tirar o Claude da lista de contribuidores, ela vira uma spec própria, com
espelho de backup, conferência de que as árvores (`HEAD^{tree}`) não mudam, troca dos hashes nos documentos e
aprovação explícita do force-push.

## 5. Consequências

* **Positivas:** commits novos sem coautoria de IA; nenhum hash muda.
* **Negativas e custos:** o Claude segue listado como contribuidor pelos commits anteriores a 2026-12-11.
* **Onde a decisão está aplicada:**
  * `AGENTS.md` §6, `CONTRIBUTING.md` §3, `docs/contexto/CONVENCAO-GIT.md`, `docs/contexto/HANDOFF.md` §2 e
    `document-intelligence/CLAUDE.md`;
  * fora do repositório: a memória do agente e a configuração de atribuição do Claude Code nas configurações do
    usuário.
