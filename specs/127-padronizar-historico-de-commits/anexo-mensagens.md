# Anexo da spec 127: mensagens novas e grupos

Gerado do histórico em `2906b2b`. Os hashes são os da época, entre a spec 126 e esta; o hash atual de cada um está no
[mapa](../../docs/contexto/MAPA-DE-HASHES-2026-12-11.md).

## Grupos (o micro-commit entra no anterior)

| Principal | Micro-commit | Mensagem final |
| :--- | :--- | :--- |
| `1b6d275` | `bf127ef` F06(document-inteligence) aceite do EXP-002 e do ADR-002 — demais registros | EXP-002(document-inteligence) F06 aceite do EXP-002 e do ADR-002 |
| `c7d6c9e` | `884c181` F02(document-inteligence) EXP-003 ajuste de lint na análise | EXP-003(document-inteligence) F02 ordem com layout verdadeiro e script de análise |
| `7e38607` | `9ac1161` F02(document-inteligence) [EXP-010] ajuste de documentação do leitor | EXP-010(document-inteligence) F01 especificação e harness: outros reconhecedores e escala da linha (por delegação) |
| `a4be415` | `37192c0` F02(document-inteligence) [EXP-011] ajustes de documentação | EXP-011(document-inteligence) F01 especificação, léxico e corretor (por delegação) |
| `3e7bd70` | `0e04bb9` docs — atualiza status da feature F01 para concluida no roadmap 0.9 | feature — arquitetura de navegação global e shell responsivo |
| `34c047b` | `57d069e` docs — atualiza status da feature F02 para concluida no roadmap 0.9 | feature — ergonomia mobile e descongestionamento da pagina do livro |
| `6e2ab93` | `6df29a4` docs — atualiza status da feature F03 para concluida no roadmap 0.9 | feature — seguranca operacional e refinamento do leitor de estudos |
| `9cca4fd` | `df9398b` F02(document-inteligence) [EXP-017] correção do diretório de leituras na pontuação | EXP-017(document-inteligence) F01 exportação do leitor ajustado e harness (por delegação) |
| `b66eda0` | `3c3c68c` docs — atualiza status da feature F04 para concluida no roadmap 0.9 | feature — correcoes estruturais nas visualizacoes do acervo |
| `1b25b41` | `83c0224` F06(document-inteligence) [EXP-023] ajuste de largura na docstring do export de paridade | EXP-023(document-inteligence) F06 casos de paridade (144, fictícios) para a feature 089 do Leitorum |
| `3700bdd` | `054fb81` docs — seletor de idioma no 0.12 só com a fundação | docs — planejamento das F0.12.08 a F0.12.10 |
| `f3f5ad5` | `2839e9f` correção — lint do lançador do VLM | EXP-027(document-inteligence) lançador do baseline VLM e registro da cópia exata |
| `22002a1` | `fd00d35` correção — lint do parser da exportação | EXP-027(document-inteligence) modo só texto a partir da exportação Markdown |
| `108e5cd` | `2165637` experimento — EXP-027 manifesto do teste congelado | EXP-027(document-inteligence) conjunto de teste congelado (20 páginas) e manifesto |
| `5c861af` | `cc79aaf` docs — plano e roadmaps v2 aprovados pelo usuário | docs — plano e roadmaps v2 após a revisão crítica externa |

## Renomeados (só a primeira linha muda)

