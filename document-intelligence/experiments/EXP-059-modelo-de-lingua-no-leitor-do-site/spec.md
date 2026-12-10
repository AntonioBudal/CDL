# EXP-059 — Modelo de língua em domínio público sobre o leitor do site

* **Criado em:** 2026-12-10
* **Status:** `DONE` em 2026-12-10 ([relatório](./report.md)); aprovado pelo usuário em 2026-12-10, com o
  download de texto da §5 ("Aprovo, executar")
* **Origem:**
  * Fase 0 do plano revisto em 2026-12-10, a partir do
    [levantamento técnico](../../docs/replanejamento-0.13/11-estado-tecnico-2026-12-10.md);
  * o [EXP-057](../EXP-057-modelo-de-lingua-na-decodificacao/report.md) e o
    [EXP-058](../EXP-058-modelo-de-lingua-bilingue/report.md) mediram um ganho grande do modelo de língua
    (BRESSAY 23,2 % → 15,4 %), mas **sobre o R1**, que foi treinado com a BFL e não pode ir ao site.
  * O site lê com o PP-OCRv6 small sem treino (Apache-2.0) e decodifica só pelo guloso. É o único leitor que pode
    receber o ganho já, desde que o texto do modelo de língua também seja livre (domínio público) e o modelo caiba
    na memória do site.
* **Substitui:** o rascunho anterior do EXP-059 ("quanto texto e que ordem"), descartado antes de ser aprovado.
* **Depende de:**
  * o leitor do site, o mesmo ONNX conferido pelo SHA-256 do `config.json` do motor;
  * as medidas do EXP-031P (BRESSAY, GNHK) e o recorte A2 do autor (EXP-052);
  * o código do EXP-057/058 (`CharLM`, busca em feixe, escolha por linha);
  * o corpus L1 (Wikisource em português).
* **Decide:** se a decodificação com modelo de língua em domínio público vai ao site (por spec própria do
  Leitorum)

---

## 1. Pergunta

**O modelo de língua dá ao leitor do site um ganho parecido com o que deu ao R1, usando só texto em domínio
público e cabendo na memória e no tempo do site?**

## 2. Condições

Sem treino. As probabilidades do leitor do site são calculadas uma vez. Cada condição só muda a decodificação.

| Condição | Leitor | Decodificação | Texto do modelo de língua |
| :--- | :--- | :--- | :--- |
| **G0** | site | gulosa (a de hoje) | — |
| **D** | site | feixe 8 + escolha por linha (EXP-058) | **domínio público:** português (Wikisource, PD) e inglês (Wikisource EN, PD) |
| **Dp** | site | igual ao D, com os modelos **podados** | os mesmos do D |
| **W** | site | igual ao D | Wikipédia (L2 + EN, CC BY-SA); só descreve |

* **Domínio público de verdade.** O Wikisource também hospeda obras com licença livre que não são domínio
  público. Por isso só entram as páginas cuja página ou obra está numa categoria de domínio público (as
  categorias "PD-…", "Public domain…" ou "Domínio público…"). O L1 do EXP-057 passa pelo mesmo filtro; o
  relatório mostra quanto sobra de cada corpus.
* **Poda:** os n-gramas de ordem ≥ 2 com contagem menor que *k* saem, e os totais de Witten-Bell são recontados
  sobre o que fica, para as probabilidades continuarem somando 1. Testa *k* ∈ {1 (sem poda), 2, 3, 5}.
* **Leitor do site:** lido pelo ONNX, linha por linha, com o mesmo preparo do motor (altura 48 px, margem de
  640 px à direita), não pelo modelo em PyTorch.

## 3. Onde se mede

| Conjunto | Linhas | Uso |
| :--- | ---: | :--- |
| BRESSAY validação | 500 | o sorteio do EXP-057; **escolha** de α, β e *k* |
| GNHK validação (nova) | 500 | linhas do GNHK **treino** de fotos que não estão na lista G1, sorteio `exp-059`; **escolha** junto com o BRESSAY |
| BRESSAY teste | 2.000 | medida do EXP-031P |
| GNHK teste | 1.918 | medida do EXP-031P |
| autor | 62 | recorte A2 (EXP-052) |

* **Validação em inglês.** O leitor do site nunca viu o GNHK, então linhas do GNHK treino servem para validar.
  Elas saem de fotos fora da lista G1, para servirem depois também aos leitores da família R1. A lista de fotos
  fica gravada e passa a ser a **validação em inglês** do projeto (item 3 da Fase 0).
