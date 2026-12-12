# Diagnóstico do histórico de commits (Etapa 1, só leitura)

**Data**: 2026-12-11 | **Base**: `origin/main` em `2906b2b`, 332 commits | **Status**: Etapa 1 da spec 127, já executada.
Os hashes são os da época; o hash atual de cada um está no [mapa](../../docs/contexto/MAPA-DE-HASHES-2026-12-11.md).

---

## 1. Padrão atual (extraído dos 50 commits mais recentes)

Duas famílias, sempre em português, assunto numa linha só, sem ponto final, sem coautoria:

| Família | Forma | Exemplos reais |
| :--- | :--- | :--- |
| App (Leitorum) | `<tipo> — <descrição curta>`; tipo ∈ `feature`, `correção`, `docs`, `teste` | `feature — modelo de língua na digitalização` · `correção — lint do parser da exportação` · `docs — fecho do Roadmap 0.12` |
| Subprojeto DI | `<ID>(document-inteligence) <descrição>`; ID ∈ `EXP-0NN[letra]`, `F-DI-NN.NN`, `docs` | `EXP-061(document-inteligence) spec do leitor só APPROVED …` · `F-DI-13.01(document-inteligence) ferramenta de caixas e linhas` · `docs(document-inteligence) estratégia de dados v3 aprovada` |

Regras implícitas que os commits recentes seguem:

* travessão `—` (não hífen) depois do tipo, tipo em minúsculas, acentuação correta;
* no DI, cada experimento tem em geral **dois** commits: a spec (`… spec do …`) e o resultado, com o achado depois
  de dois-pontos (`…: o motor fica como está`). Spec e resultado são etapas distintas e **não** são micro-commits;
* a feature leva junto, no mesmo commit, a atualização do roadmap/HANDOFF dela;
* o ID do experimento vem no começo, nunca entre colchetes.

## 2. Classificação dos 332 commits

| Classe | Qtde | O que é |
| :--- | ---: | :--- |
| Já no padrão | 185 | `feature —` (98), `correção —` (22), `docs —` (30), `teste —` (1), `EXP-…(…)` (27), `F-DI-…(…)` (4), `docs(…)` (3); 6 deles são micro-commits dos grupos do §3 |
| Marcos 0.1–0.4 | 4 | `versão 0.N — …`: são os commits consolidados por roadmap que o `AGENTS.md` §6 manda manter. **Não tocar** |
| Fora do padrão (app) | 12 | `fix —` (3), `refactor —` (2), `melhoria —` (1), `identidade —` (1), `revisão —` (2), sem tipo (3) |
| Fora do padrão (DI, antigo) | 13 | `experimento — EXP-027 …` (9), `doc-intelligence — …` (4) |
| DI em notação antiga `Fnn(document-inteligence) [EXP-0NN] …` | 118 | 103 com o EXP no texto, 9 sem EXP do EXP-001 (8 só com arquivos de `experiments/EXP-001/`; `58ab31a` pela sequência, **a confirmar**), 6 sem experimento (`[contrato-ldf]` ×5, `[086]` ×1) |
| Micro-commits de acompanhamento | 15 grupos (+1 a confirmar) | ver §3 |
| Assuntos sem acento | 40 | sobreposto às classes acima (ex.: `permissoes`, `cabecalho`, `analitica`) |

## 3. (a) Micro-commits a unir (`fixup`/`squash`)

Critério usado: commit **imediatamente seguinte**, da **mesma tarefa**, com poucas linhas e a mesma natureza (o
acompanhamento corrige ou completa o anterior). Nenhum grupo cruza datas por conveniência, mistura assuntos ou
reordena commits.

| # | Commit principal | Micro-commit (vai para dentro) | Tamanho do micro |
| ---: | :--- | :--- | :--- |
| 1 | `c7d6c9e` F02 EXP-003 ordem com layout verdadeiro | `884c181` ajuste de lint na análise | +1/−1 |
| 2 | `1b25b41` F06 EXP-023 casos de paridade | `83c0224` ajuste de largura na docstring | +1/−1 |
| 3 | `1b6d275` F06 aceite do EXP-002 e do ADR-002 | `bf127ef` … — demais registros | +15/−14 |
| 4 | `9cca4fd` F01 EXP-017 exportação e harness | `df9398b` correção do diretório de leituras | +1/−1 |
| 5 | `7e38607` F01 EXP-010 especificação e harness | `9ac1161` ajuste de documentação do leitor | +3/−5 |
| 6 | `a4be415` F01 EXP-011 especificação, léxico e corretor | `37192c0` ajustes de documentação | +6/−5 |
| 7 | `3e7bd70` feature — arquitetura de navegação global | `0e04bb9` docs — status da F01 no roadmap 0.9 | +2/−2 |
| 8 | `34c047b` feature — ergonomia mobile | `57d069e` docs — status da F02 no roadmap 0.9 | +18/−18 |
| 9 | `6e2ab93` feature — segurança operacional | `6df29a4` docs — status da F03 no roadmap 0.9 | +10/−10 |
| 10 | `b66eda0` feature — correções nas visualizações | `3c3c68c` docs — status da F04 no roadmap 0.9 | +4/−4 |
| 11 | `f3f5ad5` EXP-027 lançador do baseline VLM | `2839e9f` correção — lint do lançador do VLM | +2/−1 |
| 12 | `22002a1` EXP-027 modo só texto | `fd00d35` correção — lint do parser da exportação | +5/−5 |
| 13 | `108e5cd` EXP-027 conjunto de teste congelado | `2165637` EXP-027 manifesto do teste congelado | +232/−1 |
| 14 | `3700bdd` docs — planejamento das F0.12.08 a F0.12.10 | `054fb81` docs — seletor de idioma só com a fundação | +7/−4 |
| 15 | `5c861af` docs — plano e roadmaps v2 após a revisão | `cc79aaf` docs — plano e roadmaps v2 aprovados | +2/−2 |
| 16? | `3c4b1e5` fix — importa Any em persistence.py | `3a2cf72` fix — persiste sessões de autenticação | +19/−2 (**a confirmar**: podem ser dois defeitos) |