| Hash | Antes | Depois |
| :--- | :--- | :--- |
| `3c4b1e5` | fix — importa Any em persistence.py | correção — importa Any em persistence.py |
| `3a2cf72` | fix — persiste sessoes de autenticacao com commit | correção — persiste sessões de autenticação com commit |
| `c6fb645` | identidade — migração visual e metadados para Leitorum | feature — identidade visual e metadados do Leitorum |
| `f4394fc` | melhoria — barra de formatação no fichamento e temas canônicos no editor | feature — barra de formatação no fichamento e temas canônicos no editor |
| `2349e77` | doc-intelligence — estrutura inicial e fundação (EXP-000) | EXP-000(document-inteligence) estrutura inicial e fundação |
| `44a6da3` | F01(document-inteligence) licenças e ambientes isolados | EXP-001(document-inteligence) F01 licenças e ambientes isolados |
| `16db5d8` | F02(document-inteligence) harness e camada sintética | EXP-001(document-inteligence) F02 harness e camada sintética |
| `ab205ac` | F03(document-inteligence) candidatos reais — adaptadores | EXP-001(document-inteligence) F03 candidatos reais — adaptadores |
| `2533a30` | F03(document-inteligence) candidatos reais — espera por RAM livre | EXP-001(document-inteligence) F03 candidatos reais — espera por RAM livre |
| `8fc5843` | F03(document-inteligence) candidatos reais — resultados na camada sintética | EXP-001(document-inteligence) F03 candidatos reais — resultados na camada sintética |
| `e4a3acc` | F03(document-inteligence) candidatos reais — subconjunto BRESSAY e análise de erros | EXP-001(document-inteligence) F03 candidatos reais — subconjunto BRESSAY e análise de erros |
| `58ab31a` | F03(document-inteligence) candidatos reais — resultados no BRESSAY | EXP-001(document-inteligence) F03 candidatos reais — resultados no BRESSAY |
| `aa45b11` | F04(document-inteligence) análise de erros | EXP-001(document-inteligence) F04 análise de erros |
| `ea37c99` | F05(document-inteligence) relatório e decisão | EXP-001(document-inteligence) F05 relatório e decisão |
| `0b1da33` | F05(document-inteligence) aceite do EXP-001 e do ADR-001 | EXP-001(document-inteligence) F05 aceite do EXP-001 e do ADR-001 |
| `f8de163` | F01(document-inteligence) EXP-002 licenças e ambientes | EXP-002(document-inteligence) F01 licenças e ambientes |
| `4009564` | F02(document-inteligence) EXP-002 gerador de páginas e harness | EXP-002(document-inteligence) F02 gerador de páginas e harness |
| `4eb44f2` | F02(document-inteligence) EXP-002 conjuntos de páginas e validação do harness | EXP-002(document-inteligence) F02 conjuntos de páginas e validação do harness |
| `dee0691` | F03(document-inteligence) EXP-002 detectores, regras de blocos e calibração | EXP-002(document-inteligence) F03 detectores, regras de blocos e calibração |
| `c42fa66` | F03(document-inteligence) EXP-002 andamento da fase 3 | EXP-002(document-inteligence) F03 andamento da fase 3 |
| `6e0402b` | refactor — icones puros no cabecalho e supressao de touch to search | feature — ícones puros no cabeçalho e supressão do toque para buscar |
| `d613bf9` | refactor — reorganizacao da hierarquia do cabecalho e layout mobile | feature — reorganização da hierarquia do cabeçalho e do layout no celular |
| `71403ca` | F03(document-inteligence) EXP-002 resultados de linhas e blocos sem retificação | EXP-002(document-inteligence) F03 resultados de linhas e blocos sem retificação |
| `0b92bf9` | fix — toolbar horizontal do canvas apenas com icones | correção — barra horizontal do canvas só com ícones |
| `45c4ec0` | F04(document-inteligence) EXP-002 retificação de perspectiva — código | EXP-002(document-inteligence) F04 retificação de perspectiva — código |
| `0d12b9b` | F05(document-inteligence) EXP-002 análise de falhas — código | EXP-002(document-inteligence) F05 análise de falhas — código |
| `2712851` | F06(document-inteligence) EXP-002 retificação, análise de falhas, relatório e ADR-002 | EXP-002(document-inteligence) F06 retificação, análise de falhas, relatório e ADR-002 |
| `1b6d275` | F06(document-inteligence) aceite do EXP-002 e do ADR-002 | EXP-002(document-inteligence) F06 aceite do EXP-002 e do ADR-002 |
| `8d8c31d` | F01(document-inteligence) EXP-003 especificação, dados com ordem de leitura, métricas e ordenadores | EXP-003(document-inteligence) F01 especificação, dados com ordem de leitura, métricas e ordenadores |
| `c7d6c9e` | F02(document-inteligence) EXP-003 ordem com layout verdadeiro e script de análise | EXP-003(document-inteligence) F02 ordem com layout verdadeiro e script de análise |
| `8586c07` | F03(document-inteligence) EXP-003 ponto de operação dos blocos detectados | EXP-003(document-inteligence) F03 ponto de operação dos blocos detectados |
| `4f2975e` | F05(document-inteligence) EXP-003 layout detectado, análise, relatório e ADR-003 | EXP-003(document-inteligence) F05 layout detectado, análise, relatório e ADR-003 |
| `e872805` | doc-intelligence — prompt de handoff da tela placeholder para o Antigravity | docs(document-inteligence) prompt de handoff da tela placeholder para o Antigravity |
| `1d5bb4f` | doc-intelligence — briefing de planejamento da landing para o Antigravity | docs(document-inteligence) briefing de planejamento da landing para o Antigravity |
| `3203c53` | doc-intelligence — rascunho de especificação da 0.8.10 (correções visuais) para o Antigravity | docs(document-inteligence) rascunho de especificação da 0.8.10 (correções visuais) para o Antigravity |
| `9316ae8` | remover mapview, canvasview e treeview | feature — remove as visões de mapa, canvas e árvore |
| `47a6d85` | ajuste responsivo do cabecalho, compartilhamento e historico | correção — ajuste responsivo do cabeçalho, do compartilhamento e do histórico |
| `64b0c9b` | F04(document-inteligence) [EXP-003] aceite do experimento e do ADR-003 | EXP-003(document-inteligence) F04 aceite do experimento e do ADR-003 |
| `a6ab7d1` | ajuste dropdown de status, cabecalho da lista e espacamentos mobile | correção — menu de status, cabeçalho da lista e espaçamentos no celular |
| `45c440e` | F01(document-inteligence) [EXP-007] especificação revisada: validação em imagens reais com GNHK e BRESSAY | EXP-007(document-inteligence) F01 especificação revisada: validação em imagens reais com GNHK e BRESSAY |
| `b744f04` | F02(document-inteligence) [EXP-007] aprovação da especificação, auditoria dos dados e plano | EXP-007(document-inteligence) F02 aprovação da especificação, auditoria dos dados e plano |
| `9afeabc` | F03(document-inteligence) [EXP-007] aprovação do plano e lista de tarefas | EXP-007(document-inteligence) F03 aprovação do plano e lista de tarefas |
| `ff1fcb0` | F04(document-inteligence) [EXP-007] preparação, verdade de chão do GNHK e do BRESSAY e ensaio da detecção | EXP-007(document-inteligence) F04 preparação, verdade de chão do GNHK e do BRESSAY e ensaio da detecção |
| `5e2ca40` | F05(document-inteligence) [EXP-007] avaliação em imagens reais e saída em LDF 2.0 | EXP-007(document-inteligence) F05 avaliação em imagens reais e saída em LDF 2.0 |
| `5a207a4` | F06(document-inteligence) [EXP-007] registro de andamento: fase 3 aguardando memória | EXP-007(document-inteligence) F06 registro de andamento: fase 3 aguardando memória |
| `969fd43` | F07(document-inteligence) [EXP-007] análise: comparação sintético × real e classificação dos erros de linha | EXP-007(document-inteligence) F07 análise: comparação sintético × real e classificação dos erros de linha |
| `5e16794` | F08(document-inteligence) [EXP-007] atalho equivalente no IoU por polígono | EXP-007(document-inteligence) F08 atalho equivalente no IoU por polígono |
| `d4aaa35` | F09(document-inteligence) [EXP-007] análise: teto de fusão de fragmentos, efeito da retificação e absorção de blocos | EXP-007(document-inteligence) F09 análise: teto de fusão de fragmentos, efeito da retificação e absorção de blocos |
| `9aa8b24` | F10(document-inteligence) [EXP-007] resultados em imagens reais, análise de falhas e ADR-005 proposto | EXP-007(document-inteligence) F10 resultados em imagens reais, análise de falhas e ADR-005 proposto |
| `3b2bc91` | F01(document-inteligence) [EXP-008] rascunho de especificação: detecção de linhas em manuscrito real | EXP-008(document-inteligence) F01 rascunho de especificação: detecção de linhas em manuscrito real |
| `c6c5b06` | F11(document-inteligence) [EXP-007] aceite do experimento e do ADR-005; ADR-002 substituído em parte | EXP-007(document-inteligence) F11 aceite do experimento e do ADR-005; ADR-002 substituído em parte |
| `9c99a5e` | F02(document-inteligence) [EXP-008] aprovação da especificação e plano | EXP-008(document-inteligence) F02 aprovação da especificação e plano |
| `eeb37d1` | F03(document-inteligence) [EXP-008] tarefas, harness, fusão de fragmentos, cobertura, candidato PP-OCR e conjuntos de calibração | EXP-008(document-inteligence) F03 tarefas, harness, fusão de fragmentos, cobertura, candidato PP-OCR e conjuntos de calibração |
| `8873000` | F04(document-inteligence) [EXP-008] calibração, avaliação e correções do adaptador PP-OCR | EXP-008(document-inteligence) F04 calibração, avaliação e correções do adaptador PP-OCR |
| `f53d877` | F05(document-inteligence) [EXP-008] calibração da fusão de fragmentos (grade ampliada, só calibração) | EXP-008(document-inteligence) F05 calibração da fusão de fragmentos (grade ampliada, só calibração) |
| `677bede` | F06(document-inteligence) [EXP-008] resultados, ADR-006 proposto e atualização de registros | EXP-008(document-inteligence) F06 resultados, ADR-006 proposto e atualização de registros |
| `6d5c191` | F01(document-inteligence) [EXP-009] especificação, plano e harness de leitura com o PP-OCR (por delegação) | EXP-009(document-inteligence) F01 especificação, plano e harness de leitura com o PP-OCR (por delegação) |
| `5613646` | F02(document-inteligence) [EXP-009] avaliação de leitura por linha e por página | EXP-009(document-inteligence) F02 avaliação de leitura por linha e por página |
| `cc3b09d` | F03(document-inteligence) [EXP-009] resultados de leitura, ADR-007 proposto e registros | EXP-009(document-inteligence) F03 resultados de leitura, ADR-007 proposto e registros |
| `7e38607` | F01(document-inteligence) [EXP-010] especificação e harness: outros reconhecedores e escala da linha (por delegação) | EXP-010(document-inteligence) F01 especificação e harness: outros reconhecedores e escala da linha (por delegação) |
| `f9f5797` | F03(document-inteligence) [EXP-010] avaliação dos reconhecedores e escalas | EXP-010(document-inteligence) F03 avaliação dos reconhecedores e escalas |
| `46fcbf3` | F04(document-inteligence) [EXP-010] correção do veredito de custo | EXP-010(document-inteligence) F04 correção do veredito de custo |
| `cec9f1c` | F05(document-inteligence) [EXP-010] resultados, evidência no ADR-007 e registros | EXP-010(document-inteligence) F05 resultados, evidência no ADR-007 e registros |
| `a4be415` | F01(document-inteligence) [EXP-011] especificação, léxico e corretor (por delegação) | EXP-011(document-inteligence) F01 especificação, léxico e corretor (por delegação) |
| `83e0e31` | F03(document-inteligence) [EXP-011] calibração e avaliação da correção lexical | EXP-011(document-inteligence) F03 calibração e avaliação da correção lexical |
| `443ffdd` | F04(document-inteligence) [EXP-011] calibração na validação | EXP-011(document-inteligence) F04 calibração na validação |
| `7aee6d0` | F05(document-inteligence) [EXP-011] resultados da correção lexical e registros | EXP-011(document-inteligence) F05 resultados da correção lexical e registros |
| `0dde715` | F01(document-inteligence) [EXP-012] especificação e pipeline integrado foto → texto (por delegação) | EXP-012(document-inteligence) F01 especificação e pipeline integrado foto → texto (por delegação) |
| `22734e1` | F02(document-inteligence) [EXP-012] avaliação de ponta a ponta | EXP-012(document-inteligence) F02 avaliação de ponta a ponta |
| `d817bea` | F03(document-inteligence) [EXP-012] resultados do pipeline integrado e ADR-008 | EXP-012(document-inteligence) F03 resultados do pipeline integrado e ADR-008 |
| `3903916` | F01(document-inteligence) [EXP-013] especificação e escala automática da página (por delegação) | EXP-013(document-inteligence) F01 especificação e escala automática da página (por delegação) |
| `40a1b88` | F02(document-inteligence) [EXP-013] calibração e teste do alvo de escala | EXP-013(document-inteligence) F02 calibração e teste do alvo de escala |
| `546cb7e` | F03(document-inteligence) [EXP-013] calibração do alvo de escala (80 px) | EXP-013(document-inteligence) F03 calibração do alvo de escala (80 px) |
| `b3a81c2` | F04(document-inteligence) [EXP-013] resultados da escala automática e atualização do ADR-008 | EXP-013(document-inteligence) F04 resultados da escala automática e atualização do ADR-008 |
| `e05b45c` | F01(document-inteligence) [EXP-014] proposta de adaptação do reconhecedor; tabela do ADR-008 atualizada | EXP-014(document-inteligence) F01 proposta de adaptação do reconhecedor; tabela do ADR-008 atualizada |
| `8b3daa2` | F02(document-inteligence) [EXP-014] viabilidade, conversão ONNX→PyTorch, achado da margem à direita e script de treino | EXP-014(document-inteligence) F02 viabilidade, conversão ONNX→PyTorch, achado da margem à direita e script de treino |
| `916ad67` | F03(document-inteligence) [EXP-014] registro do treino (150 min) | EXP-014(document-inteligence) F03 registro do treino (150 min) |
| `ef8366d` | F04(document-inteligence) [EXP-014] relatório consolidado de leitura | EXP-014(document-inteligence) F04 relatório consolidado de leitura |
| `fdff40c` | F05(document-inteligence) [EXP-014] resultados do ajuste fino e da margem de leitura; ADR-009 | EXP-014(document-inteligence) F05 resultados do ajuste fino e da margem de leitura; ADR-009 |
| `dcd2fba` | F01(document-inteligence) [EXP-015] pipeline com leitura direta e margem (por delegação) | EXP-015(document-inteligence) F01 pipeline com leitura direta e margem (por delegação) |
| `5e8057f` | F02(document-inteligence) [EXP-015] resultados da leitura direta no pipeline; ADR-008 atualizado | EXP-015(document-inteligence) F02 resultados da leitura direta no pipeline; ADR-008 atualizado |
| `7fd49ae` | F01(document-inteligence) [EXP-016] leitura em lote: sondas e resultado; ADR-008 atualizado (por delegação) | EXP-016(document-inteligence) F01 leitura em lote: sondas e resultado; ADR-008 atualizado (por delegação) |
| `9cca4fd` | F01(document-inteligence) [EXP-017] exportação do leitor ajustado e harness (por delegação) | EXP-017(document-inteligence) F01 exportação do leitor ajustado e harness (por delegação) |
| `a77335e` | F03(document-inteligence) [EXP-017] resultados do leitor ajustado de ponta a ponta; ADR-009 atualizado | EXP-017(document-inteligence) F03 resultados do leitor ajustado de ponta a ponta; ADR-009 atualizado |
| `f20f591` | F01(document-inteligence) [EXP-018] curva de aprendizado: especificação e treino por páginas (por delegação) | EXP-018(document-inteligence) F01 curva de aprendizado: especificação e treino por páginas (por delegação) |
| `75e7565` | F01(document-inteligence) [EXP-019] leitura em condições de foto: especificação, páginas degradadas e harness (por delegação) | EXP-019(document-inteligence) F01 leitura em condições de foto: especificação, páginas degradadas e harness (por delegação) |
| `f2fc14d` | F02(document-inteligence) [EXP-018] treino retomável após queda do processo | EXP-018(document-inteligence) F02 treino retomável após queda do processo |
| `323c5e5` | F01(document-inteligence) [EXP-020] escala medida no quadrilátero: especificação e harness (por delegação) | EXP-020(document-inteligence) F01 escala medida no quadrilátero: especificação e harness (por delegação) |
| `210d72d` | F03(document-inteligence) [EXP-018] registros dos treinos de 16 e 50 páginas | EXP-018(document-inteligence) F03 registros dos treinos de 16 e 50 páginas |
| `310f1f7` | F02(document-inteligence) [EXP-019] resultados em condições de foto; ADR-009 atualizado | EXP-019(document-inteligence) F02 resultados em condições de foto; ADR-009 atualizado |
| `0075ea2` | F04(document-inteligence) [EXP-018] curva de aprendizado e recomendação de dados; ADR-009 atualizado | EXP-018(document-inteligence) F04 curva de aprendizado e recomendação de dados; ADR-009 atualizado |
| `f3cfc38` | F02(document-inteligence) [EXP-020] escala no quadrilátero não ajuda; diagnóstico do EXP-019 corrigido | EXP-020(document-inteligence) F02 escala no quadrilátero não ajuda; diagnóstico do EXP-019 corrigido |
| `efe8bdc` | F01(document-inteligence) [EXP-021] ajuste fino com degradações de foto: especificação e harness (por delegação) | EXP-021(document-inteligence) F01 ajuste fino com degradações de foto: especificação e harness (por delegação) |
| `e70f301` | F02(document-inteligence) [EXP-021] treino e exportação do leitor com degradações (por delegação) | EXP-021(document-inteligence) F02 treino e exportação do leitor com degradações (por delegação) |
| `e097d20` | F04(document-inteligence) [EXP-021] resultados: degradações no treino não fecham a perda em foto; ADR-009 atualizado (por delegação) | EXP-021(document-inteligence) F04 resultados: degradações no treino não fecham a perda em foto; ADR-009 atualizado (por delegação) |
| `a061f0b` | F01(document-inteligence) [EXP-022] fotos reais de páginas impressas: especificação e PDF para imprimir (por delegação) | EXP-022(document-inteligence) F01 fotos reais de páginas impressas: especificação e PDF para imprimir (por delegação) |
| `4e865ec` | F02(document-inteligence) [EXP-022] harness de leitura e pontuação das fotos (por delegação) | EXP-022(document-inteligence) F02 harness de leitura e pontuação das fotos (por delegação) |
| `04b04ed` | F04(document-inteligence) [EXP-022] resultados: imagens limpas leem como digitalização; câmera crua sem medida (por delegação) | EXP-022(document-inteligence) F04 resultados: imagens limpas leem como digitalização; câmera crua sem medida (por delegação) |
| `2196c76` | F01(document-inteligence) [EXP-023] organização nas 4 seções do estudo: especificação aprovada | EXP-023(document-inteligence) F01 organização nas 4 seções do estudo: especificação aprovada |
| `4fd90a2` | F02(document-inteligence) [EXP-023] dados fictícios congelados antes das regras (20 temas, 384 trechos; protótipos-semente) | EXP-023(document-inteligence) F02 dados fictícios congelados antes das regras (20 temas, 384 trechos; protótipos-semente) |
| `f369415` | F03(document-inteligence) [EXP-023] pipeline de referência em Python puro, ruído, páginas, métricas e testes de invariantes | EXP-023(document-inteligence) F03 pipeline de referência em Python puro, ruído, páginas, métricas e testes de invariantes |
| `891b0a9` | F04(document-inteligence) [EXP-023] treino e ajuste só em treino/validação; organizer-v1.json e limiares registrados antes do teste | EXP-023(document-inteligence) F04 treino e ajuste só em treino/validação; organizer-v1.json e limiares registrados antes do teste |
| `046bf94` | F05(document-inteligence) [EXP-023] resultados: 0,93/0,82 nas páginas fictícias, 0,50 nos estudos reais (N=3); ADR-010 proposto | EXP-023(document-inteligence) F05 resultados: 0,93/0,82 nas páginas fictícias, 0,50 nos estudos reais (N=3); ADR-010 proposto |
| `8a59a67` | F05(document-inteligence) [EXP-023] ADR-010 aceito pelo usuário | EXP-023(document-inteligence) F05 ADR-010 aceito pelo usuário |
| `1b25b41` | F06(document-inteligence) [EXP-023] casos de paridade (144, fictícios) para a feature 089 do Leitorum | EXP-023(document-inteligence) F06 casos de paridade (144, fictícios) para a feature 089 do Leitorum |
| `cb1c945` | F00(document-inteligence) [EXP-024] diagnostico e linha de base | EXP-024(document-inteligence) F00 diagnostico e linha de base |
| `e1c8024` | F01(document-inteligence) [EXP-024] especificacao, plano e tarefas da melhoria continua autonoma | EXP-024(document-inteligence) F01 especificacao, plano e tarefas da melhoria continua autonoma |
| `6802331` | F02(document-inteligence) [EXP-024] fluxos longitudinais sinteticos e simulador de feedback | EXP-024(document-inteligence) F02 fluxos longitudinais sinteticos e simulador de feedback |
| `6a543a5` | F03(document-inteligence) [EXP-024] motor autonomo de melhoria continua e travas anti-regressao | EXP-024(document-inteligence) F03 motor autonomo de melhoria continua e travas anti-regressao |
| `7817906` | F04(document-inteligence) [EXP-024] limiares congelados na validacao antes do teste | EXP-024(document-inteligence) F04 limiares congelados na validacao antes do teste |
| `d174f69` | F04(document-inteligence) [EXP-024] calibracao, curvas de aprendizado, ablacoes e benchmarks | EXP-024(document-inteligence) F04 calibracao, curvas de aprendizado, ablacoes e benchmarks |
| `88f86c3` | F05(document-inteligence) [EXP-024] resultados, ADR-011 e fechamento do experimento | EXP-024(document-inteligence) F05 resultados, ADR-011 e fechamento do experimento |
| `68698b6` | F01(document-inteligence) [EXP-025] organizer-v2 estatico: especificacao (por delegacao) | EXP-025(document-inteligence) F01 organizer-v2 estatico: especificacao (por delegacao) |
| `7939ad5` | F02(document-inteligence) [EXP-025] organizer-v2 (v1 congelado + pistas de referencia), escolhido na validacao | EXP-025(document-inteligence) F02 organizer-v2 (v1 congelado + pistas de referencia), escolhido na validacao |
| `cd22f1f` | F03(document-inteligence) [EXP-025] teste, paridade, resultados e ADR-011 proposto | EXP-025(document-inteligence) F03 teste, paridade, resultados e ADR-011 proposto |
| `a58ca11` | F04(document-inteligence) [EXP-025] ADR-011 aceito pelo usuario, com a ressalva da H4 | EXP-025(document-inteligence) F04 ADR-011 aceito pelo usuario, com a ressalva da H4 |
| `58f83a4` | F05(document-inteligence) [EXP-025] adaptador de referencia (E1+E2+gating sobre o v2) | EXP-025(document-inteligence) F05 adaptador de referencia (E1+E2+gating sobre o v2) |
| `638f3c8` | F06(document-inteligence) [EXP-024] revisao do usuario registrada e contagem dos registros reais | EXP-024(document-inteligence) F06 revisao do usuario registrada e contagem dos registros reais |
| `bba4880` | revisão — página inicial objetiva, sem duplicações e com SEO corrigido | feature — página inicial objetiva, sem duplicações e com SEO corrigido |
| `52871cc` | revisão — página inicial com carrossel, bento grid, vitrine de temas e animações | feature — página inicial com carrossel, bento grid, vitrine de temas e animações |
| `5dc20f9` | experimento — EXP-027 spec e harness da análise das 50 páginas | EXP-027(document-inteligence) spec e harness da análise das 50 páginas |
| `f3f5ad5` | experimento — EXP-027 lançador do baseline VLM e registro da cópia exata | EXP-027(document-inteligence) lançador do baseline VLM e registro da cópia exata |
| `22002a1` | experimento — EXP-027 modo só texto a partir da exportação Markdown | EXP-027(document-inteligence) modo só texto a partir da exportação Markdown |
| `e230053` | experimento — EXP-027 referência da exportação opcional e estratos configuráveis | EXP-027(document-inteligence) referência da exportação opcional e estratos configuráveis |
| `108e5cd` | experimento — EXP-027 conjunto de teste congelado (20 páginas) | EXP-027(document-inteligence) conjunto de teste congelado (20 páginas) e manifesto |
| `b76bcd6` | experimento — EXP-027 importador de professor externo | EXP-027(document-inteligence) importador de professor externo |
| `0b127c9` | experimento — EXP-027 prompt do professor externo e professor nas páginas de teste | EXP-027(document-inteligence) prompt do professor externo e professor nas páginas de teste |
| `5b3c518` | experimento — EXP-027 relatório da Etapa 1 (modo só texto) e pontuação em nível de página | EXP-027(document-inteligence) relatório da Etapa 1 (modo só texto) e pontuação em nível de página |
