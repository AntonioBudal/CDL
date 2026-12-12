# Feature Specification: Padronizar o histórico de commits

**Feature Branch**: `127-padronizar-historico-de-commits`

**Created**: 2026-12-11

**Status**: Aprovada em 2026-12-11 ("Aprovo, siga"), escopo "Incluir DI antigo", e implementada no mesmo dia. A `main` do
GitHub passou de `2906b2b` para `5f2873c` (317 commits); SC-001 a SC-006 conferidos. Desvio: durante a execução a
sessão do EXP-062 juntou 3 commits locais à `main` (`43ec848`, `55c9bff`, `6664606`, ainda não publicados); eles foram
recriados sobre a história nova com as mesmas árvores, autores, datas e mensagens (`0583694`, `be17358`, `983aa2a`)
e entraram no mapa. As respostas das Clarifications ficaram como recomendado.

**Input**: pedido do usuário (2026-12-11), em três etapas: diagnóstico (feito, em [diagnostico.md](diagnostico.md)),
regra para os próximos commits e execução com branch de segurança, só depois do "aprovo".

---

## 1. Contexto

O padrão atual de mensagens está descrito no [diagnóstico](diagnostico.md) §1:

* app: `feature — …`, `correção — …`, `docs — …` e `teste — …`;
* DI: `EXP-0NN(document-inteligence) …`, `F-DI-NN.NN(document-inteligence) …` e `docs(document-inteligence) …`.

Dos 332 commits da `main` (`2906b2b`):

* 25 estão fora de qualquer padrão;
* 103 usam a notação antiga do DI, `Fnn(document-inteligence) [EXP-0NN] …`;
* há 15 pares de micro-commits de acompanhamento.

O escopo aprovado pelo usuário é **"Incluir DI antigo"**: reescrever esses 128 commits e unir os 15 pares. Os
acentos só mudam onde o assunto já é reescrito por outro motivo.

## 2. User Scenarios & Testing *(mandatory)*

### User Story 1 — Histórico legível num padrão só (Priority: P1) [MVP]

**Acceptance Scenarios**:

1. **Given** a `main` nova, **When** se lê `git log --oneline`, **Then** todo commit segue o padrão do §1, exceto as
   exceções listadas: os 4 marcos `versão 0.N`, os 6 `[contrato-ldf]`, o `[086]` e o aceite conjunto
   dos EXP-008, 009 e 010.
2. **Given** um commit do DI com um experimento, **When** se lê o assunto, **Then** o `EXP-0NN` vem no começo, e
   a fase antiga `Fnn` continua no texto.

### User Story 2 — Nenhuma linha de código muda (Priority: P1)

**Acceptance Scenarios**:

1. **Given** `backup/historico-original` e `cleanup/padronizar-commits`, **When** se roda `git diff` entre elas,
   **Then** a saída é vazia.
2. **Given** cada commit novo, **When** se compara a árvore com a do commit antigo correspondente, **Then** são
   iguais. Num grupo, a comparação é com o último commit do grupo.

### User Story 3 — Rastreabilidade mantida (Priority: P1)

**Acceptance Scenarios**:

1. **Given** um hash citado em qualquer época, **When** se procura no mapa de hashes, **Then** se acha o hash atual.
   Isso vale para o hash original, para o hash da spec 126 e para o hash de um micro-commit unido, que leva ao commit
   que o absorveu.
2. **Given** uma mensagem antiga com `EXP-0NN`, **When** ela é reescrita, **Then** o ID continua nela.

### User Story 4 — Próximos commits no padrão (Priority: P2)

**Acceptance Scenarios**:

1. **Given** o hook `.githooks/commit-msg` ativo, **When** alguém tenta commitar `fix: algo` ou com `Co-Authored-By`
   de IA, **Then** o commit é recusado com uma mensagem que mostra o padrão.
2. **Given** uma mensagem no padrão, ou `Merge …`, `Revert …`, `fixup! …` ou `squash! …`, **When** se commita,
   **Then** o hook aceita.

### Edge Cases

- **Datas:** o commit que absorve um micro-commit fica com o autor e as datas do principal. As datas do micro-commit
  ficam registradas no mapa.
- **Corpo das mensagens:** só a primeira linha muda. Num grupo, o corpo do micro-commit é acrescentado ao corpo do
  principal, se existir.
- **Branch do EXP-062:** precisa de um novo `rebase --onto`. Ele é feito aqui, com o mesmo cuidado de hoje: commit
  temporário, cópia de `.agents/` e `.specify/`, e conferência byte a byte.
- **Hook nos worktrees:** `core.hooksPath` vale para o repositório inteiro, também para as outras sessões. As
  mensagens delas (`EXP-062(document-inteligence) …`, `docs(document-inteligence) …`) passam pelo hook.