**Ficam separados de propósito** (parecem pequenos, mas são outra etapa ou outro defeito): aceites de ADR pelo
usuário (`64b0c9b`, `8a59a67`, `a58ca11`), registros de andamento em outro momento (`c42fa66`, `5a207a4`,
`916ad67`), as 6 correções de contraste por tema (`f429db9` … `755e1b3`, cada uma rastreia um par de temas),
correções de teste que não seguem a feature que as causou (`ae03894`, `24aa302`, `d5346e3`), pares spec → resultado
dos EXP-059/060/061.

## 4. (b) Commits só com `reword` (amostra antes → depois)

| Antes | Depois |
| :--- | :--- |
| `fix — importa Any em persistence.py` | `correção — importa Any em persistence.py` |
| `refactor — icones puros no cabecalho e supressao de touch to search` | `feature — ícones puros no cabeçalho e supressão do toque para buscar` |
| `melhoria — barra de formatação no fichamento e temas canônicos no editor` | `feature — barra de formatação no fichamento e temas canônicos no editor` |
| `remover mapview, canvasview e treeview` | `feature — remove as visões de mapa, canvas e árvore` |
| `ajuste dropdown de status, cabecalho da lista e espacamentos mobile` | `correção — menu de status, cabeçalho da lista e espaçamentos no celular` |
| `revisão — página inicial objetiva, sem duplicações e com SEO corrigido` | `feature — página inicial objetiva, sem duplicações e com SEO corrigido` |
| `experimento — EXP-027 importador de professor externo` | `EXP-027(document-inteligence) importador de professor externo` |
| `doc-intelligence — estrutura inicial e fundação (EXP-000)` | `EXP-000(document-inteligence) estrutura inicial e fundação` |
| `doc-intelligence — briefing de planejamento da landing para o Antigravity` | `docs(document-inteligence) briefing de planejamento da landing para o Antigravity` |
| `F02(document-inteligence) [EXP-010] ajuste de documentação do leitor` | `EXP-010(document-inteligence) F02 ajuste de documentação do leitor` |
| `F05(document-inteligence) relatório e decisão` (só arquivos do EXP-001) | `EXP-001(document-inteligence) F05 relatório e decisão` |
| `feature — redesenho da grid view com reconhecimento visual e densidade analitica` | `feature — redesenho da grid view com reconhecimento visual e densidade analítica` |

Nas reescritas de tipo (`refactor`, `revisão`, sem tipo) o tipo novo é uma leitura minha do conteúdo: cada um vai
listado na spec para o usuário confirmar. O `(por delegação)` de 17 commits do DI é mantido (é informação, não
estilo). Os IDs `EXP-…` nunca saem da mensagem.

## 5. Números

| | Só o fora do padrão | + notação antiga do DI | + acentos |
| :--- | ---: | ---: | ---: |
| Commits hoje | 332 | 332 | 332 |
| Unidos (somem) | 15 (16) | 15 (16) | 15 (16) |
| **Total depois** | **317 (316)** | **317 (316)** | **317 (316)** |
| Só renomeados | 25 | **128** (exato, no [anexo](anexo-mensagens.md)) | ~160 |
| Intocados | ~292 | **189** | ~157 |

A redução é pequena porque o histórico já é quase todo "1 feature = 1 commit" e "spec + resultado" por
experimento: os micro-commits reais são poucos.

## 6. O que isso custa (para decidir antes da Etapa 3)

* **Segunda reescrita da `main` no mesmo dia.** Os hashes mudam de novo a partir do primeiro commit tocado,
  `3c4b1e5` (2026-09-25), nas três opções: 322 dos 332 commits. O mapa
  `MAPA-DE-HASHES-2026-12-11.md` e os 77 hashes trocados hoje nos documentos teriam de ser refeitos; unir commits
  torna o mapa "muitos para um".
* **Branch do EXP-062** (`pensive-merkle`) precisaria de um novo `rebase --onto`.
* A branch `cleanup/padronizar-commits` só muda a página do GitHub quando virar a `main` (push forçado), como hoje.
* A conferência `git diff backup/historico-original..cleanup/padronizar-commits` vazio é garantida pela forma:
  `reword` não toca árvores e `fixup` de vizinhos imediatos mantém a árvore final de cada grupo.

## 7. Etapa 2 (proposta, nada aplicado)

* A regra vai para o `AGENTS.md` §6 e o `docs/contexto/CONVENCAO-GIT.md` (onde as regras de commit vivem; o
  `CLAUDE.md` só existe no `document-intelligence/`, que recebe uma linha apontando para elas): o padrão do §1 e
  "ajuste pequeno da mesma tarefa ainda local entra no mesmo commit (`--amend` ou stage único), sem misturar assuntos".
* Hook `.githooks/commit-msg` (ativado com `git config core.hooksPath .githooks`) que aceita só:
  `^(feature|correção|docs|teste) — .+`, `^(EXP-\d{3}[A-Z]?|F-DI-\d+\.\d+|docs)\(document-inteligence\) .+`,
  as mensagens automáticas do git (`Merge …`, `Revert …`, `fixup! …`, `squash! …`), e recusa `Co-Authored-By` de IA.
