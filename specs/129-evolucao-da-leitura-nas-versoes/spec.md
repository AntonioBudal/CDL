# Feature Specification: Atualização das versões e evolução da leitura de manuscritos

**Feature Branch**: `129-evolucao-da-leitura-nas-versoes`

**Created**: 2026-12-14

**Status**: Aprovada em 2026-12-14 ("Approve"), com os números na Leitura 0.6.

**Input**: pedido do usuário (2026-12-14): "adicione a atualização da https://leitorum.com/sobre/versoes, e adicione
a evolução do nosso desenvolvimento da OCR, qual é o planejamento e qual foi a evolução, use o mesmo estilo de
versionamento".

---

## 1. Contexto

* **A tela "Evolução das versões"** (`/sobre/versoes`, [spec 114](../114-versao-evolucao/spec.md)):
  * é pública, escondida (só um botão no fim do Sobre) e fora dos buscadores;
  * mostra os roadmaps 0.1 a 0.12 a partir de `frontend/src/data/versionHistory.ts`, escrito à mão.
* **A tela parou no fecho do 0.12** (2026-11-16). Depois entraram:
  * a spec 124, o modelo de língua na digitalização;
  * as specs 125 a 128: documentação, histórico do Git, padrão de commits, *tags* e notas.

  O `VERSION` continua `0.12.0`. O HANDOFF registra "a confirmar" se a 124 vira `0.12.1`.
* **A leitura de manuscritos** (o OCR da digitalização) tem a própria história, no subprojeto
  `document-intelligence/`:
  * EXP-000 a EXP-065, de 2026-09-30 até hoje;
  * duas entregas no site: a digitalização (spec 086) e o modelo de língua (spec 124);
  * o [roadmap dos 5 %](../../document-intelligence/docs/replanejamento-0.13/12-roadmap-5-por-cento-e-modelos-proprios.md),
    aprovado em 2026-12-14.

  Nada disso aparece na tela.

## 2. User Stories

### US1 — Ver o que mudou depois do 0.12 (P1)

Como visitante, quero ver na tela de versões o que entrou depois do fecho do 0.12.

**Aceite:**
* **Versão nova:** o `VERSION` vai a **`0.12.1`**. Pelo SemVer, uma correção ou ajuste depois do fecho, sem roadmap
  novo, sobe o terceiro número; o segundo continua sendo o roadmap.
* **Na tela:** o cartão do 0.12 ganha a seção "Atualizações depois do fecho", com a `0.12.1` e o que ela trouxe:
  * o modelo de língua na digitalização;
  * a documentação e o histórico organizados;
  * as *tags* das versões;
  * a linha do tempo da leitura (esta spec).
* **Fora da tela:** `CHANGELOG.md` com a seção `[0.12.1]`, nota em `docs/releases/v0.12.1.md` e HANDOFF atualizado.

### US2 — Ver como a leitura de manuscritos evoluiu e o que vem (P1)

Como visitante, quero entender em que pé está a leitura de manuscritos, como chegou até aqui e o que está
planejado, no mesmo formato das versões do Leitorum.

**Aceite:**
* **Onde fica:** uma segunda linha do tempo na mesma tela, "Leitura de manuscritos", logo depois da das versões,
  com o mesmo visual de cartões.
* **Numeração própria:**
  * as versões vão de **Leitura 0.1** a **0.6**; o segundo número é cada fase do trabalho;
  * a fase em andamento mostra os passos entregues e os por fazer, como o roadmap em andamento mostra as
    features;
  * as fases planejadas (0.7 a 0.9) aparecem com a situação **"Planejado"**.