## 3. Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Antes de tudo, a branch local `backup/historico-original` aponta para `2906b2b`, e um bundle novo com
  todas as refs vai para `D:/Leitorum/backups/`.
- **FR-002**: A branch `cleanup/padronizar-commits` é construída com `git commit-tree`, commit a commit, a partir das
  árvores antigas. O resultado é linear: a história não tem merges.
  - Cada commit fora dos grupos recebe a mesma árvore, o mesmo autor, as mesmas datas e a mensagem do
    [anexo](anexo-mensagens.md).
  - Cada grupo vira um commit, com a árvore do último commit do grupo e o autor, as datas e a mensagem do
    principal.
- **FR-003**: Mensagens novas exatamente as do [anexo](anexo-mensagens.md). Nenhuma outra muda.
- **FR-004**: Conferências antes de publicar:
  - `git diff backup/historico-original cleanup/padronizar-commits` vazio;
  - árvores iguais par a par;
  - 317 commits;
  - nenhuma coautoria de IA;
  - todo assunto passa pelo hook, menos as exceções do US1.
- **FR-005**: A `cleanup/padronizar-commits` vira a `main` no GitHub, com `push --force-with-lease=main:2906b2b`. A
  `backup/historico-original` também vai para o GitHub, para guardar a história anterior.
- **FR-006**: O mapa `docs/contexto/MAPA-DE-HASHES-2026-12-11.md` passa a ter três colunas: original, spec 126 e
  atual. Os micro-commits unidos apontam para o commit que os absorveu.
- **FR-007**: Os hashes citados nos `.md` vivos são trocados de novo, com o mesmo critério da spec 126:
  `document-intelligence/experiments/` e código ficam de fora.
- **FR-008**: Regra escrita nos lugares onde as regras de commit vivem:
  - `AGENTS.md` §6 e `docs/contexto/CONVENCAO-GIT.md` recebem o padrão e a regra de não fazer micro-commit: ajuste
    pequeno da mesma tarefa, ainda local, entra no mesmo commit (`--amend` ou stage único), sem misturar assuntos;
  - `document-intelligence/CLAUDE.md` recebe uma linha apontando para eles.
- **FR-009**: `.githooks/commit-msg` versionado e ativado com `git config core.hooksPath .githooks`. O `CONTRIBUTING`
  diz como ativar.
- **FR-010**: Os documentos (FR-006 a FR-009, ADR-004, CHANGELOG, HANDOFF com o próximo número livre 128) vão num
  commit `docs — padrão de commits e histórico padronizado`, já validado pelo hook.
- **FR-011**: A `main` local do checkout principal e a branch `pensive-merkle` passam para a história nova sem perder
  nada do disco.

### Success Criteria

- **SC-001**: `git diff backup/historico-original cleanup/padronizar-commits` vazio.
- **SC-002**: 317 commits na `cleanup/padronizar-commits` (332 − 15).
- **SC-003**: árvores iguais par a par, conforme o FR-002.
- **SC-004**: todo assunto da `main` nova passa pelo hook, menos as 12 exceções do US1.
- **SC-005**: o hook recusa `fix: x`, `feature - x` (hífen) e `Co-Authored-By: Claude …`, e aceita as formas do
  US4.
- **SC-006**: o verificador de links fica sem quebras novas.

### Fora do escopo

- Correção geral de acentos (cerca de 30 commits que não entram por outro motivo).
- Os 8 commits do DI sem um experimento só, e os 4 marcos `versão 0.N`.
- Reordenar commits ou unir commits que não sejam vizinhos imediatos.

## 4. Riscos

| Risco | Mitigação |
| :--- | :--- |
| Segunda reescrita no mesmo dia confunde referências | Mapa com três colunas; hashes trocados nos documentos vivos |
| Perder trabalho | `backup/historico-original` local e no GitHub, mais o bundle no D: |
| Hook bloquear commit legítimo de outra sessão | Regex cobre as formas usadas hoje; `git commit --no-verify` continua existindo para emergência (registrado no CONTRIBUTING) |
| Tipo novo mal escolhido nos 12 commits do app | Lista no anexo, aprovada junto com esta spec |

## 5. Clarifications

1. **Grupo 16 (`3c4b1e5` + `3a2cf72`, dois `fix`)?** Recomendo **não unir**: podem ser dois defeitos. Os dois só
   são renomeados para `correção —`.
2. **`backup/historico-original` no GitHub?** Recomendo **sim**: é a garantia de volta fora desta máquina.
3. **Tipos novos dos 12 commits do app** (anexo): `refactor`, `melhoria`, `identidade` e `revisão` viram
   `feature`; `fix` e os ajustes viram `correção`; "remover …" vira `feature — remove …`. Recomendo como está no
   anexo.
