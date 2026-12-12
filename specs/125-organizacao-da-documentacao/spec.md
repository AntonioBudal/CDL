# Feature Specification: Organização da Documentação do Repositório

**Feature Branch**: `125-organizacao-da-documentacao`

**Created**: 2026-12-11

**Status**: Aprovada em 2026-12-11 ("Aprovo, siga", com todas as recomendações do §7) e implementada no mesmo dia.
Nenhum commit foi reescrito (opção A).

**Desvios da execução** (registrados no aceite):

- A faixa "Situação real (2026-12-11)" foi posta também nos `ROADMAP-0.3` e `0.4`, não só do 0.5 ao 0.9, porque eles
  também têm linhas "NÃO INICIADA" do planejamento original.
- Três links quebrados que já existiam foram corrigidos de passagem: no `ROADMAP-0.5.md`, no `plan.md` da spec 036 e
  no `LEIA-ME-TRANSICAO.md` (o link do `PRIMEIRO-PROMPT` virou trecho de código).
- As cópias idênticas de `caderno-leitura-0.1/docs/` e `caderno-leitura-0.1/specs/` saíram também do disco com o
  `git rm`. O conteúdo está nos lugares canônicos e no histórico do git; `.agents/` e `.specify/` saíram só do índice
  (`--cached`) e continuam no disco.
- A configuração `attribution` foi criada em `~/.claude/settings.json` (o arquivo não existia), com `commit` e `pr`
  vazios e `sessionUrl: false`.

**Input**: pedido do usuário (2026-12-11): organizar a documentação do repositório `AntonioBudal/CDL` seguindo um
padrão já estabelecido, tirar o Claude como contribuidor, avaliar se a pasta `.agents/` vai para o `.gitignore` e
atualizar os roadmaps da parte inicial, que param na 0.5.

---

## 1. Contexto

### O problema

Quem abre o repositório hoje encontra:

