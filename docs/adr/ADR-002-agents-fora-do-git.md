# ADR-002: Pasta `.agents/` fora do Git

* **Status:** ACCEPTED
* **Data:** 2026-12-11
* **Decisores:** Usuário, por proposta do agente
* **Origem:** [spec 125](../../specs/125-organizacao-da-documentacao/spec.md), §6

---

## 1. Contexto e problema

A pasta `.agents/` estava versionada duas vezes, na raiz e em `caderno-leitura-0.1/`, com 11 arquivos em cada:

* `skills/speckit-*/SKILL.md` (10 arquivos, 2.447 linhas): comandos do Spec Kit **gerados** pela integração `agy`
  do Antigravity. O `.specify/integrations/agy.manifest.json` guarda o SHA-256 de cada um, e a ferramenta
  `specify` os gera de novo. Não descrevem nada do Leitorum.
* `rules/caderno-leitura.md`: regra sempre ativa do Antigravity. Repetia as regras de privacidade do `AGENTS.md` e
  dizia que as features da 0.5 (na cópia do app, as tarefas da 0.3) estavam "NÃO INICIADAS", quando o projeto já
  tinha fechado o 0.12.

O usuário avaliou que a pasta não ajuda a entender o código.

## 2. Critérios

* O repositório explica o Leitorum, e não ferramentas de terceiros.
* Nenhum agente deve ler um estado vencido.
* Nada se perde no disco.

## 3. Opções consideradas

### Opção A: manter versionada e atualizar a regra

* **A favor:** um clone novo já vem pronto para o Antigravity.
* **Contra:** 22 arquivos de texto gerado no repositório; a regra precisaria ser mantida em dia em dois lugares.

### Opção B: tirar do Git e ignorar

* **A favor:** o repositório fica só com o que é do projeto; as regras ficam num lugar só, o `AGENTS.md`.
* **Contra:** num clone novo, é preciso gerar as skills com o `specify`.

## 4. Decisão

Escolhida a **Opção B**. As pastas saíram do índice com `git rm -r --cached` e entraram no `.gitignore`. Os
arquivos continuam no disco. A regra local do Antigravity foi reescrita, só no disco, como um ponteiro para o
`AGENTS.md`. Pelo mesmo motivo, a cópia `caderno-leitura-0.1/.specify/`, idêntica à da raiz, também saiu do Git.

## 5. Consequências

* **Positivas:** o repositório fica menor e sem estado vencido; o Antigravity continua funcionando nesta máquina.
* **Negativas e custos:** num clone novo, o Antigravity fica sem as skills até alguém rodar o `specify`
  (`CONTRIBUTING.md` §7).
* **Onde a decisão está aplicada:** `.gitignore`, `CONTRIBUTING.md` §7.
