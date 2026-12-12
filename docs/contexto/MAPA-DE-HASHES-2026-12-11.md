# Mapa de hashes das reescritas de 2026-12-11

A `main` foi reescrita duas vezes em 2026-12-11. Árvores, autores e datas nunca mudaram.

1. **Spec 126** ([ADR-003](../adr/ADR-003-reescrita-do-historico-sem-coautoria.md)): tirou a linha `Co-Authored-By` de IA das mensagens; mudou o hash de 303 commits.
2. **Spec 127** ([ADR-004](../adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)): padronizou as mensagens no formato atual e uniu 15 micro-commits ao commit anterior da mesma tarefa; de 332 commits ficaram 317.

Para achar um hash citado em qualquer lugar, procure os 7 primeiros caracteres nesta página: ele pode estar na coluna "Original" (antes da spec 126), "Spec 126" (entre as duas reescritas) ou "Atual". Um micro-commit unido aponta para o commit que o absorveu. Os 10 primeiros commits, até 2026-09-25, nunca mudaram.

O histórico de antes da spec 127 continua no GitHub na branch `backup/historico-original` e no bundle `D:/Leitorum/backups/cdl-historico-antes-da-padronizacao-2026-12-11.bundle`.

| Original | Spec 126 | Atual | Data | Assunto na época | Nota |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `485b29a` | `485b29a` | `485b29a` | 2026-09-10 | versão 0.1 — base inicial do acervo e estudos |  |
| `bad8099` | `bad8099` | `bad8099` | 2026-09-15 | versão 0.2 — acesso em rede e personalização |  |
| `3d7fb06` | `3d7fb06` | `3d7fb06` | 2026-09-19 | versão 0.3 — gestão, visualização e produtividade |  |
| `89dc0cd` | `89dc0cd` | `89dc0cd` | 2026-09-19 | versão 0.4 — navegação espacial, relações e movimento |  |
| `9f19285` | `9f19285` | `9f19285` | 2026-09-19 | docs — planejamento e emissão do roadmap 0.5 |  |
| `cc48f16` | `cc48f16` | `cc48f16` | 2026-09-20 | feature — fundação multiusuário e crud geral |  |
| `5218cb1` | `5218cb1` | `5218cb1` | 2026-09-22 | feature — autenticação e gestão de sessões |  |
| `2e5e749` | `2e5e749` | `2e5e749` | 2026-09-22 | feature — conta google e vinculação de identidade |  |
| `9e67305` | `9e67305` | `9e67305` | 2026-09-24 | feature — sincronização multidispositivo |  |
| `a314541` | `a314541` | `a314541` | 2026-09-25 | feature — perfil e privacidade |  |
| `3c4b1e5` | `3c4b1e5` | `16ebb54` | 2026-09-25 | fix — importa Any em persistence.py |  |
| `3a2cf72` | `3a2cf72` | `9f3210b` | 2026-09-25 | fix — persiste sessoes de autenticacao com commit |  |
| `af45609` | `af45609` | `dcfc3df` | 2026-09-26 | feature — sistema de amizades |  |
| `11be653` | `11be653` | `b374320` | 2026-09-26 | docs — registro de retomada da feature 06 |  |
| `7503210` | `7503210` | `ff225c1` | 2026-09-26 | correção — validação resiliente e mensagens amigáveis no cadastro |  |
| `312ddca` | `312ddca` | `7497b00` | 2026-09-26 | feature — compartilhamento e permissoes por recurso |  |
| `af8c520` | `af8c520` | `5aa0e3d` | 2026-09-26 | feature — administracao e rbac |  |
| `c6fb645` | `c6fb645` | `9424214` | 2026-09-26 | identidade — migração visual e metadados para Leitorum |  |
| `25e8e10` | `25e8e10` | `661b2d7` | 2026-09-26 | feature — notificações, temas e responsividade |  |
| `82e08c1` | `82e08c1` | `b460d5c` | 2026-09-26 | feature — segurança, auditoria e ciclo de vida da conta |  |
| `6381323` | `6381323` | `8d4d4e3` | 2026-09-27 | feature — importação inteligente |  |
| `6192e3b` | `6192e3b` | `3ac4bf6` | 2026-09-27 | feature — seleção e ações contextuais |  |
| `7b44735` | `7b44735` | `1b47711` | 2026-09-27 | feature — leitura ativa |  |
| `4f3029f` | `4f3029f` | `b1747a4` | 2026-09-27 | feature — exportação com destaques e caderno de revisão |  |
| `305c766` | `305c766` | `9eeec88` | 2026-09-27 | correção — leitura ativa e barra de formatação markdown |  |
| `f4394fc` | `f4394fc` | `4350712` | 2026-09-27 | melhoria — barra de formatação no fichamento e temas canônicos no editor |  |
| `d1a7429` | `d1a7429` | `02ec075` | 2026-09-28 | feature — histórico automático de versões de estudo |  |
| `685fea3` | `685fea3` | `778548a` | 2026-09-29 | feature — apoie o leitorum |  |
| `33c293f` | `2349e77` | `fe2461a` | 2026-09-30 | doc-intelligence — estrutura inicial e fundação (EXP-000) |  |
| `bce7659` | `44a6da3` | `c378172` | 2026-09-30 | F01(document-inteligence) licenças e ambientes isolados |  |
| `ee2e5fe` | `16db5d8` | `c101a4d` | 2026-09-30 | F02(document-inteligence) harness e camada sintética |  |
| `0b47660` | `ab205ac` | `dca08c2` | 2026-09-30 | F03(document-inteligence) candidatos reais — adaptadores |  |
| `277d5e2` | `2533a30` | `1540a45` | 2026-09-30 | F03(document-inteligence) candidatos reais — espera por RAM livre |  |
| `e2f4979` | `8fc5843` | `0c67352` | 2026-09-30 | F03(document-inteligence) candidatos reais — resultados na camada sintética |  |
| `e0e4600` | `e4a3acc` | `3434721` | 2026-10-01 | F03(document-inteligence) candidatos reais — subconjunto BRESSAY e análise de erros |  |
| `ada6c51` | `58ab31a` | `70f9c1d` | 2026-10-01 | F03(document-inteligence) candidatos reais — resultados no BRESSAY |  |
| `e774817` | `aa45b11` | `a515d9b` | 2026-10-01 | F04(document-inteligence) análise de erros |  |
| `2b5c3cc` | `ea37c99` | `79c76bc` | 2026-10-02 | F05(document-inteligence) relatório e decisão |  |
| `bca1b2d` | `5b4311e` | `aeac1e0` | 2026-10-02 | feature — normalização e simplificação de categorias |  |
| `9cd6fbc` | `0b1da33` | `288bec6` | 2026-10-02 | F05(document-inteligence) aceite do EXP-001 e do ADR-001 |  |
| `afc29ce` | `f8de163` | `181143a` | 2026-10-02 | F01(document-inteligence) EXP-002 licenças e ambientes |  |
| `2da4895` | `a8a4f57` | `122e4db` | 2026-10-02 | feature — presença pública e seo do leitorum |  |
| `d228b16` | `4009564` | `09bf8e5` | 2026-10-02 | F02(document-inteligence) EXP-002 gerador de páginas e harness |  |
| `59c7f27` | `4eb44f2` | `44bdc3e` | 2026-10-02 | F02(document-inteligence) EXP-002 conjuntos de páginas e validação do harness |  |
| `009b019` | `dee0691` | `6574615` | 2026-10-03 | F03(document-inteligence) EXP-002 detectores, regras de blocos e calibração |  |
| `50e62f2` | `c42fa66` | `4a2d875` | 2026-10-03 | F03(document-inteligence) EXP-002 andamento da fase 3 |  |
| `15fab20` | `09a2cb5` | `e040b04` | 2026-10-03 | feature — segurança de aplicação e dados |  |
| `a4a81fe` | `5dfe98f` | `ce87e88` | 2026-10-03 | feature — segurança de autenticação, abuso e infraestrutura |  |
| `cf4c30c` | `956f21a` | `e556857` | 2026-10-03 | docs — atualizar registro de retomada para F0.6.10 |  |
| `1c6d890` | `ef9b88e` | `36a7653` | 2026-10-03 | docs — planejar roadmap 0.7 da experiência de estudos |  |
| `7f389d9` | `f35a5d0` | `9d9b5d9` | 2026-10-03 | feature — hierarquia e ergonomia de header actions no leitor |  |
| `ea1d2f6` | `88ded92` | `614a77f` | 2026-10-03 | feature — responsividade mobile, toque nativo e micro-toast de ferramentas |  |
| `88cde97` | `6e0402b` | `98da6ed` | 2026-10-03 | refactor — icones puros no cabecalho e supressao de touch to search |  |
| `82b9646` | `d613bf9` | `710da91` | 2026-10-03 | refactor — reorganizacao da hierarquia do cabecalho e layout mobile |  |
| `2f4b446` | `bb43d35` | `7b73385` | 2026-10-03 | feature — toolbar de acoes dinamica em duas camadas |  |
| `218a1b7` | `5bd223d` | `ed13d10` | 2026-10-03 | feature — redesenho da grid view com reconhecimento visual e densidade analitica |  |
| `1a730e8` | `c7bee45` | `fc06fd3` | 2026-10-03 | feature — redesenho da list view com busca rapida, filtros e ordenacao |  |
| `822b9f2` | `71403ca` | `21135e0` | 2026-10-04 | F03(document-inteligence) EXP-002 resultados de linhas e blocos sem retificação |  |
| `fb3b8b3` | `be31739` | `7beb08e` | 2026-10-04 | feature — redesenho da tree view com hierarquia cognitiva e progresso por ramo |  |
| `3c92817` | `5de9f32` | `a2c2a03` | 2026-10-04 | feature — redesenho da map view com criacao e edicao de grafo semantico |  |
| `d386e53` | `ae8bcde` | `fdf8c61` | 2026-10-04 | feature — redesenho do canvas com criacao espacial e molduras solidarias |  |
| `9c6cb02` | `1c24748` | `ef659d4` | 2026-10-04 | feature — refinamento do editor de estudos e correcao de icones de categorias |  |
| `247a270` | `50c5d28` | `8853c52` | 2026-10-04 | feature — central de revisao de perguntas e clozes |  |
| `971b70a` | `0b92bf9` | `b35b49a` | 2026-10-04 | fix — toolbar horizontal do canvas apenas com icones |  |
| `d68f7a9` | `45c4ec0` | `ed0c345` | 2026-10-04 | F04(document-inteligence) EXP-002 retificação de perspectiva — código |  |
| `9b1f64c` | `0d12b9b` | `f181250` | 2026-10-04 | F05(document-inteligence) EXP-002 análise de falhas — código |  |
| `f3b1ab9` | `2712851` | `cc47c20` | 2026-10-05 | F06(document-inteligence) EXP-002 retificação, análise de falhas, relatório e ADR-002 |  |
| `16e4756` | `1b6d275` | `676058e` | 2026-10-05 | F06(document-inteligence) aceite do EXP-002 e do ADR-002 |  |
| `15ffc61` | `bf127ef` | `676058e` | 2026-10-05 | F06(document-inteligence) aceite do EXP-002 e do ADR-002 — demais registros | unido ao anterior |
| `7398a41` | `a616d0c` | `59767f9` | 2026-10-05 | feature — biblioteca transversal de highlights e anotacoes |  |
| `a338b42` | `387c313` | `f639240` | 2026-10-06 | feature — backlinks e mencoes entre estudos |  |
| `e98c722` | `8d8c31d` | `e792014` | 2026-10-07 | F01(document-inteligence) EXP-003 especificação, dados com ordem de leitura, métricas e ordenadores |  |
| `a4452ed` | `c7d6c9e` | `1b66c5f` | 2026-10-07 | F02(document-inteligence) EXP-003 ordem com layout verdadeiro e script de análise |  |
| `b60aa70` | `884c181` | `1b66c5f` | 2026-10-07 | F02(document-inteligence) EXP-003 ajuste de lint na análise | unido ao anterior |
| `5f8418c` | `8586c07` | `aeadec6` | 2026-10-07 | F03(document-inteligence) EXP-003 ponto de operação dos blocos detectados |  |
| `0a54410` | `4f2975e` | `35cacde` | 2026-10-07 | F05(document-inteligence) EXP-003 layout detectado, análise, relatório e ADR-003 |  |
| `2951361` | `65cf666` | `c273327` | 2026-10-07 | feature — caixa de entrada e captura rápida |  |
| `f0dc04d` | `4bf7e05` | `0007597` | 2026-10-08 | feature — sessões estruturadas de estudo e revisão |  |
| `68e3094` | `8a77352` | `fd74459` | 2026-10-09 | feature — templates estruturados de estudo |  |
| `2a3c0f9` | `80b2e64` | `3a80b80` | 2026-10-10 | feature — curadoria editorial e novo header global |  |
| `3716493` | `8a2961e` | `7f47e85` | 2026-10-10 | feature — ateliê de fichamento e parser estruturado |  |
| `2fe4bdf` | `1c54f8f` | `31d6933` | 2026-10-10 | feature — refinamento visual do header global e mesa curatorial |  |
| `43f9e32` | `bb3e3a2` | `2972da9` | 2026-10-11 | feature — consolidação do ciclo speckit do ateliê de fichamento |  |
| `2788746` | `a93afc8` | `8894f35` | 2026-10-11 | feature — destaques códice e margens vivas |  |
| `5a5b9d3` | `e872805` | `97fcb34` | 2026-10-11 | doc-intelligence — prompt de handoff da tela placeholder para o Antigravity |  |
| `a060184` | `09f33b7` | `40f48d8` | 2026-10-11 | feature — bancada de fixacao cognitiva e central de revisao |  |
| `62d580d` | `d29da90` | `0f82fd4` | 2026-10-11 | feature — tela placeholder do document intelligence e digitalizacao de caderno |  |
| `07cfa69` | `0e062e1` | `4853e3e` | 2026-10-11 | feature — mesa de triagem do inbox e despejo rapido |  |
| `d23bbf7` | `770b4fd` | `12bc352` | 2026-10-11 | feature — amigos salao literario e circulos de estudo |  |
| `b5f3985` | `cce3933` | `ae03cfc` | 2026-10-11 | feature — ajustes atelie de preferencias e leitura viva |  |
| `ffed9cd` | `7b4a0d0` | `352a36c` | 2026-10-11 | feature — lixeira arquivo de salvaguarda e seguranca |  |
| `8e84847` | `1d5bb4f` | `8bd9de0` | 2026-10-11 | doc-intelligence — briefing de planejamento da landing para o Antigravity |  |
| `a4ae5b8` | `b78f603` | `662cb57` | 2026-10-11 | feature — pagina inicial manifesto do leitor reflexivo |  |
| `464a2d9` | `3203c53` | `51dbcda` | 2026-10-11 | doc-intelligence — rascunho de especificação da 0.8.10 (correções visuais) para o Antigravity |  |
| `b03ed60` | `dc42eeb` | `782eee2` | 2026-10-11 | feature — correcoes visuais de cor e disposicao |  |
| `106478d` | `601da94` | `0e842cb` | 2026-10-11 | feature — estrategia responsiva e inventario |  |
| `9025475` | `1702faf` | `26b74f5` | 2026-10-12 | feature — shell e navegacao movel |  |
| `97858a4` | `e7a3875` | `1ff9746` | 2026-10-12 | feature — leitor e disposicao de conteudo responsivo |  |
| `1504ee7` | `4af5746` | `e704453` | 2026-10-12 | feature — rotulos de botoes e linhas texto mais botao |  |
| `c2226da` | `4102c83` | `6837b54` | 2026-10-12 | feature — visualizacoes moveis e biblioteca de destaques |  |
| `cb17490` | `4d2c214` | `0c2441f` | 2026-10-12 | feature — regressao e consolidacao responsiva |  |
| `7398da2` | `9316ae8` | `2fcf73a` | 2026-10-12 | remover mapview, canvasview e treeview |  |
| `5fe0890` | `47a6d85` | `6b8de74` | 2026-10-12 | ajuste responsivo do cabecalho, compartilhamento e historico |  |
| `72029d0` | `64b0c9b` | `1c458de` | 2026-10-12 | F04(document-inteligence) [EXP-003] aceite do experimento e do ADR-003 |  |
| `97f76b7` | `a6ab7d1` | `32b8201` | 2026-10-12 | ajuste dropdown de status, cabecalho da lista e espacamentos mobile |  |
| `0b79091` | `99767fe` | `0551e06` | 2026-10-12 | F01(document-inteligence) [contrato-ldf] especificação do fechamento do contrato LDF |  |
| `2b97d6f` | `3cee32d` | `2e54906` | 2026-10-12 | F02(document-inteligence) [contrato-ldf] decisões da especificação e plano técnico do LDF 2.0 |  |
| `1774563` | `2f05cd8` | `55a5a04` | 2026-10-12 | F03(document-inteligence) [contrato-ldf] aprovação do plano e lista de tarefas |  |
| `607223e` | `bc665ac` | `0bcd2ee` | 2026-10-12 | F04(document-inteligence) [contrato-ldf] LDF 2.0: schema normativo, validação, modelo, correções e conversor |  |
| `d010641` | `8b4e899` | `57552eb` | 2026-10-12 | F05(document-inteligence) [contrato-ldf] documentação do LDF 2.0, ADR-004 proposto e guia de verificação |  |
| `db86d9c` | `c1c6207` | `4153373` | 2026-10-12 | F06(document-inteligence) [contrato-ldf] aceite da feature e do ADR-004; especificação do EXP-007 (fotos reais) |  |
| `13cb340` | `45c440e` | `5ac8a78` | 2026-10-12 | F01(document-inteligence) [EXP-007] especificação revisada: validação em imagens reais com GNHK e BRESSAY |  |
| `423b7c9` | `b744f04` | `6c6b055` | 2026-10-12 | F02(document-inteligence) [EXP-007] aprovação da especificação, auditoria dos dados e plano |  |
| `16d51e5` | `9afeabc` | `1beaf26` | 2026-10-12 | F03(document-inteligence) [EXP-007] aprovação do plano e lista de tarefas |  |
| `8684998` | `ff1fcb0` | `04a3b94` | 2026-10-12 | F04(document-inteligence) [EXP-007] preparação, verdade de chão do GNHK e do BRESSAY e ensaio da detecção |  |
| `22598ad` | `5e2ca40` | `5d858fe` | 2026-10-12 | F05(document-inteligence) [EXP-007] avaliação em imagens reais e saída em LDF 2.0 |  |
| `383c52d` | `5a207a4` | `c023d4c` | 2026-10-12 | F06(document-inteligence) [EXP-007] registro de andamento: fase 3 aguardando memória |  |
| `64f981b` | `969fd43` | `7a8bb47` | 2026-10-13 | F07(document-inteligence) [EXP-007] análise: comparação sintético × real e classificação dos erros de linha |  |
| `b9e4aa3` | `5e16794` | `8e3f2c5` | 2026-10-13 | F08(document-inteligence) [EXP-007] atalho equivalente no IoU por polígono |  |
| `8bf4e5f` | `d4aaa35` | `921d4dc` | 2026-10-13 | F09(document-inteligence) [EXP-007] análise: teto de fusão de fragmentos, efeito da retificação e absorção de blocos |  |
| `fcaebfe` | `9aa8b24` | `3ff2138` | 2026-10-13 | F10(document-inteligence) [EXP-007] resultados em imagens reais, análise de falhas e ADR-005 proposto |  |
| `54f68f1` | `3b2bc91` | `494430b` | 2026-10-13 | F01(document-inteligence) [EXP-008] rascunho de especificação: detecção de linhas em manuscrito real |  |
| `98fcdbf` | `c6c5b06` | `b0fce09` | 2026-10-13 | F11(document-inteligence) [EXP-007] aceite do experimento e do ADR-005; ADR-002 substituído em parte |  |
| `e0854f8` | `9c99a5e` | `014a60c` | 2026-10-13 | F02(document-inteligence) [EXP-008] aprovação da especificação e plano |  |
| `3ec6fd4` | `eeb37d1` | `c36f60c` | 2026-10-13 | F03(document-inteligence) [EXP-008] tarefas, harness, fusão de fragmentos, cobertura, candidato PP-OCR e conjuntos de calibração |  |
| `aa3360b` | `8873000` | `5f633d9` | 2026-10-13 | F04(document-inteligence) [EXP-008] calibração, avaliação e correções do adaptador PP-OCR |  |
| `74c34ea` | `f53d877` | `6f3dbae` | 2026-10-14 | F05(document-inteligence) [EXP-008] calibração da fusão de fragmentos (grade ampliada, só calibração) |  |
| `2b7d957` | `677bede` | `3abdcd6` | 2026-10-14 | F06(document-inteligence) [EXP-008] resultados, ADR-006 proposto e atualização de registros |  |
| `8c85853` | `6d5c191` | `a46a212` | 2026-10-14 | F01(document-inteligence) [EXP-009] especificação, plano e harness de leitura com o PP-OCR (por delegação) |  |
| `e679489` | `5613646` | `ce01f1b` | 2026-10-14 | F02(document-inteligence) [EXP-009] avaliação de leitura por linha e por página |  |
| `0137240` | `cc3b09d` | `69d943f` | 2026-10-14 | F03(document-inteligence) [EXP-009] resultados de leitura, ADR-007 proposto e registros |  |
| `e606031` | `7e38607` | `faa577f` | 2026-10-14 | F01(document-inteligence) [EXP-010] especificação e harness: outros reconhecedores e escala da linha (por delegação) |  |
| `27955f8` | `9ac1161` | `faa577f` | 2026-10-14 | F02(document-inteligence) [EXP-010] ajuste de documentação do leitor | unido ao anterior |
| `2dec891` | `f9f5797` | `fd8905a` | 2026-10-14 | F03(document-inteligence) [EXP-010] avaliação dos reconhecedores e escalas |  |
| `e62c005` | `46fcbf3` | `01a6a4e` | 2026-10-14 | F04(document-inteligence) [EXP-010] correção do veredito de custo |  |
| `5c236a2` | `cec9f1c` | `ee6676d` | 2026-10-14 | F05(document-inteligence) [EXP-010] resultados, evidência no ADR-007 e registros |  |
| `856b4f6` | `df031f4` | `bec39aa` | 2026-10-18 | F12(document-inteligence) aceite por delegação de EXP-008, EXP-009, EXP-010, ADR-006 e ADR-007; autonomia registrada |  |
| `3b2ceca` | `a4be415` | `6d7d6e1` | 2026-10-18 | F01(document-inteligence) [EXP-011] especificação, léxico e corretor (por delegação) |  |
| `83dbf92` | `37192c0` | `6d7d6e1` | 2026-10-18 | F02(document-inteligence) [EXP-011] ajustes de documentação | unido ao anterior |
| `b5e80f6` | `83e0e31` | `93e393c` | 2026-10-18 | F03(document-inteligence) [EXP-011] calibração e avaliação da correção lexical |  |
| `b48cecd` | `443ffdd` | `8657f0b` | 2026-10-18 | F04(document-inteligence) [EXP-011] calibração na validação |  |
| `d9788a2` | `7aee6d0` | `fc70413` | 2026-10-18 | F05(document-inteligence) [EXP-011] resultados da correção lexical e registros |  |
| `71df4c7` | `0dde715` | `ffa2394` | 2026-10-18 | F01(document-inteligence) [EXP-012] especificação e pipeline integrado foto → texto (por delegação) |  |
| `7a852cf` | `22734e1` | `d5876f5` | 2026-10-18 | F02(document-inteligence) [EXP-012] avaliação de ponta a ponta |  |
| `676a679` | `d817bea` | `0fd81a5` | 2026-10-18 | F03(document-inteligence) [EXP-012] resultados do pipeline integrado e ADR-008 |  |
| `461da66` | `3903916` | `dd49251` | 2026-10-18 | F01(document-inteligence) [EXP-013] especificação e escala automática da página (por delegação) |  |
| `9edc903` | `40a1b88` | `d32b2d3` | 2026-10-18 | F02(document-inteligence) [EXP-013] calibração e teste do alvo de escala |  |
| `56fa23e` | `546cb7e` | `dac90cb` | 2026-10-18 | F03(document-inteligence) [EXP-013] calibração do alvo de escala (80 px) |  |
| `0599151` | `b3a81c2` | `511210d` | 2026-10-18 | F04(document-inteligence) [EXP-013] resultados da escala automática e atualização do ADR-008 |  |
| `2dbf483` | `e05b45c` | `1b477c8` | 2026-10-18 | F01(document-inteligence) [EXP-014] proposta de adaptação do reconhecedor; tabela do ADR-008 atualizada |  |
| `c4281b9` | `3e7bd70` | `81e7e87` | 2026-10-20 | feature — arquitetura de navegação global e shell responsivo |  |
| `0b8fd55` | `0e04bb9` | `81e7e87` | 2026-10-20 | docs — atualiza status da feature F01 para concluida no roadmap 0.9 | unido ao anterior |
| `2bf2dc1` | `34c047b` | `45eba17` | 2026-10-21 | feature — ergonomia mobile e descongestionamento da pagina do livro |  |
| `7acb5a9` | `57d069e` | `45eba17` | 2026-10-21 | docs — atualiza status da feature F02 para concluida no roadmap 0.9 | unido ao anterior |
| `91d1721` | `6e2ab93` | `07930a6` | 2026-10-21 | feature — seguranca operacional e refinamento do leitor de estudos |  |
| `9f59070` | `6df29a4` | `07930a6` | 2026-10-21 | docs — atualiza status da feature F03 para concluida no roadmap 0.9 | unido ao anterior |
| `0d6597a` | `8b3daa2` | `7d187a8` | 2026-10-22 | F02(document-inteligence) [EXP-014] viabilidade, conversão ONNX→PyTorch, achado da margem à direita e script de treino |  |
| `1939a79` | `916ad67` | `2189cc9` | 2026-10-22 | F03(document-inteligence) [EXP-014] registro do treino (150 min) |  |
| `76f47a1` | `ef8366d` | `03e0bcb` | 2026-10-22 | F04(document-inteligence) [EXP-014] relatório consolidado de leitura |  |
| `bc449fa` | `fdff40c` | `700a1a7` | 2026-10-22 | F05(document-inteligence) [EXP-014] resultados do ajuste fino e da margem de leitura; ADR-009 |  |
| `239b711` | `dcd2fba` | `9b26ea7` | 2026-10-22 | F01(document-inteligence) [EXP-015] pipeline com leitura direta e margem (por delegação) |  |
| `57ea2d0` | `5e8057f` | `da1cc49` | 2026-10-22 | F02(document-inteligence) [EXP-015] resultados da leitura direta no pipeline; ADR-008 atualizado |  |
| `33c880f` | `7fd49ae` | `9acccd0` | 2026-10-22 | F01(document-inteligence) [EXP-016] leitura em lote: sondas e resultado; ADR-008 atualizado (por delegação) |  |
| `7cfebfb` | `9cca4fd` | `e1a7647` | 2026-10-22 | F01(document-inteligence) [EXP-017] exportação do leitor ajustado e harness (por delegação) |  |
| `d3d5224` | `df9398b` | `e1a7647` | 2026-10-22 | F02(document-inteligence) [EXP-017] correção do diretório de leituras na pontuação | unido ao anterior |
| `b21df68` | `a77335e` | `76378c2` | 2026-10-22 | F03(document-inteligence) [EXP-017] resultados do leitor ajustado de ponta a ponta; ADR-009 atualizado |  |
| `d6d2969` | `f20f591` | `324da38` | 2026-10-22 | F01(document-inteligence) [EXP-018] curva de aprendizado: especificação e treino por páginas (por delegação) |  |
| `8c0c3d9` | `b66eda0` | `898d604` | 2026-10-24 | feature — correcoes estruturais nas visualizacoes do acervo |  |
| `4018722` | `3c3c68c` | `898d604` | 2026-10-24 | docs — atualiza status da feature F04 para concluida no roadmap 0.9 | unido ao anterior |
| `3b695c5` | `75e7565` | `c4ec24c` | 2026-10-26 | F01(document-inteligence) [EXP-019] leitura em condições de foto: especificação, páginas degradadas e harness (por delegação) |  |
| `2e6d787` | `f2fc14d` | `2434b58` | 2026-10-26 | F02(document-inteligence) [EXP-018] treino retomável após queda do processo |  |
| `2385227` | `323c5e5` | `e210bba` | 2026-10-26 | F01(document-inteligence) [EXP-020] escala medida no quadrilátero: especificação e harness (por delegação) |  |
| `60f5df6` | `210d72d` | `715809b` | 2026-10-26 | F03(document-inteligence) [EXP-018] registros dos treinos de 16 e 50 páginas |  |
| `41d540d` | `310f1f7` | `9889b7a` | 2026-10-26 | F02(document-inteligence) [EXP-019] resultados em condições de foto; ADR-009 atualizado |  |
| `b22510b` | `0075ea2` | `6c5c0f3` | 2026-10-26 | F04(document-inteligence) [EXP-018] curva de aprendizado e recomendação de dados; ADR-009 atualizado |  |
| `0638cef` | `f3cfc38` | `0edd12e` | 2026-10-26 | F02(document-inteligence) [EXP-020] escala no quadrilátero não ajuda; diagnóstico do EXP-019 corrigido |  |
| `f432ade` | `efe8bdc` | `0fb33ce` | 2026-10-26 | F01(document-inteligence) [EXP-021] ajuste fino com degradações de foto: especificação e harness (por delegação) |  |
| `b2df6b9` | `e70f301` | `a95d95b` | 2026-10-26 | F02(document-inteligence) [EXP-021] treino e exportação do leitor com degradações (por delegação) |  |
| `ded3b71` | `e097d20` | `8e112b5` | 2026-10-26 | F04(document-inteligence) [EXP-021] resultados: degradações no treino não fecham a perda em foto; ADR-009 atualizado (por delegação) |  |
| `9ed2ba6` | `a061f0b` | `70b472a` | 2026-10-27 | F01(document-inteligence) [EXP-022] fotos reais de páginas impressas: especificação e PDF para imprimir (por delegação) |  |
| `1cb8ad4` | `4e865ec` | `9a7e203` | 2026-10-27 | F02(document-inteligence) [EXP-022] harness de leitura e pontuação das fotos (por delegação) |  |
| `8886586` | `04b04ed` | `df8d434` | 2026-10-27 | F04(document-inteligence) [EXP-022] resultados: imagens limpas leem como digitalização; câmera crua sem medida (por delegação) |  |
| `9c95000` | `291de47` | `4b254d9` | 2026-10-27 | F04(document-inteligence) [086] registro: pipeline promovido ao Leitorum |  |
| `56da1c3` | `df69a82` | `8435d58` | 2026-10-27 | feature — digitalizar caderno como estudo |  |
| `5d39298` | `023491c` | `fb8fbf6` | 2026-10-27 | correção — digitalização usa memória comprometível |  |
| `2699e7a` | `c74a31e` | `1ed8fdf` | 2026-10-27 | correção — esconde os seletores de arquivo da digitalização |  |
| `659bc0c` | `2196c76` | `171a26f` | 2026-10-27 | F01(document-inteligence) [EXP-023] organização nas 4 seções do estudo: especificação aprovada |  |
| `3716816` | `4fd90a2` | `a9bd044` | 2026-10-27 | F02(document-inteligence) [EXP-023] dados fictícios congelados antes das regras (20 temas, 384 trechos; protótipos-semente) |  |
| `193e9b2` | `f369415` | `ee355cb` | 2026-10-27 | F03(document-inteligence) [EXP-023] pipeline de referência em Python puro, ruído, páginas, métricas e testes de invariantes |  |
| `58dac1e` | `891b0a9` | `c6a9f67` | 2026-10-27 | F04(document-inteligence) [EXP-023] treino e ajuste só em treino/validação; organizer-v1.json e limiares registrados antes do teste |  |
| `88d94b0` | `046bf94` | `5b21ed1` | 2026-10-27 | F05(document-inteligence) [EXP-023] resultados: 0,93/0,82 nas páginas fictícias, 0,50 nos estudos reais (N=3); ADR-010 proposto |  |
| `9f741e0` | `8a59a67` | `3fb114a` | 2026-10-27 | F05(document-inteligence) [EXP-023] ADR-010 aceito pelo usuário |  |
| `32fdb8f` | `1b25b41` | `79db507` | 2026-10-27 | F06(document-inteligence) [EXP-023] casos de paridade (144, fictícios) para a feature 089 do Leitorum |  |
| `bf3adbf` | `83c0224` | `79db507` | 2026-10-27 | F06(document-inteligence) [EXP-023] ajuste de largura na docstring do export de paridade | unido ao anterior |
| `3268a59` | `c214001` | `576cc79` | 2026-10-27 | feature — organizar nas 4 seções |  |
| `4599f7a` | `2a7ff16` | `6ba9fae` | 2026-10-27 | feature — armazenamento no HD com migração segura |  |
| `9e4920a` | `94dce8a` | `fe00e75` | 2026-10-27 | feature — backup automático e camadas de proteção do armazenamento |  |
| `7d3eb64` | `be0d8b7` | `4e8a141` | 2026-10-27 | docs — registro da migração do armazenamento para o HD |  |
| `bfe3b9f` | `d35044f` | `34e4b24` | 2026-10-27 | feature — cofre de imagens criptografadas |  |
| `50db4fe` | `89ac356` | `e7dc364` | 2026-10-28 | correção — chave do cofre legível pelo serviço do Windows |  |
| `8e3bbbf` | `45b9c68` | `39934d8` | 2026-10-28 | docs — cofre de imagens ativado no ambiente real |  |
| `aa9615c` | `fbeaedb` | `3dfcd05` | 2026-10-28 | correção — conflito ao salvar livro depois de trocar a capa |  |
| `bdbf178` | `3f6e0f9` | `89d8830` | 2026-10-28 | feature — ciclo de vida e cotas das imagens |  |
| `aaca5f8` | `552945f` | `3465694` | 2026-10-28 | docs — fatia C ativada no ambiente real |  |
| `7a63891` | `cb1c945` | `5789171` | 2026-10-28 | F00(document-inteligence) [EXP-024] diagnostico e linha de base |  |
| `34da7c9` | `e1c8024` | `105a2d1` | 2026-10-28 | F01(document-inteligence) [EXP-024] especificacao, plano e tarefas da melhoria continua autonoma |  |
| `d919571` | `6802331` | `d3cc4e2` | 2026-10-28 | F02(document-inteligence) [EXP-024] fluxos longitudinais sinteticos e simulador de feedback |  |
| `070c9e8` | `6a543a5` | `7bde2e8` | 2026-10-28 | F03(document-inteligence) [EXP-024] motor autonomo de melhoria continua e travas anti-regressao |  |
| `249fd51` | `7817906` | `db67fe1` | 2026-10-28 | F04(document-inteligence) [EXP-024] limiares congelados na validacao antes do teste |  |
| `3237319` | `d174f69` | `7847025` | 2026-10-28 | F04(document-inteligence) [EXP-024] calibracao, curvas de aprendizado, ablacoes e benchmarks |  |
| `f1f5c8d` | `88f86c3` | `282562c` | 2026-10-28 | F05(document-inteligence) [EXP-024] resultados, ADR-011 e fechamento do experimento |  |
| `44bc85f` | `68698b6` | `85096dd` | 2026-10-28 | F01(document-inteligence) [EXP-025] organizer-v2 estatico: especificacao (por delegacao) |  |
| `e846623` | `7939ad5` | `564f657` | 2026-10-28 | F02(document-inteligence) [EXP-025] organizer-v2 (v1 congelado + pistas de referencia), escolhido na validacao |  |
| `f8ab9e0` | `cd22f1f` | `d452003` | 2026-10-28 | F03(document-inteligence) [EXP-025] teste, paridade, resultados e ADR-011 proposto |  |
| `6bfa1ad` | `a58ca11` | `014b5ea` | 2026-10-28 | F04(document-inteligence) [EXP-025] ADR-011 aceito pelo usuario, com a ressalva da H4 |  |
| `c8a5082` | `58f83a4` | `e483caa` | 2026-10-28 | F05(document-inteligence) [EXP-025] adaptador de referencia (E1+E2+gating sobre o v2) |  |
| `5c065c6` | `79ff2b9` | `d485ea1` | 2026-10-28 | feature — organizador v2 e registro do feedback |  |
| `209964c` | `b005319` | `82ae304` | 2026-10-29 | correção — laço de redirecionamento no primeiro acesso |  |
| `960a10a` | `f429db9` | `f6555ca` | 2026-10-29 | correção — contraste dos temas Grafite e Noite Suave e conferência visual da 086 e 089 |  |
| `6d496e1` | `befb8af` | `43edc71` | 2026-10-29 | correção — contraste das telas nos temas Grafite e Noite Suave |  |
| `e9155f8` | `bb23d38` | `eeedb01` | 2026-10-29 | correção — contraste dos temas Cinza Neutro e Pergaminho |  |
| `d054163` | `a34f09b` | `d1eab6d` | 2026-10-29 | correção — contraste dos temas Papel Fosco e Solarized |  |
| `a81663a` | `d9be66d` | `6fac7b7` | 2026-10-29 | correção — contraste dos temas E-Ink e Monocromático |  |
| `925505e` | `755e1b3` | `1105030` | 2026-10-29 | correção — contraste no hover e texto sobre o destaque em todos os temas |  |
| `14f8901` | `638f3c8` | `4331986` | 2026-10-29 | F06(document-inteligence) [EXP-024] revisao do usuario registrada e contagem dos registros reais |  |
| `3445852` | `bba4880` | `021fe24` | 2026-10-29 | revisão — página inicial objetiva, sem duplicações e com SEO corrigido |  |
| `c063c6e` | `52871cc` | `d394ff7` | 2026-11-01 | revisão — página inicial com carrossel, bento grid, vitrine de temas e animações |  |
| `4a6759a` | `0cf6bb8` | `d2acbc0` | 2026-11-01 | feature — header leve e variante neutra de botão |  |
| `e06b925` | `a043d05` | `cbdb228` | 2026-11-01 | feature — endurecimento de segurança e privacidade verificável |  |
| `2b69b80` | `0c852cd` | `a770e20` | 2026-11-02 | feature — correções da capa e gerenciamento de capítulos |  |
| `9477f80` | `baaf025` | `c673f95` | 2026-11-02 | feature — mudar estudo de capítulo |  |
| `fdad9c4` | `0d65c28` | `1c1ddac` | 2026-11-03 | feature — painel de sistema com segurança, backups e soberania dos dados |  |
| `d1d2e34` | `ae03894` | `fdb86fe` | 2026-11-03 | correção — teste do servidor local aceita o bootstrap de aparência na raiz |  |
| `d410760` | `3641c68` | `0f47ad3` | 2026-11-03 | feature — revisão com baldes por dificuldade, sessões de 5/10/15 e gaveta de contexto |  |
| `655b52d` | `e866439` | `8c22582` | 2026-11-07 | docs — handoff de auditoria-responsiva-e-botoes |  |
| `a6b520a` | `b8a3cc6` | `a35faf4` | 2026-10-27 | feature — autorização antes de gerar backup |  |
| `258e356` | `e0e66ce` | `54c7ba6` | 2026-10-27 | teste — isola o banco ativo da suíte do backend |  |
| `6874593` | `e60d745` | `476bd77` | 2026-11-07 | docs — handoff consolidado, handoffs laterais e spec 097 renumerada |  |
| `e6ad68f` | `8c9ab60` | `0a131bd` | 2026-11-07 | feature — destaques com cópia ABNT e citação literal |  |
| `da4a675` | `f6f40ff` | `00512e6` | 2026-11-07 | feature — importar com dados da obra e prévia da referência |  |
| `d17ee7e` | `a68676d` | `5297907` | 2026-11-07 | feature — amigos com leituras e estudos em comum |  |
| `1ab3ae8` | `e4460e0` | `c6a8fd0` | 2026-11-07 | feature — landing com desafio F12 e custo com fontes |  |
| `f7dbc58` | `bfa97e4` | `45e1589` | 2026-11-07 | correção — itens reservados do 0.10 |  |
| `0214933` | `d5ed7ad` | `b13db1c` | 2026-11-07 | correção — testes de código-fonte indiferentes a CRLF |  |
| `09ec40f` | `f1dbeb1` | `a403439` | 2026-11-07 | docs — fecho do lote 2 do 0.10 |  |
| `e433f23` | `5be8409` | `88f8961` | 2026-11-09 | feature — estados de leitura do livro |  |
| `22b3b32` | `2346f2c` | `ce69ff0` | 2026-11-09 | feature — bandeja de triagem por capítulo |  |
| `a5354c4` | `ebfc8cd` | `a14abe8` | 2026-11-09 | feature — importar destaques do Kindle e do Kobo |  |
| `3480a4a` | `99031d2` | `f42ac67` | 2026-11-09 | feature — ISBN sob demanda, editora e local |  |
| `b1db1e9` | `222df58` | `a1d3782` | 2026-11-09 | feature — referências em ABNT, APA, BibTeX e CSL-JSON |  |
| `fd2c5fc` | `6b6de66` | `d256593` | 2026-11-09 | correção — nome da chave do capítulo na migração 0035 |  |
| `8220843` | `9946a82` | `774ea8e` | 2026-11-09 | docs — fecho do lote 1 do 0.11 |  |
| `e95ea5e` | `dcc01c2` | `c74dd85` | 2026-11-12 | feature — léxico de conceitos e menções a conceitos |  |
| `4bbaa22` | `3a25641` | `6a83108` | 2026-11-12 | feature — validador de paráfrase |  |
| `15a73a2` | `b208989` | `ec50096` | 2026-11-12 | feature — evolução da revisão |  |
| `04b859f` | `5b8829f` | `982149f` | 2026-11-12 | feature — receptor do Readest e JSON do KOReader |  |
| `18d8180` | `137be17` | `285b617` | 2026-11-12 | feature — recorte e giro da foto na digitalização |  |
| `442ddf6` | `713c9bd` | `abbdc5d` | 2026-11-14 | feature — cadernos de síntese com transclusão |  |
| `9a93645` | `24aa302` | `1de8d06` | 2026-11-14 | correção — teste de desconexão da digitalização sem corrida |  |
| `804f497` | `2ab2680` | `a4bb8c8` | 2026-11-14 | docs — fecho do Roadmap 0.11 |  |
| `af2d806` | `0b38281` | `58056f3` | 2026-11-14 | docs — banco ativo migrado até a 0039 |  |
| `0c8658c` | `d71e42c` | `e57d494` | 2026-11-14 | docs — roadmap 1.0 vira 0.12, com versões no rodapé |  |
| `0c7d9b6` | `47ef8ec` | `630d42a` | 2026-11-14 | feature — versão no rodapé e evolução das versões |  |
| `cb0ed3e` | `3700bdd` | `4d573b7` | 2026-11-14 | docs — planejamento das F0.12.08 a F0.12.10 |  |
| `8834575` | `054fb81` | `4d573b7` | 2026-11-14 | docs — seletor de idioma no 0.12 só com a fundação | unido ao anterior |
| `927c4a0` | `1f32ca0` | `04ab36b` | 2026-11-14 | feature — estudos publicados na web |  |
| `9f8d3ac` | `546cfaa` | `b40cf43` | 2026-11-14 | correção — classe visually-hidden global |  |
| `55b9279` | `1b7bd8f` | `d0b550f` | 2026-11-14 | feature — importadores de biblioteca e destaques |  |
| `a019e8a` | `221e430` | `29628bf` | 2026-11-14 | feature — feeds RSS, Atom e JSON |  |
| `4b9aee6` | `d5346e3` | `afa08f5` | 2026-11-15 | correção — teste de indexação do /compartilhado após a publicação na web |  |
| `0dbb573` | `40933af` | `94cb16f` | 2026-11-15 | feature — exportar o livro em JSON Canvas |  |
| `6265e94` | `6d9e445` | `081d46d` | 2026-11-15 | feature — oclusão de imagem para revisão |  |
| `c491020` | `2d034d6` | `d05144b` | 2026-11-15 | feature — círculos de leitura com trava anti-spoiler |  |
| `67c3f91` | `92eda46` | `a5c9826` | 2026-11-15 | feature — nomes mais simples nas telas |  |
| `1635683` | `c94bf86` | `ce44754` | 2026-11-15 | feature — seletor de idioma (fundação) |  |
| `520437e` | `f372657` | `2e6a187` | 2026-11-15 | feature — pequenas melhorias de usabilidade |  |
| `443fdbc` | `c523685` | `36357e3` | 2026-11-16 | docs — fecho do Roadmap 0.12 |  |
| `b49a5db` | `5dc20f9` | `66e2f2d` | 2026-11-16 | experimento — EXP-027 spec e harness da análise das 50 páginas |  |
| `dbc3ff3` | `a55ca1d` | `9f856cc` | 2026-11-16 | docs — objetivo de modelos próprios e ajuste da spec do EXP-027 |  |
| `c1e5f9d` | `f3f5ad5` | `2a89547` | 2026-11-16 | experimento — EXP-027 lançador do baseline VLM e registro da cópia exata |  |
| `b86dd61` | `2839e9f` | `2a89547` | 2026-11-16 | correção — lint do lançador do VLM | unido ao anterior |
| `ff4c450` | `22002a1` | `c1a5552` | 2026-11-16 | experimento — EXP-027 modo só texto a partir da exportação Markdown |  |
| `5d35b0f` | `fd00d35` | `c1a5552` | 2026-11-16 | correção — lint do parser da exportação | unido ao anterior |
| `0ec4996` | `e230053` | `0730d19` | 2026-11-16 | experimento — EXP-027 referência da exportação opcional e estratos configuráveis |  |
| `a3205da` | `108e5cd` | `10f3bdf` | 2026-11-16 | experimento — EXP-027 conjunto de teste congelado (20 páginas) |  |
| `f74145a` | `2165637` | `10f3bdf` | 2026-11-16 | experimento — EXP-027 manifesto do teste congelado | unido ao anterior |
| `be5d91e` | `b76bcd6` | `d0b1f03` | 2026-11-16 | experimento — EXP-027 importador de professor externo |  |
| `181d7e3` | `0b127c9` | `30b6cb3` | 2026-11-16 | experimento — EXP-027 prompt do professor externo e professor nas páginas de teste |  |
| `430dc42` | `5b3c518` | `b78cb53` | 2026-11-16 | experimento — EXP-027 relatório da Etapa 1 (modo só texto) e pontuação em nível de página |  |
| `8186f1a` | `f691d02` | `fddeb8f` | 2026-11-16 | docs — Etapa 2: prompt de pesquisa do replanejamento 0.13 |  |
| `de0a582` | `5bd7ab9` | `15be155` | 2026-11-16 | docs — Etapa 3: resultado da pesquisa e plano do replanejamento 0.13 |  |
| `7726c0a` | `e8c60f4` | `9110273` | 2026-11-16 | docs — Etapa 4: roadmaps 0.13 a 0.16 e trajetória de modelos próprios |  |
| `e398ac2` | `6b34b08` | `5fe3902` | 2026-11-16 | docs — prompt de revisão crítica e ampliação do plano |  |
| `66daeae` | `5c861af` | `3d1ba97` | 2026-11-16 | docs — plano e roadmaps v2 após a revisão crítica externa |  |
| `efdec9d` | `cc79aaf` | `3d1ba97` | 2026-11-16 | docs — plano e roadmaps v2 aprovados pelo usuário | unido ao anterior |
| `dd91e4b` | `e49277d` | `ddba3f0` | 2026-11-20 | F-DI-13.01(document-inteligence) ferramenta de caixas e linhas |  |
| `08a5863` | `6534958` | `a9c03ad` | 2026-11-20 | F-DI-13.01(document-inteligence) registro das fotos do teste em baixa resolução |  |
| `59fade6` | `ee7686c` | `9a461f4` | 2026-11-20 | F-DI-13.01(document-inteligence) medição da primeira página e aviso de linhas pendentes |  |
| `6d4dc96` | `f3c74d0` | `be71332` | 2026-11-20 | EXP-028A(document-inteligence) spec, sorteios e rascunho alinhado |  |
| `cd98681` | `ae8d2c6` | `a549089` | 2026-11-20 | EXP-028A(document-inteligence) ponto de controle e correções na ferramenta |  |
| `00d70bb` | `f8e36f6` | `b0c6226` | 2026-11-20 | EXP-028A(document-inteligence) resultado parcial com 4 páginas |  |
| `8795d70` | `7a0beb0` | `a438b6d` | 2026-11-20 | EXP-028B(document-inteligence) decomposição do erro em 512 px |  |
| `be3f5fa` | `23234fb` | `1296883` | 2026-11-20 | docs(document-inteligence) roadmap v3 do leitor geral aprovado |  |
| `74b575e` | `26892f4` | `0d10b88` | 2026-11-20 | docs(document-inteligence) estratégia de aquisição de dados v2 aprovada |  |
| `4530d40` | `29cbeff` | `b6c4bf3` | 2026-11-22 | EXP-043(document-inteligence) amostragem das fontes de manuscritos |  |
| `3d7875c` | `e6ee2b6` | `f5956ef` | 2026-11-22 | F-DI-13.03(document-inteligence) catálogo de procedência |  |
| `839e1fd` | `a15a15a` | `8c8e6b1` | 2026-11-23 | EXP-031P(document-inteligence) quais fontes abertas ajudam o leitor |  |
| `2b6601f` | `c717f78` | `e4ff357` | 2026-11-23 | docs(document-inteligence) estratégia de dados v3 aprovada |  |
| `dccb00f` | `dce8c5c` | `4ad9168` | 2026-11-24 | EXP-044(document-inteligence) fontes em português: a BFL ensina o domínio |  |
| `3e01b4d` | `c491e21` | `261b968` | 2026-11-25 | EXP-045(document-inteligence) BFL sem perder o inglês: receita 75/25 |  |
| `92f0ab3` | `ec8f091` | `eb8e500` | 2026-11-28 | EXP-046(document-inteligence) busca de manuscrito moderno em português |  |
| `502d1c5` | `fc54d2c` | `b997a50` | 2026-11-29 | EXP-047(document-inteligence) LdoD na receita: uma mão só não substitui muitas |  |
| `294900c` | `21748b6` | `51f97db` | 2026-11-29 | EXP-048(document-inteligence) G1 com taxa menor: 2,5e-5 vira a receita |  |
| `0f5d8f3` | `ac776fe` | `dba8646` | 2026-11-30 | EXP-049(document-inteligence) treino mais longo não ajuda: receita fica com 392 passos |  |
| `a4e1ced` | `a8a0c71` | `6e356d9` | 2026-12-02 | EXP-050(document-inteligence) medida em 512 px: o tamanho não explica o autor |  |
| `c90a5a3` | `47ed26a` | `5c68210` | 2026-12-02 | EXP-051(document-inteligence) erro do autor por tipo de palavra: está na palavra comum |  |
| `dd0be6e` | `e511cd1` | `9443af0` | 2026-12-05 | EXP-052(document-inteligence) recorte das linhas do autor: polígono endireitado vira a medida |  |
| `2b8eac1` | `c53471f` | `7d60052` | 2026-12-05 | EXP-053(document-inteligence) folga no polígono não ajuda: medida do autor fica no A2 |  |
| `f8c976a` | `9119026` | `63a40b5` | 2026-12-05 | EXP-055(document-inteligence) Emuru não passa no piloto: 27,5 % de linhas ilegíveis |  |
| `065b129` | `51a1274` | `4431d4e` | 2026-12-07 | EXP-056(document-inteligence) Emuru com a parada corrigida ensina mais que fontes, mas não substitui o português real |  |
| `51cf8c3` | `19796e5` | `a9be67f` | 2026-12-08 | EXP-054(document-inteligence) VLM local lê bem o BRESSAY, mas não a letra do autor: sem professor |  |
| `89527cd` | `561dd2c` | `8e19c4f` | 2026-12-08 | EXP-057(document-inteligence) modelo de língua na decodificação: BRESSAY 23,2 % → 15,4 %, só para português |  |
| `8cefe03` | `cf58b33` | `e835dcc` | 2026-12-09 | EXP-058(document-inteligence) modelo de língua em inglês com escolha por linha: GNHK 14,6 % → 12,3 % sem perder o português, receita única |  |
| `7ababd1` | `e2c9943` | `ff8802d` | 2026-12-10 | EXP-059(document-inteligence) levantamento técnico e spec do modelo de língua no leitor do site |  |
| `075ff33` | `d313f68` | `68a5a49` | 2026-12-10 | EXP-059(document-inteligence) modelo de língua em domínio público no leitor do site: BRESSAY 29,3 % → 21,1 %, GNHK 15,1 % → 12,5 %, cabe no site |  |
| `4179ebc` | `2c10152` | `70f46e5` | 2026-12-10 | feature — modelo de língua na digitalização |  |
| `a1d5cf2` | `a4f252c` | `c847167` | 2026-12-10 | EXP-060(document-inteligence) spec do português em domínio público para o modelo de língua do site |  |
| `c13dc90` | `7601e08` | `c412817` | 2026-12-10 | EXP-060(document-inteligence) mais português em domínio público não melhora o BRESSAY do site: o motor fica como está |  |
| `6f26e9c` | `448bef1` | `a071ac5` | 2026-12-11 | EXP-061(document-inteligence) spec do leitor só APPROVED com o modelo de língua do site |  |
| `a50029e` | `f1f389e` | `664d4be` | 2026-12-11 | EXP-061(document-inteligence) leitor só APPROVED com o modelo de língua do site ganha 0,5 ponto no BRESSAY: o motor fica como está |  |
| `8bd4798` | `23c8707` | `85751d3` | 2026-12-11 | docs — organização da documentação |  |
| — | `2906b2b` | `5f2873c` | 2026-12-11 | docs — histórico sem coautoria de IA |  |
| `c8dcb55` | `43ec848` | `0583694` | 2026-12-11 | EXP-062(document-inteligence) spec da descoberta de manuscrito moderno sem transcrição | commit local do EXP-062 na época |
| `fb3a2d8` | `55c9bff` | `be17358` | 2026-12-11 | docs(document-inteligence) rascunhos dos pedidos de licença da BFL, do BRESSAY e do FLY | commit local do EXP-062 na época |
| — | `6664606` | `983aa2a` | 2026-12-11 | EXP-062(document-inteligence) manuscrito moderno em português com licença no item não existe em volume na internet: coleta encerrada | commit local do EXP-062 na época |