* **nenhum README na raiz**: a primeira coisa visível são `LEIA-ME-TRANSICAO.md` (de 15/09/2026, fala em "dez
  tarefas da 0.3 NÃO INICIADAS") e cópias de `ROADMAP-0.3`, `0.4` e `0.5`;
* **regras de estado vencidas** nos arquivos que os agentes leem primeiro:
  * `AGENTS.md` §3: "F01 a F10 da 0.5 estão estritamente NÃO INICIADAS";
  * `.agents/rules/caderno-leitura.md` (regra `always_on` do Antigravity): a mesma frase;
  * `.specify/memory/constitution.md` IV.3: "T01 a T10 da 0.3 estão estritamente NÃO INICIADAS";
  * cabeçalhos dos `ROADMAP-0.5` a `0.9`: "Todas as features … NÃO INICIADAS";
* **cópias divergentes** do mesmo documento em três lugares (raiz, `docs/contexto/` e
  `caderno-leitura-0.1/docs/contexto/`), e as specs 001–016 em dois lugares;
* **a linha `Co-Authored-By: Claude …`** em 248 dos 330 commits (desde `33c293f`, 2026-09-30), o que faz o GitHub
  mostrar o Claude como coautor;
* **a pasta `.agents/`** versionada duas vezes (raiz e `caderno-leitura-0.1/`).

### Estado real do projeto (levantado em 2026-12-11)

Fontes: `git log` (mensagens `versão …`, `feature — …`, `docs — fecho …`), as pastas `specs/`,
`caderno-leitura-0.1/VERSION` (`0.12.0`), `frontend/src/data/versionHistory.ts` (linha do tempo da F0.12.01),
`docs/contexto/HANDOFF.md` e `docs/contexto/ROADMAP-*.md`. Nenhum dado do banco foi lido.

| Roadmap | Tema | Emitido | Fechado | Features | Specs | Situação |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| 0.1 | Base inicial | 2026-09-10 | 2026-09-10 (`485b29a`) | 8 tarefas | — | Fechado |
| 0.2 | Acesso em rede e aparência | 2026-09-15 | 2026-09-15 (`bad8099`) | — | — | Fechado |
| 0.3 | Gestão, visualização e produtividade | 2026-09-15 | 2026-09-19 (`3d7fb06`) | 10 | 001–016 | Fechado |
| 0.4 | Navegação espacial e relações | 2026-09-19 | 2026-09-19 (`89dc0cd`) | 10 | 017–026 (027 **a confirmar**) | Fechado |
| 0.5 | Multiusuário e social | 2026-09-20 | **a confirmar** (último commit 2026-09-26, `82e08c1`) | 10 | 028–039 | Fechado (`versionHistory.ts`) |
| 0.6 | Leitura ativa e presença pública | 2026-09-27 | **a confirmar** (último commit 2026-10-03, `a4a81fe`) | 10 | 040–049 | Fechado |
| 0.7 | A experiência de estudos | 2026-10-03 | **a confirmar** (último commit 2026-10-09, `68e3094`) | 15 | 050–064 | Fechado |
| 0.8 | Curadoria editorial de cada área | 2026-10-10 | **a confirmar** (último commit 2026-10-12, `97f76b7`) | 10 | 065–081 (**mapeamento exato a confirmar**) | Fechado |
| 0.9 | Revisão de interface e estabilização | 2026-10-18 | **a confirmar** | 5 | 082–085 | Fechado em `versionHistory.ts`; F01–F04 concluídas no documento, **F05 "NÃO INICIADA" no documento — a confirmar** se as correções de contraste de 2026-10-29 a cumpriram |
| avulsas | Digitalização, armazenamento, cofre | 2026-10-27 a 10-28 | — | 6 | 086–091 | Entregues "fora do Roadmap 0.9" (RETOMADA) |
| 0.10 | Redesenho, segurança e ergonomia | 2026-11-01 | 2026-11-07 | 10 | 092–102 | Fechado (`0.10.0`) |
| 0.11 | Motores de estudo | 2026-11-09 | 2026-11-14 | 11 | 103–113 | Fechado (`0.11.0`) |
| 0.12 | Comunidade, ecossistema e versões (antigo "1.0") | 2026-11-14 | 2026-11-16 | 10 | 114–123 | Fechado (`0.12.0`) |
| pós-0.12 | Modelo de língua na digitalização | 2026-12-10 | — | 1 | 124 | Entregue (`4179ebc`); **versão a confirmar** (`VERSION` continua `0.12.0`) |
| 0.13–0.16 | Leitor geral (régua, coleta, leitor v1/v2, fórmulas) | 2026-11-16 (v2), 2026-11-20 (v3) | — | — | — | Planejados em `document-intelligence/docs/replanejamento-0.13/08-roadmaps-v3-leitor-geral.md`; trabalho em curso só como experimentos do DI. **Se o 0.13 conta como "em andamento", a confirmar** |

**Divergência com o que se dizia:** a nota "o projeto está na 0.12, sem prazo" ficou para trás. O 0.12 foi fechado
em 2026-11-16 (`443fdbc`, `docs — fecho do Roadmap 0.12`), e o próximo roadmap de produto ainda não foi definido.

---

## 2. User Scenarios & Testing *(mandatory)*

### User Story 1 — Entender o projeto pela página do GitHub (Priority: P1) [MVP]

Como pessoa que abre o repositório, quero um README que diga o que é o Leitorum, como rodar, em que versão está e
onde fica cada documento, para não depender de arquivos de transição antigos.

**Independent Test**: abrir a raiz do repositório e, só pelos links do README, chegar ao estado atual, ao histórico
dos roadmaps, ao fluxo de trabalho e ao subprojeto `document-intelligence/`.

**Acceptance Scenarios**:

1. **Given** a raiz do repositório, **When** a página do GitHub é aberta, **Then** aparece o `README.md` com visão
   geral, como instalar e rodar (`INSTALAR.cmd`, `iniciar.py`), versão atual (lida de `VERSION`) e mapa dos docs.
2. **Given** o `README.md`, **When** se segue o link "Histórico", **Then** o `CHANGELOG.md` lista as versões de
   `0.1.0` a `0.12.0`, no formato Keep a Changelog, com a entrega da spec 124 em "Não lançado".
3. **Given** qualquer link relativo em arquivo `.md` versionado (fora de `document-intelligence/experiments/`),
   **When** o verificador de links roda, **Then** nenhum aponta para arquivo inexistente.

### User Story 2 — Agentes leem regras atuais (Priority: P1)

Como usuário que trabalha com agentes (Claude Code, Antigravity), quero que `AGENTS.md`, a constituição do Spec Kit e
os cabeçalhos dos roadmaps digam o estado real, para que nenhum agente trate features entregues como não iniciadas.

**Acceptance Scenarios**:

1. **Given** o `AGENTS.md`, **When** um agente o lê, **Then** a regra de estado diz que o estado vivo fica no
   `docs/contexto/HANDOFF.md` e que nenhuma feature muda de estado sem ciclo Spec Kit aprovado. Não há mais a frase
   "F01 a F10 da 0.5 NÃO INICIADAS".
2. **Given** a constituição, **When** lida, **Then** a regra IV.3 é a mesma regra geral, com versão `1.1.0` e data.
3. **Given** os `ROADMAP-0.5` a `0.9`, **When** abertos, **Then** um aviso no topo diz a situação real e aponta para
   o `docs/HISTORICO-ROADMAPS.md`. O texto original fica intacto abaixo do aviso.

### User Story 3 — Commits sem o Claude como coautor (Priority: P1)

Como dono do repositório, quero que os commits novos não tragam a linha `Co-Authored-By: Claude`, e quero saber o
custo de limpar os antigos.

**Acceptance Scenarios**:

1. **Given** a regra nova, **When** qualquer agente faz um commit ou abre um PR, **Then** a mensagem não tem
   `Co-Authored-By` de IA nem a linha "Generated with Claude Code".
2. **Given** a regra, **When** se procura onde ela vive, **Then** ela está no `AGENTS.md` §6, no
   `CONTRIBUTING.md`, no `document-intelligence/CLAUDE.md`, no `HANDOFF.md` §2 (que hoje manda pôr a linha) e na
   memória do agente.
3. **Given** os 248 commits antigos, **When** a feature termina, **Then** eles continuam como estão. Reescrever o
   histórico fica fora desta feature e só acontece com aprovação explícita, numa operação própria (§4).

### User Story 4 — `.agents/` fora do Git, sem perder nada (Priority: P2)

**Acceptance Scenarios**:

1. **Given** o `.gitignore` novo, **When** se roda `git status`, **Then** `.agents/` e `caderno-leitura-0.1/.agents/`
   não aparecem, e os arquivos continuam no disco.
2. **Given** um clone novo, **When** alguém quer usar o Antigravity, **Then** o `CONTRIBUTING.md` diz como gerar as
   skills de novo (`specify` com a integração `agy`).

### Edge Cases

* **Testes que leem specs:** `frontend/tests/feature-076-…` e `feature-081-…` abrem `specs/076-…` e `specs/081-…`
  pela raiz. A pasta `specs/` não muda de lugar.
* **Links em specs antigas:** 38 arquivos citam `RETOMADA`, 22 citam `contexto/ROADMAP-`. Todo arquivo movido tem os
  links corrigidos no mesmo commit, e o verificador confere.
* **Cópias divergentes:** antes de apagar uma cópia, a diferença é conferida. Conteúdo que só existe na cópia é
  fundido no destino, nunca perdido (`AMBIENTE-E-VALIDACAO.md`: 226 linhas diferentes; `RETOMADA.md` da raiz: 284
  linhas só nela; `ROADMAP-0.9.md`: a da raiz é a mais nova; spec `004-capas-livros`: difere).
* **Evidências da 0.1:** `LEIA-ME-0.1.md`, `ACEITE-0.1.md`, `VALIDACAO-0.1.md`, `PROMPT-PADRAO.md` e
  `MANIFESTO-SHA256.txt` são citados no histórico como prova com SHA-256. Ficam onde estão.
* **Hashes citados:** 96 linhas em 49 arquivos `.md` citam hashes curtos de commit. Esta feature não reescreve o
  histórico, então eles continuam válidos.

---

## 3. Requirements *(mandatory)*

### Functional Requirements

* **FR-001 README da raiz** (novo): o que é o Leitorum; estrutura das pastas (`caderno-leitura-0.1/`,
  `document-intelligence/`, `specs/`, `docs/`); como instalar e rodar no Windows; versão atual; estado (último
  roadmap fechado, próximo a definir); privacidade (o banco e os backups nunca vão para o Git); mapa dos documentos.
  Sem dados do acervo.
* **FR-002 CHANGELOG.md** (novo), no formato [Keep a Changelog 1.1.0](https://keepachangelog.com/pt-BR/1.1.0/) e
  SemVer, como já define o `ROADMAP-0.12.md`. Uma seção por versão, de `0.1.0` a `0.12.0`, montada a partir do
  `versionHistory.ts` e das tabelas do HANDOFF, com links para as specs. Onde a data de fecho não está registrada,
  usa-se a data do último commit do roadmap, com a nota "(data do último commit)". A seção "Não lançado" traz a
  spec 124.
* **FR-003 CONTRIBUTING.md** (novo): o fluxo real (spec, plano e tarefas juntos em `specs/NNN-*/`, uma aprovação,
  execução até o aceite), testes (`pytest`, `npm test`, `npm run build`; suítes completas a cada 5 features),
  commits (português, `feature — …`, `correção — …`, `docs — …`, 1 feature = 1 commit, **sem coautoria de IA**),
  push só com aprovação, privacidade, e como gerar as skills do Antigravity. Resume e aponta para
  `docs/contexto/FLUXO-SPECKIT.md` e `docs/contexto/CONVENCAO-GIT.md`, sem duplicar o texto deles.
* **FR-004 Histórico dos roadmaps:** `docs/HISTORICO-ROADMAPS.md` ganha as versões 0.5 a 0.12, as entregas avulsas
  (086–091), a spec 124 e os roadmaps planejados 0.13–0.16 (com link para o DI). Usa a tabela do §1. Tudo o que não
  foi confirmado fica marcado "a confirmar com o usuário".
* **FR-005 Regras de estado:** `AGENTS.md` (raiz) §3, §4 e §6, a constituição IV.3 e a seção 2 do
  `HANDOFF.md` passam a dizer o estado e o fluxo reais. O `caderno-leitura-0.1/AGENTS.md` vira um ponteiro curto
  para o da raiz.
* **FR-006 Avisos nos roadmaps antigos:** `ROADMAP-0.5` a `0.9` ganham no topo um bloco
  `> **Situação real (2026-12-11):** …` que aponta para o histórico. O texto original não é reescrito.
* **FR-007 Sem coautoria de IA:** a regra "commits e PRs sem `Co-Authored-By` de IA nem linha de geração" entra no
  `AGENTS.md` §6, no `CONTRIBUTING.md`, no `document-intelligence/CLAUDE.md` (junto da regra de commits), no
  `HANDOFF.md` §2 e numa memória de feedback do agente. Recomenda-se também, fora do repositório, a configuração
  `attribution` do Claude Code nas configurações do usuário (§4).
* **FR-008 `.agents/` fora do Git:** `.gitignore` ganha `.agents/` e `caderno-leitura-0.1/.agents/`, e os arquivos saem
  do índice com `git rm -r --cached`. Nada é apagado do disco.
* **FR-009 Duplicatas:** cada documento fica num lugar só, conforme o inventário (§5), com os links corrigidos.
* **FR-010 Arquivo histórico:** documentos de transição, auditorias, briefings e handoffs concluídos vão para
  `docs/arquivo/`, com um README curto que diz o que cada um foi.
* **FR-011 ADRs do Leitorum:** `docs/adr/` nasce com o mesmo modelo MADR do `document-intelligence/docs/adr/` e duas
  decisões: ADR-001 "Commits sem coautoria de IA" e ADR-002 "Pasta `.agents/` fora do Git".
* **FR-012 Verificador de links:** um script local, fora do Git, confere os links relativos dos `.md` versionados
  antes do commit.

### Success Criteria

* **SC-001** A raiz do repositório tem `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md` e `AGENTS.md`, e nenhum
  `ROADMAP-*.md`, `FLUXO-SPECKIT.md` ou `LEIA-ME-TRANSICAO.md`.
* **SC-002** Nenhum arquivo versionado fora do arquivo histórico diz que features entregues estão "NÃO INICIADAS"
  (conferido com `git grep "NÃO INICIAD"`, revisando caso a caso).
* **SC-003** O verificador de links acha zero links quebrados nos `.md` versionados fora de
  `document-intelligence/experiments/`.
* **SC-004** `git ls-files .agents caderno-leitura-0.1/.agents` sai vazio, e os 22 arquivos continuam no disco.
* **SC-005** O commit da feature e os seguintes não têm `Co-Authored-By`.
* **SC-006** `pytest` do backend, `npm test` e `npm run build` passam (o comentário de fontes do
  `versionHistory.ts` muda, e os testes 076 e 081 leem `specs/`).
* **SC-007** Privacidade: nada do banco, do acervo ou de backups é lido ou citado.

### Fora do escopo

* Reescrever o histórico do Git (§4, opção B). Se o usuário escolher, vira uma operação própria, com aprovação
  explícita.
* Mexer nos experimentos e nos documentos do `document-intelligence/`, além da linha da regra de commits no
  `CLAUDE.md`.
* Mudar código, API, banco ou versão (`VERSION` continua `0.12.0`).
* Traduzir os documentos para inglês.

---

## 4. Tirar o Claude como contribuidor: opções e riscos

O GitHub mostra o Claude como coautor de cada commit com a linha `Co-Authored-By: Claude …` (248 de 330; 230 com
"Opus 5.5", 18 com "Fable 5.1"). Por causa delas, ele aparece entre os contribuidores do repositório.

| | **A. Parar daqui em diante** | **B. Reescrever o histórico** |
| :--- | :--- | :--- |
| O que é | Os commits novos saem sem a linha; os antigos ficam | `git filter-repo` tira a linha das 248 mensagens; `push --force` na `main` |
| Custo | Baixo: regras nos 5 lugares da FR-007 | Alto: ver riscos abaixo |
| Tira o Claude da lista de contribuidores? | **Não.** Os 248 commits antigos continuam com a linha | Sim, quando o GitHub recalcular a lista (pode demorar; não verificado) |
| Risco ao código | Nenhum | Baixo, se for conferido: as árvores (`HEAD^{tree}`) antes e depois têm de ser iguais |
| Reversível | Sim | Só com o backup espelhado feito antes |

**Riscos da opção B:**

1. **Todos os hashes mudam** a partir de `33c293f` (2026-09-30), ou seja, quase todo o histórico. 96 linhas em 49
   documentos citam hashes curtos, e o HANDOFF, as specs e a memória do agente usam esses hashes. Eles teriam de ser
   trocados pelo mapa que o `filter-repo` gera.
2. **Force-push na `main`.** Qualquer clone, worktree (`.claude/worktrees/*`) ou branch remoto
   (`origin/claude/exciting-nobel-7b295a`) fica com um histórico que não bate mais. Branches abertos precisam ser
   levados ou recriados antes.
3. **Commits antigos continuam acessíveis** no GitHub pelo hash direto até a coleta de lixo do próprio GitHub. Para
   apagar de vez, pode ser preciso pedir ao suporte do GitHub (não verificado).
4. **Ferramenta nova:** o `git filter-repo` não vem com o Git. Instalá-lo exige aprovação.

**Recomendação: A**, que é o pedido de fato ("não pôr mais"), sem risco ao histórico já publicado e citado. A
opção B só faz sentido se o objetivo for tirar o Claude da lista de contribuidores. Nesse caso, ela vira uma spec
própria, com espelho de backup em `D:\Leitorum\backups\`, conferência de árvores, troca dos hashes nos documentos
e aprovação explícita do force-push.

**Onde a regra vive** (FR-007):

* no repositório: `AGENTS.md` §6, `CONTRIBUTING.md`, `document-intelligence/CLAUDE.md`, `docs/contexto/HANDOFF.md`
  §2 e o ADR-001;
* fora do repositório: uma memória de feedback do agente e, se o usuário quiser, a configuração `attribution` do
  Claude Code em `~/.claude/settings.json` (commit e PR vazios). A chave é conferida na versão instalada antes de
  mudar.

---

## 5. Inventário dos documentos e destino

Legenda: **manter**, **atualizar**, **mover** (com links corrigidos), **fundir** (conteúdo exclusivo levado ao
destino, depois a cópia sai), **remover** (cópia idêntica; sai do Git), **arquivar** (vai para `docs/arquivo/`),
**ignorar** (sai do Git, fica no disco).

### Raiz

| Documento | Destino | Motivo |
| :--- | :--- | :--- |
| `README.md` | **novo** | Não existe; é a página do GitHub (FR-001) |
| `CHANGELOG.md` | **novo** | Keep a Changelog (FR-002) |
| `CONTRIBUTING.md` | **novo** | Fluxo, testes, commits (FR-003) |
| `AGENTS.md` | **atualizar** | §3 vencido; §4 e §6 diferentes do fluxo real (FR-005, FR-007) |
| `ROADMAP-0.3.md`, `ROADMAP-0.4.md`, `ROADMAP-0.5.md` | **remover** | Idênticos aos de `docs/contexto/` |
| `FLUXO-SPECKIT.md` | **remover** | Idêntico a `docs/contexto/FLUXO-SPECKIT.md` |
| `LEIA-ME-TRANSICAO.md` | **arquivar** | Transição de 15/09/2026 para o Antigravity (3 links) |
| `.gitignore` | **atualizar** | `.agents/` (FR-008) |
| `.agents/` (11 arquivos) | **ignorar** | Ver §6 |
| `.specify/` | **manter** | Modelos, scripts e constituição usados pelo Spec Kit |
| `.specify/memory/constitution.md` | **atualizar** | IV.3 vencido (versão 1.1.0) |

### `docs/`

| Documento | Destino | Motivo |
| :--- | :--- | :--- |
| `docs/README.md` | **novo** | Índice dos documentos |
| `docs/HISTORICO-ROADMAPS.md` | **atualizar** | Vai de 0.1–0.4 para 0.1–0.12 e planejados (FR-004) |
| `docs/CONTEXTO-RENOMEACAO-LEITORUM.md` | **remover** | Idêntico ao de `docs/contexto/`; 0 links |
| `docs/adr/` | **novo** | MADR, como no DI (FR-011) |
| `docs/arquivo/` | **novo** | Documentos históricos (FR-010) |
| `docs/contexto/HANDOFF.md` | **atualizar** | Fonte do estado vivo; cabeçalho de 2026-11-09 e §2 com `Co-Authored-By` |
| `docs/contexto/RETOMADA.md` | **fundir** | 284 linhas só nela (até 2026-10-12). Destino: a `RETOMADA.md` única, ver abaixo |
| `docs/contexto/ROADMAP-0.3` … `0.12` | **manter**; 0.5–0.9 com aviso (FR-006) | 22 links; ficam juntos |
| `docs/contexto/PROJETO.md` | **manter** | Arquitetura e produto (5 links) |
| `docs/contexto/AMBIENTE-E-VALIDACAO.md` | **fundir** | 226 linhas diferentes da cópia do app |
| `docs/contexto/FLUXO-SPECKIT.md` | **atualizar** | Fluxo real (aprovação conjunta) |
| `docs/contexto/CONVENCAO-GIT.md` | **atualizar** | Até 0.5; falta SemVer, `correção — …`, sem coautoria |
| `docs/contexto/TEMAS-E-SISTEMA-VISUAL.md` | **manter** | Guia vivo de interface |
| `docs/contexto/ADMINISTRACAO-RBAC.md`, `COMPARTILHAMENTO-ACL.md`, `SINCRONIZACAO-E-CONCORRENCIA.md`, `PERFIL-E-PRIVACIDADE.md`, `NOTIFICACOES-ATIVIDADE-SOCIAL.md` | **manter** | Arquitetura por área |
| `docs/contexto/CONTEXTO-RENOMEACAO-LEITORUM.md` | **arquivar** | Histórico da troca de nome |
| `docs/contexto/AUDITORIA-INICIAL.md`, `ESTADO-E-DIAGNOSTICO.md` | **arquivar** | Diagnóstico da transição 0.3 (2 links) |
| `docs/contexto/BRIEFING-*.md` (3) | **arquivar** | Briefings de features entregues (0 links) |
| `docs/contexto/handoffs/` (4) | **arquivar** | Handoffs de features entregues (1 link) |

### `caderno-leitura-0.1/`

| Documento | Destino | Motivo |
| :--- | :--- | :--- |
| `AGENTS.md` | **atualizar** | Vira ponteiro para o `AGENTS.md` da raiz |
| `LEIA-ME-0.1.md`, `ACEITE-0.1.md`, `VALIDACAO-0.1.md`, `PROMPT-PADRAO.md`, `MANIFESTO-SHA256.txt` | **manter** | Evidências da 0.1 (histórico) |
| `AVISOS-DE-TERCEIROS.txt`, `motor/README.md`, `exemplos/` | **manter** | Licenças, motor, exemplos |
| `infra-0.3.patch` | **manter** | Citado no histórico como evidência da 0.2 |
| `docs/contexto/RETOMADA.md` | **mover** para `docs/contexto/RETOMADA.md` | É a canônica (o HANDOFF manda atualizá-la), atualizada até 2026-11-16. Recebe as 284 linhas da cópia da raiz numa seção "Sessões até 2026-10-12" (**a confirmar**: fundir ou arquivar a antiga à parte). Os 38 links são corrigidos |
| `docs/contexto/GOOGLE-AUTH-SETUP.md`, `SISTEMA-DE-AMIZADES.md` | **mover** para `docs/contexto/` | Só existem aqui |
| `docs/contexto/ROADMAP-0.9.md` | **remover** | A da raiz é a mais nova (F04 concluída) |
| `docs/contexto/AMBIENTE-E-VALIDACAO.md` | **fundir** no de `docs/contexto/` | Ver acima |
| demais `docs/contexto/*.md` e `docs/CONTEXTO-RENOMEACAO-LEITORUM.md` (17) | **remover** | Idênticos aos de `docs/` |
| `specs/001`–`016` | **remover**, menos a `004` até conferir | 15 idênticas às de `specs/` na raiz; a `004` difere (**a confirmar** qual é a mais nova) |
| `.agents/` (11 arquivos) | **ignorar** | Ver §6 |
| `.specify/` | **ignorar** (**a confirmar**) | Idêntico ao da raiz; só serve se o usuário abrir `caderno-leitura-0.1/` sozinho no Antigravity |

### `document-intelligence/`

| Documento | Destino | Motivo |
| :--- | :--- | :--- |
| `README.md`, `AGENTS.md`, `docs/adr/`, `docs/replanejamento-0.13/`, `docs/*.md` | **manter** | Estrutura própria e já organizada; fora do escopo |
| `CLAUDE.md` | **atualizar** (uma linha) | Regra sem coautoria junto da regra de commits |
| `docs/handoff/` (4 briefings do Leitorum) | **manter** (**a confirmar**: arquivar em `docs/arquivo/`) | São documentos do produto guardados no DI |

### Estrutura final

```
README.md                visão geral, como rodar, estado, mapa
CHANGELOG.md             Keep a Changelog, 0.1.0 a 0.12.0 + Não lançado
CONTRIBUTING.md          fluxo Spec Kit, testes, commits, privacidade
AGENTS.md                regras curtas para agentes
specs/NNN-*/             specs do Leitorum (não muda: testes dependem)
docs/
  README.md              índice
  HISTORICO-ROADMAPS.md  todos os roadmaps, com estado
  adr/                   decisões transversais do Leitorum (MADR)
  contexto/              estado vivo e guias: HANDOFF, RETOMADA, ROADMAP-0.x, PROJETO, AMBIENTE, FLUXO, CONVENÇÃO, arquitetura por área
  arquivo/               transição, auditorias, briefings, handoffs concluídos
caderno-leitura-0.1/     a aplicação, com o README do motor e as evidências da 0.1
document-intelligence/   subprojeto, com README, ADRs e roadmaps próprios
```

O nome `docs/contexto/` fica. Trocá-lo mexeria em links de mais de 60 arquivos, quase todos specs fechadas, sem ganho para quem lê.

---

## 6. Pasta `.agents/`: avaliação

**Conteúdo** (idêntico na raiz e em `caderno-leitura-0.1/`, exceto a regra):

* `skills/speckit-*/SKILL.md` (10 arquivos, 2.447 linhas): comandos do Spec Kit **gerados** pela integração `agy`
  (autor `github-spec-kit`). O `.specify/integrations/agy.manifest.json` guarda o SHA-256 de cada um, e a ferramenta
  `specify` os gera de novo. Não descrevem nada do Leitorum.
* `rules/caderno-leitura.md`: regra `always_on` do Antigravity. Repete as regras de privacidade que já estão no
  `AGENTS.md` e traz o estado vencido ("F01 a F10 da 0.5 NÃO INICIADAS"; a cópia do app ainda diz "T01 a T10").

**Recomendação: ir para o `.gitignore`.** O usuário tem razão: a pasta não ajuda a entender o código.

* As skills são texto de terceiros, regenerável, e não explicam o Leitorum.
* A regra hoje **atrapalha**: faz o Antigravity acreditar que a 0.5 não começou. O que ela tem de útil já está no
  `AGENTS.md`.
* No disco, nada muda: o Antigravity continua lendo a pasta localmente.

**Custo:** num clone novo, o Antigravity fica sem as skills até alguém rodar o `specify` (o `CONTRIBUTING.md` explica).

**Opcional (Clarifications):** reescrever, só no disco, o `rules/caderno-leitura.md` como um ponteiro de três
linhas para o `AGENTS.md`, para o Antigravity parar de ler o estado vencido.

---

## 7. Clarifications

* **Opção do coautor:** A (recomendada) ou B (spec própria, force-push).
* **Configuração `attribution` do Claude Code** nas configurações do usuário: aplicar junto (recomendado) ou só as
  regras escritas.
* **Datas de fecho de 0.5 a 0.9** e **F05 do 0.9:** usar "data do último commit" e "a confirmar" (recomendado), ou o
  usuário informa.
* **Spec 124:** fica em "Não lançado" no CHANGELOG (recomendado) ou ganha uma versão (`0.12.1`?).
* **0.13:** "planejado, experimentos em curso no DI" (recomendado) ou "em andamento".
* **RETOMADA antiga da raiz:** fundir numa seção da canônica (recomendado) ou arquivar à parte.
* **`caderno-leitura-0.1/.specify/`:** ignorar (recomendado) ou manter, se o usuário abre a pasta do app sozinha
  no Antigravity.
* **Regra local do Antigravity:** reescrever como ponteiro (recomendado) ou deixar como está.
* **`document-intelligence/docs/handoff/`:** manter (recomendado nesta feature) ou arquivar.