* **Escolha:** α ∈ {0,3; 0,5; 0,8} × β ∈ {1; 2; 3}, sem poda, pelo menor CER médio entre as duas validações.
  Depois, com esse α e esse β, fica o maior *k* que perde no máximo **0,3 ponto** de CER médio contra o sem
  poda. O W usa a própria escolha de α e β (mesma regra, sem poda).
* **Teste:** cada condição decodifica cada conjunto uma vez.
* **Medidas:**
  * CER, WER e acentos;
  * no autor, as medidas do EXP-052;
  * fração de linhas que a escolha manda para o inglês;
  * **custo:**
    * memória a mais para carregar os dois modelos, num processo novo;
    * tamanho em disco;
    * tempo de decodificação por linha;
    * tempo por página, estimado com 30 linhas por página (a média das 15 páginas do EXP-022).

## 4. Hipóteses

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o modelo de língua ajuda o leitor do site no português | CER no BRESSAY(Dp) ≤ CER no BRESSAY(G0) − 3,0 pontos |
| **H2** | não estraga o inglês | CER no GNHK(Dp) ≤ CER no GNHK(G0) |
| **H3** | cabe no site | memória a mais dos dois modelos ≤ 300 MB **e** decodificação ≤ 2 s por página |
| **H4** | ajuda a letra do autor | só descreve: CER no autor(Dp) contra G0 |

**Regra de decisão:**

* **H1, H2 e H3 confirmadas:** o Dp vai ao site, por uma spec própria do Leitorum (feature nova no motor, com
  os modelos de língua conferidos por SHA-256 como os ONNX). Este experimento não muda o motor.
* **H1 e H2 confirmadas, H3 refutada:** o ganho existe, mas não cabe como está. O próximo passo é um formato
  compacto (contagens em arquivo com `mmap`), medido antes de ir ao produto.
* **H1 refutada:** o modelo de língua só rende com um leitor treinado em português. Ir ao site fica esperando um
  leitor `APPROVED`.
* **Descreve:**
  * D contra Dp (o custo da poda);
  * W contra D (o custo de ficar só no domínio público);
  * o leitor do site com o modelo de língua contra o R1 sem ele (EXP-058: BRESSAY 23,2 %), ou seja, se a
    decodificação sozinha chega perto do leitor treinado.

**Conferência antes de tudo:** o guloso do ONNX tem de repetir o C0 das medidas anteriores (BRESSAY 29,9 %,
GNHK 15,1 %, autor A2 58,9 %) com folga de 0,5 ponto. Se não repetir, o relatório registra a diferença e
segue com os números do ONNX, que são os do site.

## 5. Download (precisa de autorização)

Só texto, por API pública, como no EXP-057 e no EXP-058:
* 20 páginas por requisição, uma requisição a cada 3 s;
* respeitando o `Retry-After`;
* `User-Agent` genérico, sem login.

| O quê | Origem | Licença | Tamanho |
| :--- | :--- | :--- | :--- |
| ENPD | `en.wikisource.org`, páginas aleatórias do espaço principal, texto e categorias | domínio público (filtro de categorias) | até 5 milhões de caracteres depois do filtro (~5 MB); para se a API recusar |
| categorias do L1 | `pt.wikisource.org`, as 614 páginas do L1 (por título, 50 por requisição) | — | ~13 requisições, só metadados |

* Gravado em `D:\Leitorum-DI\trabalho\exp-059\corpus\`, com título, revisão, categorias e SHA-256 de cada
  página.
* **Contaminação:** saem as páginas que contêm uma linha inteira de qualquer conjunto de medida ou de validação.
* **Por que não o Project Gutenberg:** ele pede que robôs não baixem do site principal. O Wikisource em inglês
  usa a mesma API e o mesmo método já usados aqui.

## 6. Regras

* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) e nenhuma leitura vai para o Git, para relatórios
  ou para o chat. Só números e ids.
* Probabilidades, corpus, modelos de língua e leituras ficam em `D:\Leitorum-DI\trabalho\exp-059\`, fora do Git.
* O motor do Leitorum (`caderno-leitura-0.1/motor/`) **não é alterado**. O ONNX é lido de onde está, só para
  leitura, conferido pelo SHA-256.
* **Memória:** a leitura espera ≥ 1,5 GB livres; cada modelo de língua, ao ser contado, não pode passar de 3 GB.
