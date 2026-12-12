# Feature Specification: Tags e Releases das versões

**Feature Branch**: `128-tags-e-releases-das-versoes`

**Created**: 2026-12-12

**Status**: Aprovada em 2026-12-12 ("Approve as recommended": T1, todas as 12 versões, e R1, *tags* e notas em
arquivos, *Releases* pela página do GitHub).

**Input**: pedido do usuário (2026-12-11, "depois vamos criar um spec para organização de commits"). A convenção,
o hook e o histórico padronizado já foram feitos pela [spec 127](../127-padronizar-historico-de-commits/spec.md)
([ADR-004](../../docs/adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)). Esta spec cuida só do que ficou
de fora: **marcar as versões no Git**.

---

## 1. Contexto

* O repositório não tem nenhuma *tag* (`git tag` vazio) e nenhuma *Release* no GitHub.
* O `CHANGELOG.md` tem 12 versões, de 0.1.0 a 0.12.0. A versão vive em `caderno-leitura-0.1/VERSION` desde a
  F0.12.01 (SemVer).
* Hoje não dá para abrir o código "como era na 0.9" sem procurar o commit à mão.

O fim de cada versão está marcado de jeitos diferentes:

| Versões | Como o fim aparece no histórico | Precisão |
| :--- | :--- | :--- |
| 0.1–0.4 | um commit `versão 0.x — …` cada | exata |
| 0.5–0.8 | só a data no `CHANGELOG` ("último commit") | aproximada: o último commit fora do DI naquela data |
| 0.9 | data no `CHANGELOG` (2026-10-24), mas as specs 086–091, listadas na 0.9, entraram até 2026-10-27 | aproximada; a 0.10 começou antes do fim da 0.9 (roadmaps sobrepostos) |
| 0.10–0.12 | commits `docs — fecho do lote 2 do 0.10`, `docs — fecho do Roadmap 0.11` e `docs — fecho do Roadmap 0.12` | exata |

## 2. User Stories

### US1 — Abrir o código de uma versão (P1)

Como usuário, quero escolher uma versão na lista de *tags* do GitHub e ver o código daquele ponto.

**Aceite:**
* 12 *tags* anotadas `v0.1.0` … `v0.12.0`, cada uma no commit da tabela do plano;
* a mensagem de cada *tag* é a seção da versão no `CHANGELOG.md`, mais uma linha dizendo se o ponto é exato ou
  aproximado e por quê;
* `git checkout v0.9.0` funciona.

### US2 — Notas de cada versão no GitHub (P2)

Como usuário, quero a página *Releases* do repositório com as notas de cada versão.

**Aceite:** uma *Release* por *tag*, com o mesmo texto da mensagem da *tag* (§4, decisão R).

### US3 — Próximas versões já saem marcadas (P3)

**Aceite:** o `CONVENCAO-GIT.md` e o `CONTRIBUTING.md` dizem que o fecho de cada versão cria a *tag* `vX.Y.Z`
anotada no commit de fecho, com a seção do `CHANGELOG`.

## 3. Requisitos

* **FR-001** As 12 *tags* são anotadas (`git tag -a`) e apontam para commits da `main`.
* **FR-002** Nenhum commit muda: `git rev-parse main` igual antes e depois.
* **FR-003** O texto das *tags* vem do `CHANGELOG.md`, que não é editado por esta spec (só ganha uma linha em
  "Não lançado").
* **FR-004** As *tags* aproximadas (0.5–0.9) dizem isso na mensagem e na *Release*.
* **FR-005** O push das *tags* (`git push origin --tags`) e a criação das *Releases* só acontecem com o aceite
  do usuário.
* **FR-006** A regra para as próximas versões entra no `CONVENCAO-GIT.md` e no `CONTRIBUTING.md`.

## 4. Decisões para o usuário (recomendação primeiro)

| # | Opção recomendada | Alternativa |
| :--- | :--- | :--- |
| **T** | **T1:** as 12 versões, com 0.5–0.9 marcadas como aproximadas | T2: só as 7 com fim exato (0.1–0.4 e 0.10–0.12) |
| **R** | **R1:** *tags* agora e as notas prontas em arquivos (`docs/releases/vX.Y.Z.md`); as *Releases* são criadas pela página do GitHub, colando cada arquivo (o `gh` não está instalado nesta máquina) | R2: instalar o GitHub CLI (`gh`, download a aprovar) e criar as 12 *Releases* por comando; R3: só *tags*, sem *Releases* |

## 5. Critérios de sucesso

* **SC-001** `git tag -l 'v*'` lista 12 *tags* (ou 7 na T2), cada uma no commit da tabela.
* **SC-002** `git rev-parse main` igual antes e depois.
* **SC-003** Depois do push, `git ls-remote --tags origin` lista as mesmas *tags* com os mesmos alvos.
* **SC-004** Nenhum link quebrado nos `.md` alterados.

## 6. Fora do escopo

* Mudar mensagens, commits ou o `CHANGELOG` (spec 127 já padronizou).
* Pacotes, binários ou instaladores anexados às *Releases*.
* *Tags* para os experimentos do `document-intelligence/`.
