# Feature Specification: Reescrita do histórico para tirar o Claude dos contribuintes

**Feature Branch**: `126-reescrita-do-historico-sem-coautoria`

**Created**: 2026-12-11

**Status**: Aprovada em 2026-12-11 ("Aprovo, siga", com as três recomendações do §5) e implementada no mesmo dia.
A `main` passou de `8bd4798` para `23c8707`.

**Desvio da execução:** 9 arquivos de código (`.py`) citam hashes antigos em comentários. A troca da FR-008 ficou
só nos `.md`, como a spec diz; esses comentários se resolvem pelo mapa.

**Input**: pedido do usuário (2026-12-11, depois do merge do PR #1): "remova o claude de contribuintes na tela inicial
do repositório".

---

## 1. Contexto

A tela inicial de `AntonioBudal/CDL` mostra **Contributors (2)**: o usuário e o Claude. Levantamento na `main`
(`8bd4798`):

| Item | Valor |
| :--- | :--- |
| Commits na `main` | 331 |
| Autor e committer | o usuário nos 331 (nenhum commit tem o Claude como autor) |
| Commits com `Co-Authored-By: Claude …` | 248 (230 "Opus 5.5", 18 "Fable 5.1"), o primeiro é `33c293f` (2026-09-30) |
| Linhas "Generated with" em mensagens | 0 |
| Commits cujo hash muda na reescrita | 303 (de `33c293f` até a ponta; os 28 anteriores ficam iguais) |
| Commits assinados | 0 |
| Arquivos `.md` que citam hashes curtos | 59 (27 em `document-intelligence/experiments/`, 17 em `specs/`, 10 em `docs/`, 5 no resto do DI) |
| Outras branches com a história antiga | `claude/pensive-merkle-574558` (sessão do EXP-062, 2 commits além de `a50029e`), `claude/exciting-nobel-7b295a` (local e no GitHub, sem nada além da `main`) |

O Claude aparece só por causa da linha `Co-Authored-By`: o GitHub conta coautores como contribuintes. A spec 125
escolheu a opção A (parar daqui em diante, sem reescrever). Este pedido muda essa decisão para a **opção B** do §4
da spec 125: reescrever as mensagens dos commits antigos e forçar o push da `main`.

## 2. User Scenarios & Testing *(mandatory)*

### User Story 1 — Só o usuário nos contribuintes (Priority: P1) [MVP]

Quem abre a página do repositório vê só o usuário em Contributors.

**Acceptance Scenarios**:

1. **Given** a `main` reescrita no GitHub, **When** o GitHub recalcula a lista, **Then** Contributors mostra só o
   usuário.
2. **Given** a `main` reescrita, **When** se roda `git log origin/main --format=%B | grep -ci "co-authored-by"`,
   **Then** o resultado é 0.

### User Story 2 — Nada do conteúdo muda (Priority: P1)

A reescrita troca só mensagens. Código, documentos, autores e datas ficam idênticos.

**Acceptance Scenarios**:

1. **Given** a `main` antiga e a nova, **When** se compara a árvore (`tree`) de cada commit, um a um, **Then** as 331
   árvores são iguais.
2. **Given** a `main` nova, **When** se compara autor, e-mail e datas de autor e de committer com a antiga, **Then**
   são iguais em todos os commits.

### User Story 3 — Dá para voltar atrás (Priority: P1)

**Acceptance Scenarios**:

1. **Given** a reescrita feita, **When** algo der errado, **Then** um bundle com todas as refs antigas, guardado em
   `D:/Leitorum/backups/`, restaura a história anterior com um `git push --force`.

### User Story 4 — Referências antigas continuam achando o commit (Priority: P2)

Documentos citam commits por hash curto (ex.: "fechado em `443fdbc`").

**Acceptance Scenarios**:

1. **Given** um documento que cita um hash antigo, **When** alguém procura esse hash, **Then** acha o hash novo no
   mapa versionado `docs/contexto/MAPA-DE-HASHES-2026-12-11.md`.
2. **Given** os documentos vivos fora de `document-intelligence/experiments/`, **When** a reescrita termina, **Then**
   os hashes antigos citados neles foram trocados pelos novos.

### Edge Cases

- **Sessões com branches antigas:** `pensive-merkle` (EXP-062 pausado) e `exciting-nobel` não são reescritas aqui.
  Ao trazer a `main` nova, cada uma faz `git rebase --onto <main nova> a50029e` (os commits próprios passam para a
  história nova). As instruções vão para a nota compartilhada e para o HANDOFF.
- **`.agents/` e `.specify/` nessas branches:** ainda estão no git lá. O rebase ou merge apaga do disco: copiar antes,
  como no checkout principal.
- **Cache do GitHub:** a lista de contribuintes pode levar horas para mudar. Se o Claude continuar lá depois de 24 h, o
  caminho é pedir ao suporte do GitHub que limpe o cache de contribuintes do repositório.
- **PR #1:** a página do PR continua mostrando o commit antigo `8bd4798` (o GitHub guarda a ref do PR). Isso não conta
  para Contributors.
- **Commits antigos acessíveis por hash:** o GitHub mantém commits órfãos acessíveis pela URL até a coleta de lixo do
  servidor. Não aparecem em listas nem em Contributors.
- **Experimentos do DI:** `document-intelligence/experiments/` não é tocado (regra do projeto). Os 27 arquivos de lá
  ficam com os hashes antigos; o mapa resolve.

## 3. Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Antes de tudo, um bundle com todas as refs do repositório local (`git bundle create … --all`) em
  `D:/Leitorum/backups/`, verificado com `git bundle verify`.
- **FR-002**: A reescrita roda num clone descartável no diretório temporário, nunca no checkout principal nem nos
  worktrees das sessões.
- **FR-003**: Só a `main` é reescrita. A mudança é apagar as linhas `Co-Authored-By:` cujo e-mail é
  `noreply@anthropic.com` e as linhas em branco que sobrarem no fim da mensagem. Nenhuma outra linha muda.
- **FR-004**: Autor, committer e datas são preservados (`git filter-branch --msg-filter` já preserva).
- **FR-005**: Verificação antes do push: árvores iguais commit a commit (SC-002), metadados iguais (SC-003), zero
  `Co-Authored-By` (SC-001), 331 commits.
- **FR-006**: Push com `--force-with-lease=main:8bd4798`, que recusa se a `main` do GitHub tiver andado.
- **FR-007**: Mapa `docs/contexto/MAPA-DE-HASHES-2026-12-11.md` com hash antigo → hash novo dos 303 commits (curto e
  completo), versionado.
- **FR-008**: Em um commit novo depois da reescrita, os hashes antigos citados nos `.md` vivos (raiz, `docs/`,
  `specs/`, `document-intelligence/` fora de `experiments/`) são trocados pelos novos. `docs/arquivo/` e os diários
  históricos também, porque a troca é mecânica e não muda o sentido.
- **FR-009**: Regras atualizadas: ADR-003 (MADR) registra a reescrita e substitui a parte "o histórico não é
  reescrito" do ADR-001; `AGENTS.md`, `CONTRIBUTING.md`, `CONVENCAO-GIT.md`, `HANDOFF.md` e o índice de ADRs passam a
  dizer que o histórico foi limpo em 2026-12-11; memória `commits-sem-coautoria` atualizada.
- **FR-010**: A `main` local do checkout principal e a branch deste worktree passam para a história nova sem mexer no
  disco (as árvores são iguais, então basta mover a ref).
- **FR-011**: A sessão do EXP-062 recebe, pela nota compartilhada, o aviso e o comando de rebase. Nenhuma branch de
  outra sessão é reescrita ou apagada.

### Success Criteria

- **SC-001**: `git log origin/main --format=%B | grep -ci "co-authored-by"` = 0.
- **SC-002**: Para cada par (antigo, novo) do mapa, `git rev-parse <antigo>^{tree}` = `git rev-parse <novo>^{tree}`.
- **SC-003**: `git log --format='%an%ae%ad%cn%ce%cd'` igual nas duas histórias.
- **SC-004**: Contributors na página do repositório mostra só o usuário (pode levar horas; conferido no fechamento e,
  se preciso, depois).
- **SC-005**: Bundle verificado em `D:/Leitorum/backups/`.
- **SC-006**: Verificador de links sem quebras novas.

### Fora do escopo

- Reescrever branches de outras sessões, apagar a branch `claude/exciting-nobel-7b295a` do GitHub, mexer em
  `document-intelligence/experiments/`.
- Mudar código, banco, versão do app.

## 4. Riscos

| Risco | Efeito | Mitigação |
| :--- | :--- | :--- |
| Push forçado errado | Perder commits | Bundle verificado antes; `--force-with-lease` com o hash esperado |
| Sessões com a história antiga | Merge com commits duplicados | Rebase `--onto` documentado; nenhuma branch alheia é reescrita |
| Hashes citados ficam velhos | Referência quebrada | Mapa versionado e troca nos documentos vivos |
| Cache do GitHub | Claude continua na lista por um tempo | Esperar; se passar de 24 h, pedido ao suporte |
| Pasta `.agents/` apagada em outra branch | Perda local | Cópia antes do rebase, como no checkout principal |

## 5. Clarifications

Recomendação em cada ponto; a aprovação vale para todas, salvo indicação.

1. **Trocar os hashes nos documentos vivos (FR-008)?** Recomendo **sim**, fora de `document-intelligence/experiments/`.
2. **Reescrever também a `claude/exciting-nobel-7b295a` do GitHub?** Recomendo **não**: é de outra sessão e não conta
   para Contributors (o GitHub calcula pela branch padrão).
3. **Onde fica o bundle?** Recomendo `D:/Leitorum/backups/cdl-historico-antes-da-reescrita-2026-12-11.bundle`.