Hashes completos (original, spec 126, atual):

```
485b29ac975e66300086eb3bf21da3d97f635508 485b29ac975e66300086eb3bf21da3d97f635508 485b29ac975e66300086eb3bf21da3d97f635508
bad80997f4322001e4b79bfa308798a4456b9cc0 bad80997f4322001e4b79bfa308798a4456b9cc0 bad80997f4322001e4b79bfa308798a4456b9cc0
3d7fb06e5c11b0fd288eccc7483ddcd86ee84645 3d7fb06e5c11b0fd288eccc7483ddcd86ee84645 3d7fb06e5c11b0fd288eccc7483ddcd86ee84645
89dc0cdf7bb18b4e6887ffb7dc98584d087ff933 89dc0cdf7bb18b4e6887ffb7dc98584d087ff933 89dc0cdf7bb18b4e6887ffb7dc98584d087ff933
9f19285771abd42c21b8389bca5100e6e61acfcf 9f19285771abd42c21b8389bca5100e6e61acfcf 9f19285771abd42c21b8389bca5100e6e61acfcf
cc48f1630f84e81661679112f70d31489d6e2c13 cc48f1630f84e81661679112f70d31489d6e2c13 cc48f1630f84e81661679112f70d31489d6e2c13
5218cb1cffc4b5aa04621727ce3e0f2cfc83288b 5218cb1cffc4b5aa04621727ce3e0f2cfc83288b 5218cb1cffc4b5aa04621727ce3e0f2cfc83288b
2e5e749cfadc4adbad393867b65f150be72f09af 2e5e749cfadc4adbad393867b65f150be72f09af 2e5e749cfadc4adbad393867b65f150be72f09af
9e673050f2902a9f59323738c213875bf37fed73 9e673050f2902a9f59323738c213875bf37fed73 9e673050f2902a9f59323738c213875bf37fed73
a314541094167c823b2bf692158f953d56f98665 a314541094167c823b2bf692158f953d56f98665 a314541094167c823b2bf692158f953d56f98665
3c4b1e5fe055501d328b2708235cc7710521b59f 3c4b1e5fe055501d328b2708235cc7710521b59f 16ebb540f4afaa2e2727bfb96b0e85b1bf7cf497
3a2cf72bc93fcd1c2b84e1446b32dca4b5c95098 3a2cf72bc93fcd1c2b84e1446b32dca4b5c95098 9f3210b6ae02a3cf70d8922a73e1bc3a9fd3e29a
af456097c2d0917491fe82a8c0860fe1bd148ff5 af456097c2d0917491fe82a8c0860fe1bd148ff5 dcfc3dfb4021134948e0636c1d61f9c83f5b93a5
11be65390d7d20e333c8afea320ffcfa700f1ada 11be65390d7d20e333c8afea320ffcfa700f1ada b374320230905a9a2e7f280e8686330ba45378fe
75032108962757ede284dd500315611c52696d22 75032108962757ede284dd500315611c52696d22 ff225c17a0fe0cba7df229c133ea0601960d0a1b
312ddcaf5b61d9e82defddc59e0de0b1fc4479d5 312ddcaf5b61d9e82defddc59e0de0b1fc4479d5 7497b00b48da7da82e853ea0cda13c1e3f26d401
af8c5208d61c01750d1dbac7300c6cb065916bc0 af8c5208d61c01750d1dbac7300c6cb065916bc0 5aa0e3dfd7b5d8a950d9aadcd931f122433a6518
c6fb64514f15d26ea4643a216dcadc70fc16eb47 c6fb64514f15d26ea4643a216dcadc70fc16eb47 9424214a8a1b948e3902842be98926179a11553b
25e8e1022a7a76a97fad00e493e6d9698db4c95e 25e8e1022a7a76a97fad00e493e6d9698db4c95e 661b2d7602e0e1e05c6ae7aa65612a94bac42d45
82e08c123f89b4f5641d6281498d8778a29dadfb 82e08c123f89b4f5641d6281498d8778a29dadfb b460d5c573a31409472f9bf50be343f528598ef7
6381323840d3d8abd4f52392d02004af2686e213 6381323840d3d8abd4f52392d02004af2686e213 8d4d4e3255d43bc8bbab61a7b2c38e1ddb81c843
6192e3bd82e0503af98e52385a86756a78d090d9 6192e3bd82e0503af98e52385a86756a78d090d9 3ac4bf617c763d2576e1a981d4c9b5be468531f7
7b44735cbf29565ee781a629f862c7142a2daecd 7b44735cbf29565ee781a629f862c7142a2daecd 1b47711f9107c1d7ed8df7d869c5e726c6cfd561
4f3029fd395421450afcae30c06617eb2322e434 4f3029fd395421450afcae30c06617eb2322e434 b1747a493d9a80a685cd1c293d2b59db6a6a325f
305c7663bc50f6f8e0f6278374cc236a7021259e 305c7663bc50f6f8e0f6278374cc236a7021259e 9eeec887767acb72b25cb93884f46a4e03f9b8cf
f4394fc3cb4b40dfb668d70059d3657dba4caf8a f4394fc3cb4b40dfb668d70059d3657dba4caf8a 4350712a609bb57e7ccc868fdc9b6d736ea2fbb0
d1a74291dd0a2fce41d8f95c123dc31094f0a81e d1a74291dd0a2fce41d8f95c123dc31094f0a81e 02ec0758b0b96d90408684155fce2208791b5f57
685fea3b2642f2c8cdff56812d5cdf653ffab00f 685fea3b2642f2c8cdff56812d5cdf653ffab00f 778548a40d8a2e4516bc4daef957241f7deea130
33c293fbb0f066cb0c28a4735cd63e08e2de0b4c 2349e774c0b7df91ff45a6b895145eb364265473 fe2461ab03ddc84e6143d201f5e79eb4e48a6c63
bce7659c5fb7cef152d262feb4b4e35dabb7bf2c 44a6da3267206862b8d7f203c9b7890d06b7c6d5 c3781721d4fdb7a1a04edef5150916296426df2f
ee2e5fe76ff8893ca4721a5202cb37f5c3f3b4a0 16db5d87ba63434bf65d66bf2c9eecfe7bd955c8 c101a4d908279ecb726a8449c6a5e8632a2bb414
0b47660dbe6027507b32ba006ffd8a1c14098210 ab205acdec484b30885077539df0ce32502ff17c dca08c27ab8ec89d796421943fae0017da387ba4
277d5e2d04ca7da680447f07520a11c71053cdb2 2533a305518e714634c90505842b442c751e7110 1540a4593e87b8c89f09c43c6604fb3ecfdcdddc
e2f49793496d4ffdbfdf1c17815fc54daea2c50d 8fc5843c0739cde3ab2215893397024d4f17341b 0c673525ff41ac19a79376c87331a0b87394a14b
e0e4600144a36142edda2e53907ac4d777357a0a e4a3accb5cc05bf02cbd128038eda8d66b58f77c 34347210cf52472bd3e9a62c5f1a2a0a7fd82bf1
ada6c511b6603893d8cdfd78eebe2fe835121586 58ab31a97330ed55f93925c4820e75057d4071c6 70f9c1d8565c0b4f8e86dbc5ec8a67eeb7208e74
e774817d58e7391dc470980f4ba5296cc6b25049 aa45b11714015a61709ebc1e0e7df81c6f6b7a87 a515d9bb292634fbad996e1f0e8c64ab717acaac
2b5c3cc22f1709809a30f43cc0207109e3653383 ea37c99ae9a70ca7d9b7628fe361620fdc508f27 79c76bc2623d7a956196b07f8725b07087e55065
bca1b2d2fdb07b55c9469ac6b5a434d7d72bff14 5b4311e804d27b756448b251e3aded0b899eba63 aeac1e07877ae5ecf69ef1605659d98a92eefe95
9cd6fbcaf90be31a7c8c1060915c076a15a063f3 0b1da3354b7d7b5e7fe28e524a1a40d99a88c7d8 288bec691dff4c3ec1eac99561b18fdf5b882e88
afc29ce64fe94af73ae8ee419202ea4adac68063 f8de1638f7e2c149d21e91ec0e413fe1996060d3 181143affeb14395faebe9d9b7eac1a1f0935329
2da4895926b61640113e203930abe401a6d48c20 a8a4f57175a7ca208b5c74662d3d8f8bcb42530d 122e4db287484d1f4fe38aad38d0abebca3e8d63
d228b1633c0fe35c1aa68dc30e62d8d578a99948 40095645fcb4bfe8b01b7f4f60e647d0eb7823c9 09bf8e5f6d9e048a8ad69bd977d91a5fc0a8f7f7
59c7f278947f4ce95c093512d47072a098298eb9 4eb44f27bcfdc6c035674c70188336b507a64c40 44bdc3ef6e4504c0f25aed6513d4d1fb8ff31c28
009b019ec23cf69376c843901511f1df3818797e dee06913573e7123b5fd5ed342dd59739f38af2b 65746155d8feb6b64ae4f044055104e5af0eda1a
50e62f23064ae0c5c80123eba1eb20653d9299e9 c42fa66023cf6c6483f6690f2768d233a412a233 4a2d87559ca91edeea3c773b8de3eb2f7410997c
15fab204a6541b499286cbb255767eea995f9758 09a2cb54c819bab68bf9a5d2ba42f0f2408f8112 e040b0450f77c44b0066d8998a9dd746c799314c
a4a81fe94c90933403171848c8b80991d02b6c84 5dfe98f48b382d5656e11080ad915d76d59164ae ce87e88e72216c81774e87d9b55363e7ee4ffebd
cf4c30c866003374f97969e725393c06673f1a19 956f21a187030bee24959b87c2d696c81f6887a3 e55685708a374d20f9b7c6b8cf89c200ed1754d1
1c6d890c5a04aa90165e72866f56c64edecf7de8 ef9b88ee000ef7391e5a03fcbad53bb3937e2e76 36a765389cd5d2211d0cef3a97888fdd873dc4f6
7f389d94c05c0947ba2f8dfa6993ba4b3fc3e062 f35a5d081d71445605a6f752943740cf717bc204 9d9b5d97d301d0379ca7e18bc0ab2c773e747bd5
ea1d2f630c81e0179bd20d37a5f3d4ca8bf6d6b4 88ded92bd240cda792b3b06947253c59ea011f7f 614a77f97c2a33a3da8d1b15a7ad6f1d31d76d86
88cde97db69ca3fdcb2c0f9b9ca2dd327e1d5e7f 6e0402b8cb457a6fe6921107221ec6634ed83fc2 98da6edbadccf4a018e6e642bc963c2ef2968bbf
82b9646b66778f9f3ba7a345f645bebb5cdf19cf d613bf94855991be3f10daed79098c349679bd62 710da913d128e2cc1a999ae6d70a85f28164959f
2f4b446180d475672d44dc8184ed1e62448a0e63 bb43d357e6928c14d0927bf8bc802ebd7000f3d9 7b73385bbf44fc9f529be955e04014798f869cd9
218a1b708931cbbe8e62ce3c10bdbeb902bba1c2 5bd223ddccba4b0d8fa140afee663f822adeea81 ed13d1075a3b08e4215ed17607f33bdb54bff260
1a730e8fdbc9f734ac09d7fff8397bb01d94e3ff c7bee459f2c1520cda3f5e33562d75be1c6faa86 fc06fd30672577162add6bf166d07067a865ec4a
822b9f2c01ee573e8232f4dd543ba0d54afea408 71403ca4c2f2ae783cb5554b7008f951f8cbf2c2 21135e0655ac5f29b422db5a52a2552dad20125e
fb3b8b374b4a31aa19f53e86a600f65f32f567f2 be317398813349c23e6a8153f645803f467ad350 7beb08e2027134721d357f762ce7fb790f2c410f
3c92817355151aa7a31b037c6237fd78eda07aeb 5de9f324ddec7c9173867c439edb3ebb12a6cb0e a2c2a039726d180eb1c81d79188d090dd6a8c695
d386e5340abd5e25f5384d4f34b628ac167e49c9 ae8bcded4f69ea547499238e14c562790bdeb478 fdf8c6149498a6d14734fcd1f0a2cab98446b22d
9c6cb024f3f115c5c70b6a32f663ba3358bb0624 1c247485265b66a0a47452800ed2147bd8b8578b ef659d4b4c432f72870427d25eb620f063c202bc
247a270673e111e4b417fb773898f6b82812543c 50c5d2881e687e2e15b06e3a92b99a3f9f48d9ed 8853c52b0173d9020026c287bd5d229ace117c6a
971b70afef87810f84cd8d25582fec86d1b0ead1 0b92bf935357d9b8d49821ccfe60c20926e0f65c b35b49a9fc0bf5cfdaf152e1de7922ea39109553
d68f7a92d1e41c3fcd1271702a6e1a72f27eb13a 45c4ec03c8441dbaa7c84b78108c085a90744cc6 ed0c345d2b02db7b273ccbda2402149b3ed209e7
9b1f64cc1ec5314241b88a22b0f510934d26a9cb 0d12b9b1f857f93aa15596dab780ed161a257341 f18125031c4a26bce202058abcf368ba4c9086e9
f3b1ab9812d73bccbb74fa3bf480610c8ecac7d5 2712851f66ac72c1ab38db8d5db6f60906604e7e cc47c20f9623ef8bf7484db94bef16a263b068ed
16e47560db4c2fc7bb3e9c9f9f6552f5b52a6a91 1b6d275e726a33d383f59475fe2ead037c215277 676058eb054062b05d1b9cbcc45e3567cbc6a1a2
15ffc61629570f4d5ae0f69c93e30acc1f010fe5 bf127ef8277a7aafd09e9e1bdb8d2408e8d2ab6b 676058eb054062b05d1b9cbcc45e3567cbc6a1a2
7398a41f1cb48b0ec7aadc19106043ab936ecc07 a616d0c3834fea42101857d92e9ae811735b0e2f 59767f931091a8614f1a58dcb174cadc542dc68a
a338b4226c6e08b5e9f251579cfd220b51eba02b 387c3131d4a1e3b6a6d4e8e3999495dd117b6ec7 f63924037396f7d52b9c691c09474727a93ce461
e98c722ba365c33076ebfb5d1c6af9555d39ae97 8d8c31d7bd58293e24c4e0576e84e18f4fd48515 e792014fecac764d67ea88d0c47c1e07296229a3
a4452ed47d08ea69883db39a88169629926fd3c6 c7d6c9e3ea968afe8b79291be5809629742d5a7b 1b66c5fae45e8e95c18261137cd876fc94beb221
b60aa70fb7fd5db65b2f31343919e773d473c0b4 884c181dd5e91d92722a6d22f2dc02bdbfa76321 1b66c5fae45e8e95c18261137cd876fc94beb221
5f8418c01df21f20b92a65a62415df4f77453bc7 8586c07456e0fcc79eff52f8c06e7083421db09f aeadec6f8f25dc2078b83ad08044a1e62e214019
0a5441007dd2ae5fe84332183397d4861120e68c 4f2975ed106bddc2e0e8d8aae17a7d2a86794714 35cacde7eff2276ec14fe6ab79ccdb887dc3a1bc
2951361b59d078305f8ddcafe9064ea9b0b0713d 65cf666f15c639b2e2c25354baf749082d67a462 c2733279f2dcb718abbe4ac93cc393cb5ee1375e
f0dc04d215c60c532922e1ce260604d4c157d926 4bf7e052056e5a1fda1d422a58b6b6577fb605f2 0007597ad36d054cef7af345a04422c58fbc36e3
68e309429799aeaaedadbc369502820d4968c362 8a77352cfe9de0e79f6da69e7f869f6cb9d3a928 fd7445903ccbaca48b087151659c1e065f003a12
2a3c0f975b3a80a52fd28805fb718ff998ef09ca 80b2e643fc8222f3c83dbde763b51aca7a0485fe 3a80b80eaec1af2950dc81cd104517247725b969
3716493c3a5f69b248ff4220920c235fe17e19c0 8a2961ec5a62554200118a1863793d2409b6e92a 7f47e854a9ca585014ae488ae7c566d79372e5a3
2fe4bdfdef5daaff5675db68dad228093131d5a3 1c54f8f2c09848dd64c91f424c7c9151b64a6b74 31d693317fceb2049c805677cb3cc49469babe4d
43f9e3213a770660f9a56e0a5f444506070da470 bb3e3a23f6839153e4e7f45f395dd66c59d1396d 2972da9a992537f1f68a276b787e521149bf6f88
278874654227e74815d406773d69bb52e7108e23 a93afc80d0dcdd077caf5b4306b7836c22648b30 8894f356a22f8e1916603d0959e02551af8fbf4f
5a5b9d302dc2835b93bd09fb9e2ee7e21c83a051 e872805e48ec3d49a5e028cc0312988e9fd1c737 97fcb34e02c8fa881e0e56bef508ef32dfbc91f4
a0601841aacc6007d7f9563722d9066f05a41111 09f33b7d08eeeb1854384eb550e09b086d964d5c 40f48d8048af201308a6f1a56af910d0e7d3ba70
62d580d07f7fc51bae7be3cd834aef8f108553b7 d29da90d1dd184b5a1b452ca1bcdc28a478b60bf 0f82fd494252cdb468a8581be0bc07c7e6013dea
07cfa69a14204d79e1c4f6bb8f02a92ccf010733 0e062e1d485add16d61ef5926ebe18e3a9132875 4853e3ed3643298e0ac72bc502f58aee8890eb3f
d23bbf7812079226688d82ac5ddd9d1e468ce023 770b4fd78b47cc5593db7313f92729b1f03a9521 12bc352bc7d3f71992176d2042ba79f416418e17
b5f3985863415c107b0c2d41b328e5c17d30061f cce393353f04fadf13b5d5ca6c331508f44f4600 ae03cfc8b80d9a10825720a3b42b7f1b6cac4dc1
ffed9cd46100117ba17e5fa7a85b59d4a2a0116e 7b4a0d0626b8b2dcd23af345446ecec31e2cdfa7 352a36ca06c88604fa67322f5513db286aca5af7
8e848474199532ff6c308f78817195efd545f865 1d5bb4f887001fc3545fcd0e2100069709e02710 8bd9de05efb96ca00999e0ee9b59d6a46f5195d8
a4ae5b8db56125379403db11accd6c053c5d4e8c b78f6037bb39025c946b437bd93b43fa92ac4f3a 662cb575dfb2704bbb1c04d7c2b9e79ea2d917e1
464a2d9097d9dce881afe06a579958f84d8d1136 3203c53c9615d578f8d2cb46f17f493cbb5ce183 51dbcdaa837b7780efcf7775940d0b034bd95a62
b03ed60e91cd3268a44f83cfe6803501bf10eab6 dc42eeb350d06bdf2a3f352567b0008cb3da6066 782eee2180774a68813832999592f7fc25b1d8fe
106478ddd98092000b93828ad3b2ceb189b7214f 601da94771dec442c76e82734aa0679fc036b6d2 0e842cbcbd05866f8c928c93f795e47744535736
90254754b8927eef282b1db1f3fe82b63b4cd2a7 1702faf59c383bc2734d1c1eec5a7402e5dd27bf 26b74f529f18ef734ef3e1e97c4e93e5337acd46
97858a43d5ab320544ec604aab349a5838452c63 e7a38754099c462a3a5f2fe770c80d4485474c9d 1ff9746c70541c760416fc529e4c351dfc874de2
1504ee71d0cdd5d1b67decaf1e6c4dc8e41caf4f 4af574637e97075555cc578bf8500c2333606953 e7044535df0f9b4e3b08e1e6e1376e8fe8fe8e8f
c2226daba25771c500ff26dd4df3f3648f5890f8 4102c83386ab6dc5ce0c2cee3bc9b55c3de0996f 6837b54d7857006e06bae3bc63a5df20c872b15d
cb1749025561acb5a36afb21d69f86fe1b35190d 4d2c214bb1787819a3ec7d99da805c8f0c5539ce 0c2441fb36dcb1de0f24515772602bba1b1e77dd
7398da2878ff4855a3db2a969b7054c425672b3b 9316ae8fa42862fd621cd2615e590e34bacf532d 2fcf73a64f0dbe957aa33fc975d928784fab1048
5fe0890f3a5827d0a03bf5be6aaef0ac42ddd16d 47a6d8526285e569a15b840db825ca851674198f 6b8de74da6ed7c7269906fe76caa0bacd029860a
72029d07cd95d330859a5eb0f3756458ab611fc6 64b0c9b4ec29fe9cebdad182710fb93c5129d113 1c458deb35bb576bd47048b200862cbfba7be60c
97f76b72d8c3f7255fd4b54bc82af00b0a8f789e a6ab7d19f0a5700b945eba5fb8a66f85f8eea688 32b8201acbaeb7c57bbc9e3d67692c76171c3275
0b790919a5920f52e01457089c9afe9f9beaa95d 99767fea31617beb5487676dbde541bef47b4d62 0551e06307731487cb59fb7f5e7378f701503335
2b97d6f0f342b58191aa26d49ff9f7f0709ccbe1 3cee32d1b5f60a44146b06c215287f568012b793 2e5490632fdc9e101d82336f3926bc4cdd972824
1774563777b19d1ed348ee28581cb481e1ce9d7b 2f05cd896f43590876e6f28909edb168b8e0f83c 55a5a04dfd7fdafae8b097ed78cccd70e16bb410
607223e2de5308f02cfd58d44153467f48f8342a bc665ac125d51d9b2393f0ed0b5937e73d6570b5 0bcd2eef90c76b9c3e818921d4f4b72634abc66d
d010641ae48d81c181ed83a94c7ce89457aaf55d 8b4e899568ee7626a97b7f1d94c7df65c805e928 57552eb7c222381f685aa70abcdef694ab379584
db86d9c01385281e3b6e074ab4595dae75727647 c1c62078875d9d224f4d856384a116006c2cd3c0 415337353b99b049f47b1f0770c30a4220eed135
13cb3405a6d0669d77b898c41baae7e174b15296 45c440eb2f701f333a9bc3803cf687a56b31cd68 5ac8a7802cdf57c0f47266d11273fea69ded1754
423b7c90e5f03f1cc42aa598d569e74784e28e92 b744f04268932d2b80edc3f9ca0d1626ce8e72f1 6c6b055d359cc275dfe7c0c1fe0a6abffae6a499
16d51e55f8ffab808941becdad4ce747e6f67665 9afeabc1004df61c44cdf9b6de7a045dc8fc43fd 1beaf26c717dfabc280901d35cc6cce519a43d93
8684998e909b2ad6e74071ec8554333a5a8461b8 ff1fcb050563c48464baadadbfbd2a248ab95f69 04a3b949606f6b079e8534962fff9b1d2eded1e0
22598adbfbd265f7a461eaf27091079bdcf05342 5e2ca4018e3800cbcc84b9482b7273a49f2770ae 5d858fe304e410e89c37bbc6721f39c5d01164ae
383c52daf4f80088c6ab2b993c92f9e6dc74d5b3 5a207a4d2f4405c77eab15b9456586164af3c95d c023d4ca00a626c63b438a05476686c6a561460e
64f981b84697022fd8da686cdb3b4268e30a6319 969fd43e7731b5841a0cf8ff489947248924b1ca 7a8bb4724e35d8e3a969a41ebb876c736e084d98
b9e4aa3f2a31ca5684a624dfd30c646603543b6c 5e16794ba4b93b91811ae88b19c380e7fd135d12 8e3f2c53abc451fe46994ea7d7c5a44b65bd99d7
8bf4e5fbd69524cdb964feee42c4d154a6891cfa d4aaa355d317644147e86216d886e309c8faac23 921d4dc7babe3eb82759ca277310caceea1b764f
fcaebfe423581c06806df7108af22cceb69edb23 9aa8b246f6459f93e32b1ddf6322738516e7cd1f 3ff2138b6a4d5f8a298c4fc8b86e751da243c2a7
54f68f18965b7f3da00f4b54bb963465e02e4543 3b2bc91d4c5ebf6a7c7ce69a095aa298d30f65ca 494430b91d06bc0769cfef7fc540270df7200f7c
98fcdbf9ad2422500ca6ed07fadeaf9119fef4e9 c6c5b06829657c170d46d7b3ce41394d9f4ea0c8 b0fce09473bcebbc383fa938e6851ee6697bc836
e0854f82d783b79f47c1d12eca86729aa4f4a51b 9c99a5e14d1da20abdf274c6260f7c4d355a12fb 014a60c55e4152d39996fa769e89272d7c7e303c
3ec6fd43ec45d350bdb1228fdf8f1ec6bf5ea3a6 eeb37d13dce85818bddb3c9678fce46ff184cf75 c36f60c5463cc935de4c2c1f5b1aed864e19c4f3
aa3360b8729448b1efd36d3682c35fa11bd97dd4 88730001eddd5dee39e4bbbc7ee2a64c2acc875e 5f633d9c536aa52f0875acc4beb6ae585ba9b228
74c34eafe7b9fb14ba85d1d6fe8dd8026ab68f3b f53d8774c79f173dcd2e94225da3c5810f1af1e7 6f3dbaeebc806837bcf5db45ad8c1559901ced30
2b7d957c37899b605815dad73445819dac100e64 677bedef1e87d342fd2c129734d805ffbc600685 3abdcd65b0f8dcb0633de42f945bb3736d475c13
8c858532b90512122897eef995b424c7799a241a 6d5c191e9ee2f8250a89160f0b3e787a7a7cbb6f a46a212f89f35a74e9314843bd97dc42120b4517
e6794898336c236bd8c3790503d8751271c7cd7d 561364612c9a34a6a2e7a968721edb61532f1a75 ce01f1b1dd3746a311c866661be031933716f7b1
0137240a65894e99a08a51da236f00dc6f7e71a4 cc3b09d0ba86eda36de44acdc5a05ca34a9babf1 69d943f5c568740aa1135650ca60c208edd3caec
e6060315971ad2dc64e3263f535cea64b99f291e 7e3860770ce2ed5fc6835baf7aad23a7af76d81f faa577f23f6512c4f308455d305d59e796beaee1
27955f89a193be50fd62a7acdb47edc8762eeac3 9ac11610e3e0fc869c9d6e8bb2f56f4baa9b098d faa577f23f6512c4f308455d305d59e796beaee1
2dec8916b94490faa111937d3122bf83e1660bed f9f5797acf380584fb3cb80c94bd51e9defc08c9 fd8905a898e38fc1bd6f1c95c309b3d604aee930
e62c005a894a4fc7b56fb48c4a89895db304091e 46fcbf388fa1aa829fdf1e0b1bf5be3bb5fe4b39 01a6a4e28b01e36e743edf26cbfe48f21c552c8f
5c236a25bfac7fef3246aff88b082453e4c2f95d cec9f1c8b18623353cfcb2135d9c067f382797fc ee6676df3e05605df279d6a179ea3c2cba67c239
856b4f63ab9eb5aa3d2b8b9dfae9fd62352b723e df031f4252f5b0ed5f5aa2958a114e3f282da8e4 bec39aac90976b71ec5cdef63e02171202c81b55
3b2ceca6232eefa9d8f78b387fd99d98f239e15a a4be415a62fafbfd6214e7b99d9fd7d264aa59e4 6d7d6e1641d5b6a30e3198bfae85da4747d1e8de
83dbf92a6c73bf17795ef745b0edf65bbc39fcfa 37192c0b9c4890152e2424d030cdc16311c9d998 6d7d6e1641d5b6a30e3198bfae85da4747d1e8de
b5e80f67644aff544bbb325693ea19657becdf11 83e0e3114e661db74b3d11dacd41fc3060222bec 93e393c738f278dd26b410d969d81b790f86b6d2
b48cecd9da8d00658f839bb7bc685b3e98d6b771 443ffdd0928d4d6f92829779cb353cb4675334c2 8657f0bb112bc7c8dae10eff9fa2fcc3a4479734
d9788a2f320e0f012eb28e3d049e4d51f643b71d 7aee6d094b8c9bf9d4f3ea38edea7cd6136eff16 fc70413bc3e2630cf4a31acb1d2e65f23ec4d0cb
71df4c761cb3b4cd44407e202650c8f485e64dd0 0dde71595d3348104b4ac959841fed4d2ea633b3 ffa2394c68c220de41f593dfbfd78670cf448848
7a852cf202a0ea81ed2a9ad41b544fe3c212fb6c 22734e1c236ce1c554bf24ece035496a12bbb1e5 d5876f5133efac60af5eca185c54f89d5a1e902c
676a679782a42832af4390555e910e3b19336749 d817bea5d8b050972d018586f62ee7cf1240477a 0fd81a5ab3935c355f7565d5549526912f34e85f
461da661c40cef438e03203759bfa2688695abca 3903916541b63a4b26ac622fd9bce6b0e587159f dd49251f1819c216fa1208d6961d3ef622bda671
9edc903a185f23badcb12d0f4779f874c0dc5c7b 40a1b88cce1bbc790b5e8b25f929daa0fa4a4613 d32b2d3a3659021840b228dcb987ac41b9da8c8a
56fa23e35958f16340176d9782c68ea78c504bc0 546cb7e288705f79f71338035d97ec1fc4f661ce dac90cb0e929b5a4fa30ecc6fdc383675ec93b99
05991510aab9441e5edf06b2e8d7e3579f2b16cb b3a81c2a94653b1836a460e0c9d8d226f77c398c 511210d6565d2df0b8193d9db3cbbb5c3fc949b9
2dbf483617648ea2f9857388da8a0e9301d00b03 e05b45cade91d5f27441e26037c2ac40af8a2bbc 1b477c8df75f6a17b8a3509578bd9310fd1c5050
c4281b92c5b8fc86d876311d1b2313d95c5d4f6a 3e7bd701b92cd23befce55ef2233255bf3226358 81e7e870e8945bae0ce48811ef341f2c7c5688a8
0b8fd55be5b7250f5231eade700b421b3284cee4 0e04bb93ca8f4ff272513eb097954eed38080acd 81e7e870e8945bae0ce48811ef341f2c7c5688a8
2bf2dc1d22eff6972a79f961c45c26212272f97f 34c047bac5cc9393e80390b0d2a269c21e911162 45eba179372212cee5fc1c61da0a0c91ea3710d1
7acb5a978b9de2dec783871d83770fce3cc46922 57d069ed3cd5b95783dead5a4d250d4470cd2b11 45eba179372212cee5fc1c61da0a0c91ea3710d1
91d1721d7f805342e71122077b0e25201f4eb43a 6e2ab9336c271748b9c8339b287eca713c438f31 07930a6917643d29752850d8a64e0ad1d32f2f11
9f5907092cceabbdccf1e64f997fe447ab1ac446 6df29a4661d1ca1ca88e650f8a4da4f106fc9591 07930a6917643d29752850d8a64e0ad1d32f2f11
0d6597af834b5a84a954e3bea7b7bbbfcde4d11a 8b3daa26f25e9aa62ad701b187473736309cb05e 7d187a8efbe77f66af2812489628aebb87c40ff7
1939a79204122755d77a60f7e16cf76884ff597c 916ad673e3105eb98bd7e10d6fc7b4de483c1a13 2189cc9fd677eea76c2c17d455aef875d6737bac
76f47a15d0ffcbca2156d6d8a3bfab2694711b78 ef8366dd9e53960b42731be217bbe65affb98a37 03e0bcb4ab79bc648350a11833fb4e162bdb380a
bc449fa647ff733329caea096fc405caad08c518 fdff40ccffaea3fb873d247ffbce2f0715fb38f2 700a1a7fa5fbe5fb79e6ecc89b828ee9f17ee218
239b711fbed5b5f88016ee5a94851592118581a7 dcd2fbae2e1d41f1b3cba6c650991cf9456152ed 9b26ea735cd463d0333c060a81f77913c2d7325e
57ea2d0de1317b6a0a552933de6ebf2dc61d7b05 5e8057f932fd7080505a60d163f705af25a44417 da1cc49e7476a3ec5c8042bd568b70fdfaba1d5f
33c880f9c9377368715aaf44f7f521ed3bd1059f 7fd49ae7cff8bb03862e6f836e6043677e6971d4 9acccd0c1311b469800f15ebc7d839a3a9418ab9
7cfebfb278f6c2eebb21af9bb4e1c37488d6c224 9cca4fdfe84f2ad08d813e6dc891035fef44d789 e1a7647b8259426e4f6d4ed1fd97494fd9b8650b
d3d522439d0603e686a0376a936c86dc1b5d2b53 df9398b38dcda3f34a2b432f140848477c9a9c8b e1a7647b8259426e4f6d4ed1fd97494fd9b8650b
b21df68d04ba7f579e3fd0df95a8888f1b53a9c0 a77335e482963b8b6f34bc3d0325283d4ebc5c43 76378c28df998a265d1170531b42cdabf5cafabc
d6d296984d2e4e040faf8a73fa3e8f0ddc9ed52a f20f59183b75e42601ab25482a8b024a0a467aa9 324da381f8e9388f4f4e24858afbe95828ef21c0
8c0c3d9b42c558455eb560befe3c4250561f19ec b66eda07fa668feceac498f6fa427f223f13c558 898d604daa533e82a0641c6e80765206dd65ea9c
4018722e478f080f01bb59a0e9930e3e9f369939 3c3c68c0743a73fdcb300df4f3dfde2e65f17f2a 898d604daa533e82a0641c6e80765206dd65ea9c
3b695c54bb431cb0acd56f15c5ff216e00c1745c 75e7565d249826d079dd6e0f09ea09aebb66cef3 c4ec24c5003e134f5b7867a4aff9f6c44e0987b8
2e6d7870a8f1c1a747ebeca6e393cecdcf2df482 f2fc14d6c364f205f81ee036b5ff55ea4e2efc22 2434b588f5f005dbdf046e6ceedcbe52b0cc20bc
2385227d4d8daeca6040d3b0b764bfeca38eb81d 323c5e51ab4f96aa3cd550e72f229ac857ff9cf2 e210bba5cdc08c5e16b855ac7c53e23713e11da8
60f5df6029ea54408f65fb3197f8123635a986e3 210d72d6f5c84ca31144107c0edd6d7a64b6e56e 715809b703d0bbbc774260f1ce8664eb4fcd158f
41d540d227c8a498a921cbcb5c978d88a893f3b7 310f1f7750c6681ab4e8ce389837fe0a1ccf7db1 9889b7adbbde880622df5761e67b77c4ab68359f
b22510b47dbde1167b5a40ae60c0b3ba7f4da610 0075ea2ec0615693e3b4cd498aa22bc06c84c427 6c5c0f3efd06ce7cedfe98f061c64f9eb9034568
0638cef6db2241bdfc272625acf79e81f15f040a f3cfc38977dcf193526d9aebe2d6c72b599f4aa9 0edd12e657c7b78b3fc0454219c088adeef6bbe7
f432ade630feb95c2fdb997d7ab926da1ca7752e efe8bdcc2a1516138e344546b6b66371fb3a7718 0fb33ceb8ae9843bfee06be3edcee08796237f77
b2df6b97fc09f4a6ee39b8894c576bf0181550e3 e70f3011494dbf9cdf7d96c94c771e0fc9ecdf7e a95d95b235dfa4a378d8fddc11cb95288a39b601
ded3b7104dd1e0cd55ee7721f81c9e79e05c1c61 e097d204f928e41616809d8986ac7fafc8dba8c8 8e112b50414c26f6424aac30d59b265aedc5e4c3
9ed2ba6143238945025c0a5b67d659152454aa2b a061f0b79882f4ef7af12e7b761e9f38b39b3759 70b472acf34360b77b2f27e1cd5e6c18d2808eb7
1cb8ad43aecc7e284ea38a87114420bcce18198d 4e865ecaa97382849d71a12c2679a1857a9064ca 9a7e203bb4ba24366de7ab1f6d30fdfc8df0db21
8886586a2dad22dedbff1384bb32ebf946a63462 04b04edc9128acd035984d2d468c2bf58ce0c7fa df8d4347fec7b5c143306ba77cd1a68d7e4d1ee9
9c95000139a410cc57489851914e6fb46e1be81f 291de47fa2755e1dedc096e497c4cb146bc31f5b 4b254d9f6420369875f5b538aa08cf6e2a3ae1c3
56da1c34ce51bc8ff4c6f08b93fd02c992d8fdf4 df69a827d0db72eda0206b41ef752e9dcde1fa23 8435d58acdd960a6060cbe7910024a364a4f2ca9
5d392982cd389a438549421e2ea50240543c27e6 023491c0322b62ae4e2e703f3d146731bb2b671f fb8fbf6b7d7358169c291e566a995703c0866258
2699e7a6bb773d2f1f2f1a402b9fde5f8e92169f c74a31e4c94c3ea1851d50dff1be172462b7c3a7 1ed8fdfadb6636bf8ca67a0ff48bf43cc293d17e
659bc0c45ea08acc3fdec4452e7353617cd83870 2196c766443b1385f21f581e2c3556eb8bdd1315 171a26f3815bed94ceeeb6346bb24e3657b8892c
3716816037b73f2bbc2d86db6b8368556bfdf738 4fd90a2e687bc2d08ccccfa75b14d84c7bf98697 a9bd04459e7f4ae27fb06a0c7d5cb3f16e766060
193e9b2ea352e2ff2fc13d854f16a975be99da4a f369415523f7a500149d8c523ff0753bf2859c00 ee355cbe8cf95c2fc438988c4730523f0eadcb07
58dac1ec719cca090da47e64e4743216b5e1d4d0 891b0a98d8ad727d7a21d3d0e1ed5a146ac5249a c6a9f679f89384e4a30ca94df402982aaa6abad5
88d94b09db1da47dbc90608da475dafdda9f140d 046bf94110c32f44d7e3c319cb07b03d044f486a 5b21ed1e49fdfb421ef30d1128ceef17be21decc
9f741e0ec90d3b9c5b07f98cae5f27248772730b 8a59a674b5ed500c264ca22198cef95d4062437b 3fb114a6bfb5ad04ae58b50cfa8feef8aa7fd08e
32fdb8fd7427403aa8b646232d833eb537d41986 1b25b41bfe73fc209b7c30aab2e455cbd307935b 79db5077698655c0b5466392f96fc5253063d8a8
bf3adbf44db85a01925c84d88381469025f4ce65 83c02245e7a7dc8af2226e1c7b0914b3cc368fa0 79db5077698655c0b5466392f96fc5253063d8a8
3268a59debacd1bbb65812f8e5dbade188b69ed4 c214001989a9263bc1216c2c4e17889fd687d3cb 576cc79c4802b7a5a57d1f8b1291e4b57a11dc32
4599f7a125c0980214a5139b9efb9dc33a409258 2a7ff16be7703fe0ae88bcaeb6e6cf6f1a53fc1a 6ba9fae261772bd62dbd3baba2e8c6716e1dd8ae
9e4920ae9de6205060b1182cf27eacc1d9de1c81 94dce8a79f1ad61feb5aace5e46a4c777af5038e fe00e75b7710385cfb4e89056ed5d7b54642d1f9
7d3eb6448c3131976af2ec05216fbb8b9aae20dd be0d8b7d51e0d08aeb47f3d3a3134ba136773f64 4e8a141bd1462559e226bec466e28ab2d518d6d4
bfe3b9f364c7642fcd58fbaea92e42c329950934 d35044f978b0edcaa3fd42b426bd2a850f47bc53 34e4b247b64ffe9f5ae68ef5f86786bada34d869
50db4fe986ff6efbdcc27fb321ffa2d7bfe52ce2 89ac356a59c232aa57055a84c73142e1cab5e77e e7dc3646a48836833b14b4428a58a64607815284
8e3bbbfd466204dd0c29842846150611a0a73d8e 45b9c68648086f77c69e7102321c0b111e2e199f 39934d8851d865350e7044c49d96e5b41445ccc1
aa9615cce7ad7996574c65b0314c96f33c0f1a34 fbeaedb635255cb7a18becee96447cc3657c5e01 3dfcd05daa4b347f6b2319e02cf5a47b8eab3ecf
bdbf178eda963545edafe929c44f4917757c9296 3f6e0f97e7724965e8ac9d18b06c47a615b04e01 89d8830abcb2d0dd35940fa4ab94f42c02714f16
aaca5f8f223b537b679920d5afc08959c0e24c1b 552945f3c1af14fe84b531c1b3f405d04b1a0522 3465694753feaf7eb80668566356a69253bd4a0d
7a63891e185107c0cdc5a33a433de9891fa20b90 cb1c9454cb6e53fcd07c97934bffc611ee8e97da 57891714bf99e530d91356d131fd72cf3b0ff661
34da7c97a78afa2e507e07df5c05c3ef9c866127 e1c8024203e7ab18aa1d20b57fb0d9fb0c0e10e7 105a2d1e4e732e1b88ab9707c3dfa6762915c536
d919571059ef8b485ca08ac2302187d9aaf9df14 68023319abc71759ac3cbe76a2bd66c49bbac718 d3cc4e2fc3e75a720dc2ce2c1f66b6b8f5607f66
070c9e8fe92e2c9c2053a6d8c313862ab9c37bc4 6a543a5e5aec3e3fda2cc70a5e1292c9d0998439 7bde2e8982aa2be74cc3c9544f7a3938314d8b3e
249fd51e14dbc4a9df02ecd59db1451ae8f48d83 7817906306a8492bdecda276170b3e6b8b90a00d db67fe16e3ed8eb4d5f63a0cf03a217dae5eac62
323731999080cd74cb79f2bec687553e5e6c2cad d174f69cdca6e85b1b524e838e559410b06116c0 78470259338ea4bacf6d26bc0fdc4a10a17a5127
f1f5c8d35587fd12bb212b33aa752a00d730f1df 88f86c3f6b3d6344259eb7e3327edf41b9924a62 282562cc70f8f30769df96a441d7861a8c9c20d2
44bc85f36c579f1ec2cce03dde90d167e2ca43bd 68698b6a14889a4b37efe220a4a07582fe1b22d9 85096dd4ce0a51653ba234403ec12d0f93330b97
e846623d7bf2b3768534a33ae5c1ba1298346268 7939ad5616a4794e4f413ca0ecd6bbeb6f614fab 564f65716094749ef7602f0a1631dca9bcbe596c
f8ab9e06945eb1c261b9c63d03c8ff60593b9c04 cd22f1f6aff191014b1506ade4e4f9cd47016ec2 d452003941454e73125982e4c69bb1a1ad0ab67e
6bfa1adbf1228303a69d811c57c440d436f10da2 a58ca11ef5e27d3d206d351ff96d84df76904491 014b5eafd7a618ea609f7d39084b860e44f3edd4
c8a5082223ab5f70fe407735e9be3ed6f26efd26 58f83a4413c0c4bf31e47ed5fea9524e206d4cc8 e483caa34eeab379eca63fed4b4b2a9c4c754624
5c065c6229b3b2f3a3e54c32a7d64ff10a5c7cb2 79ff2b9c6ee8f1d8fedd33a77a24b052c433d1d0 d485ea1b91246fb333a043068125f3b1d9364dd2
209964c76bca2f60483893b7323ab7958bef2a1b b005319d5f95c57048161d04e77f756a3b04b22e 82ae304838bbfe9c013077fc4c87afe0d0fcebf9
960a10adaf515430c8d194dd48ece3b09910bdd5 f429db9236d196ece4d461b026a3f98ac31f9b6c f6555ca54cf4aedb5a684c4482dd1f37b1396292
6d496e18802595fe56f1c41ed53b4bb0f2dfcf53 befb8af4afc4411cfc8569710671c73869bd7d59 43edc7103f4129473041b6d5525268f04ef562b6
e9155f8305be8dda65d5926f750699300e18f5c7 bb23d381da56b2dc06dacb8b9a505583bfbb21d1 eeedb01751b23c42160cdc3996b8f0cbb642a3bf
d054163f2bf9478ac08900b22d0de85b2aaf6d38 a34f09b09811db483d9577be691bdde4fa4fc2ad d1eab6d578b6039f90d8db0eccd672a8a3cbbf7c
a81663aded8f37988b93538a2342bcae09060769 d9be66dd0f38fa89f63d2b705a8c2584db68fb73 6fac7b72ae4a18b1076469762e0d47c8feae0a05
925505e22ccff7ea6406b0813c9b80ab261851bc 755e1b3ad3cacd73411d7fad5bd24368348984e8 1105030abfe64eed443cb4babc45ee36af2a06f9
14f8901c4b646ae699363cf88e9a4e3fb5ac7af2 638f3c8fbdf188fa05e1905f20fa67947a20e310 433198605a77036215ea3ed43e014cb3a9116e27
3445852c9d0cdd0c67001c5c2e8f58d6105d2c36 bba4880f8fe1c5280f849d959cb3e32cafe8a32e 021fe244eefcd4ce2ecfced46aba960f304dede8
c063c6e844ca529971137a9db09f8e061abce442 52871ccb31598859ae3081d0dc1a052cc4b4c715 d394ff73b7e00d7fae19f97005a7c9c26175c92f
4a6759a6bd23bc1488d9c60ad87e614a90d17831 0cf6bb80cc9ca443024d574fd102473c9e60a041 d2acbc023af0afbb085eb1d4675e1b1381f9c335
e06b925c7b21a5b912fd34e5801a970227007aff a043d05cb7885018b8c28a65670c7ebe63086c96 cbdb2281e89e165998fc90b17feb9269c7c0f1ba
2b69b805a231d0bb28845d501701c687ccd098db 0c852cd88f01e03dacda04db14faed7c6ed12aaf a770e20e74f22fce264a110dfe3e884e47bf55b3
9477f80337c5cfd167f60a98bbe861e30becab82 baaf025a867ea01b587e2ed6832775dfc1b97f81 c673f9573e8c91f56ed493968a34f894e6235c93
fdad9c445c01977b86a1a141e0a9dc5cdfa299e4 0d65c281badb8e9e73832f4387c8d3dfbbee6710 1c1ddac949ddb5591260f8cbb73b368915bfa2e6
d1d2e346e9bb2d7821022791b3dcb3f92bf8337f ae038944e73e7bfef4ffec3225a3a682c6b93000 fdb86fe70243c5582f85c33ed0313069902f471a
d410760d808ea6e2316b3e4a178993d552f30605 3641c68991f75474e35e2cf09420f782fe658241 0f47ad367a3ff255768221c8e5db1c8d4a5e13f5
655b52d55a03341c59e310681cf5ca8bfbbe888f e866439c1eeddb1a2da0b2f3ad13c13639a859f0 8c225822422be1f69462d7531c8ecd60656303f9
a6b520a10ac3865ba8734c6dbca5defe141e516d b8a3cc6d3996ed1a715544039232436460e5e1e5 a35faf42f3d40b9817b3540bb875fb4596bcc38e
258e3569f10b4593eb6c55be6d27b40cd7f73148 e0e66ce6223bf0946a28916074ae3cebd6f2ec91 54c7ba6c91f0f521849a75e89275e74346191ebb
687459336beaf24bb66513a49f9aad59ec811f3d e60d7450c90e0e8542c7841cc82c351d3bbb503b 476bd77269a91e00d01557e3fa36d8a09f83aac2
e6ad68fce00c3d6bff2f50e40954cb83df335111 8c9ab60cb0131c7fe8089146b31d74f3c00115f7 0a131bd942c74e960ec3522eca01b2df18585938
da4a675df0cb794c682e4e96a1b4866e167ffcc6 f6f40ff66f4d4c63ee993e087b727fb05512e88f 00512e63d99e538b37a15cdc6bb98571daba03f9
d17ee7eaf68d9f2840bc9dc4894780d26ea9968b a68676d6f14f05c55df9f00ff255838c3f5acbea 529790727675f8b4cda028a77be998f4ed6d9ab6
1ab3ae8aa25c41b34ff1ac0ec7bc43880584065a e4460e05b2236b9693b10348f4bc6d93643e0b8a c6a8fd005c834299253ceacd63580dc908708340
f7dbc58ee1768a9b62dd04f0bdcd9aa060dba2f4 bfa97e494c97de8a0afec734e992dd8e420e06bf 45e1589f055ab30e10f422843b51fe287d2f5dbd
0214933400ab3e87c8ed4188ca5858c8b0315337 d5ed7adc2c5399be95d11a6002dd9afad04be20e b13db1c822eecc4c8fe8a2123eb514e8bd705a8e
09ec40f181195b41de2a1879352d01da6d786af1 f1dbeb1c2b2bece75d7650a2e96583ae52b6ffd2 a403439ae671a9cae190905a0c2ab62c20709753
e433f23004573a323862991e228489f4b0966fe9 5be84098f9d62f66c34b72a85754a31018179ab9 88f896149ecf2907f7d396c52df923a348fbcdbe
22b3b325e0bac7db60f4852d014b1ac2a0f4da22 2346f2c4c3a3f3b43e09aa208e20f08db3aad146 ce69ff08b910967658eccdb817daa0212b265320
a5354c43f89ca105f0337ffab59cbee27d844e3c ebfc8cd4c29617bfecab4d9caff2544de633ed1d a14abe89f9f122aa2cbe1d30397ec16ec9da9b99
3480a4a5cf120ff5ceca1951b31a793be1e752d1 99031d2b704961cdf1e54f486203a20178388d6e f42ac6794ca1ca342321894a3c233272804f0a62
b1db1e9c72da770b17f2fd13fd35f12b4151989c 222df58b142b96d7a930eb1bb8b326d370454f6c a1d3782035ac0b7794c9da12959b9d79ad2522f7
fd2c5fc945ee2d2c1f6a2784cf00ea6e21b1de06 6b6de66b2f1c873fc3d546f15230249e1461a40c d25659389e2d44b85bfcbfd4ad17bf4450fa9cbd
8220843d0cea4316a5fc9da3fdfc10fb66102d39 9946a8262bff537a61fbd84cc8e5de74f4227078 774ea8e141485844eebf7283024934c6c4ed40fa
e95ea5e154f5a2146248cb76b0e58fcde04d13b8 dcc01c20ea7bf2d95f4ca87fc98ce13019d449c7 c74dd8522acac5b01e3b3c1073c40e6871dc3bb9
4bbaa2279fc5322428965221dbafb09a5a55ba56 3a25641ab3adcfcdb87c24410fc807e28a284480 6a83108af4b500f75cbe77d7896fe79c540fe5fa
15a73a2b330710ad1689424d6304dd7f274a6708 b2089892fd3ecf2d4d07f26560c30e3753abfc52 ec50096ef7491275a461ccaaf5dc49d59faaa6ec
04b859fca563da47ba471758dfd5d48f7460acf8 5b8829f22e305c71ba35d6d94a8a6cd5463795c5 982149f952c98c3de43e10ac4002a988767a6ff8
18d81807bdacb0a9efc78e12c1962e930f45185c 137be17ea952683c6f9aadfd575c4a7c3f1dfd60 285b6170e55badecb104d63fbc3410058e8f22d4
442ddf614fe793ea2c8050a13a6119d8b9f320cd 713c9bdee8ce232e305718a4259eec7cab77b820 abbdc5dc7fa0984149e8b9703edcb385121a60e7
9a93645262db34acc73aa080e8013dcee86ed700 24aa30280a17b1aacbbff050a69d9acb6315e9c5 1de8d06a0fb48023b4d7c0a3f6c50a3805aa0d4a
804f49739136c39e7bf94b3f2f3e7db03979f714 2ab268059496321edae340a6617a394166fc9236 a4bb8c852289aa974f226ecd9e3670290a109d29
af2d806687e2ece3b99c32e89e6894963b87888f 0b38281fbd0604270916d8016329619157076c9c 58056f332c7b59482c6299656e41347f0f27fcc4
0c8658cb5ddcc4af375b3ee3ebfe26d99b038e75 d71e42c9d8e39eef99674f97014040e483b366ab e57d4941b5b103cf4fdcbbbb12f8708b1f846a4b
0c7d9b61a34a470060c2fc49b45df30e9046acc1 47ef8ec03a128b668e768245a4ab59b9aa70503f 630d42a3634443daf4ac0d1aef5137cff9f94582
cb0ed3ea5a931193280ce4576bafc9103a7ded66 3700bdd9a34c1a61a17d1f91c89df7615baefb0f 4d573b733b06fdd4597074edbfaf85269097c229
8834575162822e3843af17220f59656d1a920d44 054fb815bbe7808dee0c7e0371e8b9664a03d2c9 4d573b733b06fdd4597074edbfaf85269097c229
927c4a0b3b9033a55d9ef53a2ffd8817c9d0f93d 1f32ca092e6ec7d05b591c1000f78d158fb9a2dc 04ab36bc9922995dfed25643199b1fcafe51ce91
9f8d3acdeff58a4c4400cf671dc058ee87a71cb1 546cfaabf79df391cf3d3154f3d0924b5faec459 b40cf439b0dbf9546c3bbd364180b218045cf290
55b92795795d671a4b44c928571ac7c1497719f6 1b7bd8f59e6a5da55854c5ebdc3b878bed022dc9 d0b550fc048a4aa2f6de1aff45b767a7b895bacf
a019e8a81217e55c970c1874f324fa4ac8a2c5d2 221e430932bcf535c14dff22c596225b3872eea1 29628bf225eb82165af91b9f26470228f0b12f2e
4b9aee6224883405f31fc229423b423dbe2a39dd d5346e30e67bb708442cb87cea8a596482911d78 afa08f54b656c1a89f0a2ed4baf74a170f1fd12c
0dbb5739935465b1fb4c3cf289dfa659a72d3bc0 40933af3bf80ba6b259d0001f0747a9e45f8ef20 94cb16f4de3a7db7373b61ac3e4e420ef4314572
6265e94769d6b432b72c88bd3f705e967f2e52e0 6d9e4455fd7d8fbaf4964343d2100249539682f0 081d46d2a59d7b185b61ea695fc166094dce542d
c49102075ce6c93c8fb03040085868a480c8539e 2d034d6e52b4fcd6b39e0585f23685878a86e34b d05144bd80221b219a2e862b72b9375e49c6320c
67c3f91a698d73f576bbc7d38835b96120a127e5 92eda4601995e20775ab7ad53990a33ab79d13e1 a5c9826fbda83dd63d758f27d1dcdaf2b7da301e
16356832ce96a555ce8d02b3dcd5ae936ee9d20b c94bf860d65dbaeee413dd1510c650abc1d787c5 ce44754ee97043a866fa5d39d8df364853430986
520437ed8d405531c8db92c8f0ae8e32e379b3cc f372657d35afb4032c784e7369e0aed8176deea7 2e6a187b0910d757188e1705ab3f04d1e1e00924
443fdbcec67f3ee71bf2d0fb177ac1a712fae7ef c523685a3faeb530b391b6e38ac2dbf040689f80 36357e313ba699f530253dc172e9626a179becc4
b49a5db77dc13e7962d0b353afdc57c338c0d704 5dc20f9a72850762438267005a5cc747aba57265 66e2f2d6aedf418ae8263cbad44e86d68e8b66a1
dbc3ff3a6fc9b693304fe79be83e5c9312c4f5f9 a55ca1d9da553ebec2ce7ee03f7d56fff984b43d 9f856cca81c7e9c3199d0d6a8015c6d68d379268
c1e5f9d252bfb8d2b3061bf06df9b386f1473cee f3f5ad57b1b49a12d0340220bba805c0d5d751a1 2a89547e0b322ee5bc2800f5190e3995b019087d
b86dd618a3560f1c4bdc788c4b0a73c5f7a0a39c 2839e9f24c430d8fa300f4a661af8307520367a2 2a89547e0b322ee5bc2800f5190e3995b019087d
ff4c450c61faf171ff66be73311b4c5f8d82c1ce 22002a13c21dc71c7cdb0373c7d278ab40bc8ab8 c1a55527714b266876709d76e6db90bc5d626b27
5d35b0fde9e2ad7277101a6f3155342a5bccf61b fd00d354c0c80b68ab583597a7d4b1e2d9e1fa06 c1a55527714b266876709d76e6db90bc5d626b27
0ec499617df9acffa5284bc1785f4eb9992d3be4 e2300539d414413fa95722a60f630990ab1e7c8f 0730d19b5abfeaf748fd86b25eb584e81d70fbae
a3205daa8d7cc0e9244ec88d2cbbf11e5ca1de18 108e5cdb8d0cec6a3e5d437c5cfbf7c1352f9a5d 10f3bdf0ded9d85189f42a4398387a2f6b6372d5
f74145a7196ad7d7e08260aa62bd0b8bd2e6022f 2165637a20afaeb8c97c64fe44c78326bb902694 10f3bdf0ded9d85189f42a4398387a2f6b6372d5
be5d91e3eef18dda3ae46d8a51ae58617a114612 b76bcd68b4c0c34fbb563ef32d3a80ca93d9a518 d0b1f03ec4d72c74fe838f679e6623f94cc7014c
181d7e335e8f1babd55acab8c18901881ad23ec7 0b127c90492c54b2d2d242a0e3d185c18f4bba44 30b6cb3065e491bfe8c606b00793c51af26eb826
430dc42b969a1cc9d81c84cc9ccad954e582bcf0 5b3c51847ecc9a9b00dfc011ff13d21bf96f3c74 b78cb53d8071b95cb9b1d34f3258f37c6dea7d1c
8186f1acfd20c8068e9ec864aa05e90d3c3270d6 f691d026651210a3ff358864a00e6900867a095e fddeb8fd7f779cc23eea5db2b073f2ab697d3899
de0a58235d6b7d2bf9219da560e8b3622ff57af8 5bd7ab9412cdad119b251a247adc54a8e8c68613 15be1550b6b9f66248e843875b97f1735c8fd9bc
7726c0a8ffc5b3c93c16f32bf3b31d834fae3699 e8c60f418fb1b50ca9e835c776cbeebbc514b52a 911027323f76f4d75f5f009aca66fb6f2874be44
e398ac2505d1c20e02de177cd7b5f3f525603085 6b34b08649b31c692cdf15c43a8fa6bb65dc4714 5fe39021f5e114583ba4e1d75523150e44e11a0f
66daeae28054c2f1aacca428cf88dc0dacc8c43d 5c861af661f98779b385d7e128f16d6dccd6280f 3d1ba972ee40e6d2b9a185985b873ba97aff0ca9
efdec9db5a0befb0ff8a59577f76af9074258f88 cc79aaf7d8dd4f6e71bc8d86e0966b534e7090f4 3d1ba972ee40e6d2b9a185985b873ba97aff0ca9
dd91e4b45ecc9c6ae96e2a109bcd127c2a434276 e49277d59282f21b57fa0ef24ff18dfbd3a0cd41 ddba3f012fd65b5e13d179937427bfefcfb57a03
08a58631e7baa7c0e3badbf311db57110672410e 6534958aeeaec04d6ba588f44ef0a8b66234d8ce a9c03ade0c64521603824780ff388399d5a2ab27
59fade6feaee7525ad280bfd8cd591cf13cb1cea ee7686c61d4f77c20723747e8be35aa624938199 9a461f46f499bf679400ca10c18148709ffbe275
6d4dc96aace395226771fe9ff5d2e3f188c764ab f3c74d0bc064726eea20f0a7d73c136221ffc0eb be71332d009edfbf9b69c4659b8d2b81cf01d380
cd98681bf36e71f8d63623dd71251b1d942480ac ae8d2c650ffa882c8973df1564ff9d5d0d8e581c a5490898ea8ea811404265e9073b821631cebbce
00d70bb02d9bd92fc3b5aa66605f8289c71410cc f8e36f689829c9d3b796addbe57e640c9624e5d7 b0c622694cda5301732767f94985a78009142f2b
8795d705064439c7d110df27d34528e381dc7825 7a0beb0a35758c94157ba46824c1f54be2255ccb a438b6da69f1eb60bce145fd3509aa421222e1ff
be3f5fa3fa1edd8a023cb980c3e7484147f25d08 23234fb600ec8c063c4cb574d2e5a24b02fa73da 12968836dc29fd5eb85269fd164477058674212c
74b575e1dd2101bcbb944c8d6564934ac106a613 26892f4c7e53f68ffc1010913b8f5c4eceb3f995 0d10b88654fe89f18957d9d731459223d405d389
4530d40f4adb64033d1d1700f24b0eef6f8fa498 29cbeffd3b2bc4aa105af22b1915ec0d70061605 b6c4bf336447346d61953f05b45f396c75acc566
3d7875c4b0c2913a8d260fba48726684d9656215 e6ee2b60ea8c12172dc0baeaf5bd8c36dacf6c6a f5956efc8f020b2190b2a4d22841d93dc35f9580
839e1fde20303212e4523d73bad31f11a70358ab a15a15a691f15767872aaa33b6fb28dab3ea9182 8c8e6b16141f7749ba7163349853dc1c3c993db3
2b6601f63de2180a60e92b339a1bb8b0a4fe7e76 c717f78328f1221b5ad800cbf11d8bbb9e848326 e4ff3571f84242defbb7917781ac5edb24469d30
dccb00fefce932c3fb31a2d8b4611e17027b2cb4 dce8c5c6d75fa86c5cd3a694788e7acfc0dd832e 4ad9168e07e1038dc1d84cffac38018140d185a1
3e01b4d313dc2f18b4dae2841977f70535960451 c491e213bd78454c9fee82e730a5a5894f7ce711 261b96895eba9869d5e2939134ab2e4b6b9b2a35
92f0ab39f68b1aa9c4ecad87563c0d5587da5fec ec8f091b1fd5b95d468c16f8cb7e327418e0bc2d eb8e5007985b17630f42fcfc3efe5a7806cb6fb4
502d1c5a636f7f86b01ec9ae7a7674bfbe215992 fc54d2cfc9412fd1ca620b0c793dc49d542a5b1a b997a50c1d5693afefb18404cc1dfcb38f052f9e
294900c5857f39447e5e91e316c11397e606ae13 21748b6d08ccf7c2227963247cdf3f9dff8a1793 51f97db7eca6301829067a4072602fd356273bec
0f5d8f353a22b4bbf8ccf1034115633a4b4cfdef ac776fe59e1738af396d970b7036a3d3e6bd7258 dba8646ecda45736466c6e542e599282f1c344b7
a4e1ced518293cd931b796432a01e29b95ac21cd a8a0c71cf4972628f0d769148f9b6661a36702b9 6e356d924f42581ff7bd9e5d6554b99b67098605
c90a5a3f4d8ad5b3e466387a444334a8a3922e31 47ed26aff1fdc6e20875672cfb98c22f01b469a3 5c68210cfe5d561fc951c88eb5c3706853fd1111
dd0be6eb4aa208cfb8297c978001b8a913562184 e511cd171194d06a8b2c929c6635f29cbaeda66a 9443af014bfaff00c31500fae9d83372cdcf0aa5
2b8eac13208df304c112203127b43578379d2f1a c53471f8252603c1ba00398f555a015bb898bc10 7d60052b6e2cf0af65d9b102a68d142c5f93475d
f8c976a0e474ab5eed09003f832cfde6bf5a6596 9119026fd7f7175f7688af98b218ea926c638ec5 63a40b52296a81d73c85573ff4478f5c1e071442
065b129d1ef7a0bdbf0c153b123a1c3993370d16 51a12746d26f484579d16b26abd477e79afc1ec1 4431d4e76dc71ee5149b4c2f7cedb2816b14c669
51cf8c3e8640b8303aa959683cbd65dbd5b0bf45 19796e59a46edb5903eea3d56c97896982eb743c a9be67fe482a25614f1c053b5a4c16a534a7516b
89527cd9fb54cfe62a6be215d6092349124fb3cf 561dd2c0a82a2788a165f2dfc97725bada372c49 8e19c4fd282635f16f258a43ea57f8310d42312a
8cefe0329a4393bdde059b46b33caf5466b46cc4 cf58b33de1a3c38a656f059b1f7c5b3daca35250 e835dccf7798f8c067fb1fefada8da92e392b959
7ababd11eb7fc0e42c6056448e4166b2133a31d3 e2c9943a848a8d7edac2ce2d3be2a14fadf40fb0 ff8802df644624688e2c573d99479ce44f7cd9cd
075ff334ad13ccaaaeb4c3715615f811aab3f1c9 d313f68756dfb40e0663151f1617ed8d8f02c809 68a5a49c6f42a91d79e7a5f4f621cf082a0efd21
4179ebccc678741df9d98a5c0147d07ec0ad2c7e 2c10152a41f443d1adfe631264f5fe03b45f7971 70f46e5e93c4b869a11a3b4e2d7bd267994ce1cf
a1d5cf2ae69a6bbe62251ff850d04d89ec420ee1 a4f252ce912b9326cb21e80bff1572d5ef2c73e6 c8471677b3862d6875f85b8f8bd04a75338e98fc
c13dc90825c4b5d92db9f38e37b8c971992ac3d3 7601e08102c35f4aa537fbd52729738cb778628c c4128179d5f62924463fdbe430d02149474590a0
6f26e9c3962c0b5aafd705704e5dd07e352099d5 448bef1a16bf3e785a657e899ef50faddeb05dc9 a071ac5ea645ac4a5b54253f61a452aacf3286bd
a50029e4b60b0b8d3a6be7a48c499d545c6fd369 f1f389e320752cefdbf96d124754d2ede9bb7e11 664d4be961d6377e181635547536ece18d68f301
8bd479877246c3cfccc6b276640754f667d2ea6c 23c8707ba950f8d9ec9364c6fac834be5890484d 85751d3ba7016c3f409abf809c4ad5f0f994414e
- 2906b2bc5a8473670df6497dc6e0436c961f09f2 5f2873c655a21f9560b0cc5c50f5dfae9dc240a7
c8dcb55893a4aedab965d3c024ba6996e5a5b69d 43ec848d6e77c8ae8cbcd896fd9a69274416a41b 0583694d9f97fa5a33ecd9d1e4db14f3f6fc80a0
fb3a2d8579e82ca7f7a564a01d30e2ca2bd861de 55c9bff96000d5cfa76ea63edf5aadb8dc0da841 be1735896db8d5e58f445cbc395eb819a11a48dd
- 66646068629e26b785ae5835ad364b58b8b5e893 983aa2a13a094634c7e60635e72320a162446b05
```