* **Fases** (datas dos relatórios dos experimentos):

  | Versão | Título | Período | Situação |
  | :--- | :--- | :--- | :--- |
  | Leitura 0.1 | Pipeline de referência | 2026-09-30 a 2026-10-26 | Fechado |
  | Leitura 0.2 | A digitalização no Leitorum | 2026-10-27 a 2026-10-28 | Fechado |
  | Leitura 0.3 | Diagnóstico com cadernos reais | 2026-11-16 a 2026-11-20 | Fechado |
  | Leitura 0.4 | Dados com procedência | 2026-11-20 a 2026-12-07 | Fechado |
  | Leitura 0.5 | Modelo de língua | 2026-12-08 a 2026-12-10 | Fechado (no site pela spec 124) |
  | Leitura 0.6 | Leitor treinado com dados licenciados | desde 2026-12-11 | Em andamento |
  | Leitura 0.7 | Dados de longo prazo: rotulador e coleta na web | — | Planejado |
  | Leitura 0.8 | Leitor próprio, treinado do zero | — | Planejado |
  | Leitura 0.9 | Detector próprio e o fim dos modelos de terceiros | — | Planejado |

* **Cada cartão** traz de 2 a 5 frases simples do que mudou. Os números de erro são todos da mesma régua:
  * o CER de linha no **BRESSAY teste** (redações em português) e no **GNHK teste** (inglês fotografado);
  * na 0.1, o erro de página nas redações.
* **A Leitura 0.6 diz com clareza:**
  * o leitor novo erra 9,2 % no BRESSAY, contra 21,1 % do site hoje, e ainda **não está no site**;
  * a meta é 5 % antes de trocar o leitor e de avisar os autores dos dados.
* **Créditos:** a 0.4 e a 0.6 citam a BFL (Freitas et al., 2008) e o BRESSAY (Neto et al., ICDAR 2024), cujos
  autores autorizaram o uso.

### US3 — Nada do acervo nem da letra do usuário (P1)

**Aceite:**
* A tela não mostra nenhum número medido nas páginas do caderno do usuário (a régua "autor"), nem trecho de
  imagem ou transcrição de dataset. Só números agregados de bases públicas e descrições.
* O conteúdo é do projeto, escrito à mão a partir dos relatórios dos experimentos, como na spec 114.

## 3. Requisitos

* **FR-001:** `VERSION` e `package.json` em `0.12.1`.
* **FR-002:** `RoadmapEntry` ganha `patches?: { version, date, highlights }[]`. O teste da 114 passa a aceitar
  um roadmap fechado cuja versão atual é o último *patch*.
* **FR-003:** um arquivo novo, `frontend/src/data/readingHistory.ts`:
  * as fases da US2;
  * situação `closed`, `in_progress` ou `planned`;
  * passos com `done` só na fase em andamento.
* **FR-004:** `VersionsView.vue` mostra a segunda linha do tempo com os mesmos estilos. "Planejado" tem um rótulo
  próprio, e o cartão planejado fica com a borda tracejada. Nenhuma rota, menu ou link novo.
* **FR-005:** testes em `frontend/tests/feature-129-leitura.test.mjs`:
  * ordem decrescente e números únicos;
  * no máximo uma fase em andamento;
  * fases planejadas sem datas de fecho;
  * nenhuma menção às réguas privadas ("autor", "caderno do usuário");
  * o cartão 0.12 com a 0.12.1.
* **FR-006:** `npm run build` e `npm test` passam. As suítes completas rodam nesta feature: é a 6.ª depois da
  última rodada.

## 4. Fora do escopo

* Trocar o leitor do motor. A Leitura 0.6 só descreve.
* Mudar a tela do Sobre, as rotas ou o `noindex`.
* Publicar a versão no ar: depois do commit, o usuário faz o push e reinicia o serviço (`Restart-Service -Name
  Leitorum`), como nas versões anteriores. A *tag* `v0.12.1` é criada local e só vai ao GitHub com o push.

## 5. Critérios de sucesso

* **SC-001:** em `/sobre/versoes`, a 0.12.1 aparece no cartão do 0.12, e as nove fases da leitura aparecem na
  ordem, com as situações certas, em telas de 360 px e de computador.
* **SC-002:** `npm test` e `npm run build` sem erro; teste novo cobrindo FR-005.
* **SC-003:** nenhum número da régua do autor nem conteúdo de dataset na tela (teste e leitura do texto).
