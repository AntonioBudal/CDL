# EXP-059 — Relatório: modelo de língua em domínio público sobre o leitor do site

* **Data:** 2026-12-10
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Sim. A decodificação com modelo de língua em domínio público dá ao leitor do site um ganho grande, cabe no
limite de memória e no de tempo, e não estraga o inglês.** As três hipóteses que decidem passaram; pela regra
da spec, o Dp vai ao site por uma spec própria do Leitorum. Este experimento não mudou o motor.

| Conjunto | G0 (site hoje, guloso) | **Dp (domínio público)** | W (Wikipédia, só descreve) | R1 guloso (EXP-058) |
| :--- | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 29,3 % | **21,1 %** | 19,9 % | 23,2 % |
| GNHK (1.918) | 15,1 % | **12,5 %** | 12,6 % | 14,6 % |
| autor (62) | 57,3 % | **53,4 %** | 50,8 % | 51,3 % |

* **H1 confirmada:** no BRESSAY, −8,2 pontos (limite −3,0).
* **H2 confirmada:** no GNHK, −2,6 pontos (limite: não piorar).
* **H3 confirmada, com margem curta:**
  * memória a mais dos dois modelos: 289 MB, contra o limite de 300 MB;
  * tempo por página: 1,64 s, contra o limite de 2 s.
* **H4 (só descreve):** o autor vai de 57,3 % para 53,4 % (−3,9 pontos).
* **Decisão: `ao_site`.** O que vai é **o leitor do site + feixe 8 + escolha por linha entre PTPD e ENPD, α 0,5,
  β 3, sem poda**. A ida ao produto pede uma spec do Leitorum, com os modelos de língua conferidos por SHA-256
  como os ONNX.
* **Descrição que surpreende:** no BRESSAY e no GNHK, o leitor do site sem treino com o modelo de língua
  (21,1 % / 12,5 %) já lê melhor que o R1 treinado lido pelo guloso (23,2 % / 14,6 %). No autor não (53,4 %
  contra 51,3 %).

## 2. Conferência do leitor (guloso do ONNX contra o C0 anterior)

| Conjunto | G0 (ONNX, este experimento) | C0 anterior (PyTorch) | Diferença | Folga de 0,5 |
| :--- | ---: | ---: | ---: | :--- |
| BRESSAY | 29,29 % | 29,9 % | −0,61 | fora |
| GNHK | 15,11 % | 15,1 % | +0,01 | dentro |
| autor | 57,29 % | 58,9 % | −1,61 | fora |

* O guloso sobre as colunas podadas foi igual ao guloso do motor sobre a saída inteira em todas as linhas dos
  cinco conjuntos (0 diferenças).
* O ONNX do site lê um pouco melhor que a reprodução em PyTorch usada desde o EXP-031P, que tem preparo próprio
  e lê em lote. Como manda a spec, a diferença fica registrada e os números deste relatório são os do ONNX, que
  são os do site.
* O preparo da linha (`rec_input`, `prepare_line`) e o guloso são cópias do motor. O teste confere, pela árvore
  sintática, que são iguais às originais.

## 3. Os textos em domínio público

| Modelo | Origem | Páginas | Fora do domínio público | Contaminadas | Usadas | Caracteres | n-gramas |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| PTPD | L1 do EXP-057 (Wikisource PT) | 614 | 323 | 0 | 291 | 2,20 M | 640 mil |
| ENPD | Wikisource EN, páginas aleatórias | 517 | 0 (filtradas no download) | 22 | 495 | 3,76 M | 1,06 M |

* **No Wikisource, a licença está nas predefinições, não nas categorias.** A primeira versão do filtro olhava só
  as categorias, como dizia a spec, e achou só 29 das 614 páginas do L1. Olhando também as predefinições (no
  português "DP-1", "DP-2", "DP-3"; no inglês "PD-old", "PD-US"…), achou 291. Os nomes que começam com "Not-PD"
  não passam. Ver o desvio 1.
* **Download do ENPD:** 4.160 páginas sorteadas, das quais:
  * 3.353 sem texto (índices, páginas de autor, desambiguações);
  * 290 sem marca de domínio público;
  * 517 guardadas, 180 com a marca na própria página e 337 na obra-mãe.

  Foram 5,05 milhões de caracteres, com 40 respostas HTTP 429, todas respeitadas pelo `Retry-After`.
* **Contaminação:** 22 páginas do ENPD tinham uma linha inteira de algum conjunto de medida ou de validação e
  saíram (1,3 milhão de caracteres). No PTPD, nenhuma.
* O PTPD tem menos da metade do texto do L2 do EXP-057 (2,2 M contra 5,0 M), e mesmo assim chega perto dele.

## 4. Validação (BRESSAY validação 500 + GNHK validação 500)

| Condição | Melhor α | Melhor β | BRESSAY val | GNHK val | Média |
| :--- | ---: | ---: | ---: | ---: | ---: |
| G0 | — | — | 31,8 % | 13,3 % | 22,5 % |
| **D** (PTPD + ENPD) | 0,5 | 3 | 23,5 % | 10,3 % | **16,9 %** |
| W (L2 + EN) | 0,5 | 3 | 22,3 % | 10,6 % | 16,5 % |

* **O melhor β ficou na borda da grade** (β 3), nos dois casos. A grade é a da spec e não foi estendida. Com o
  R1, o melhor era β 2. O leitor do site omite mais (30 % do erro do BRESSAY no G0, contra 24 % no R1), e um
  bônus maior por letra compensa isso. Um β maior pode render um pouco mais, e só deve ser testado numa
  validação nova.
* **Poda:** com α 0,5 e β 3, cada nível de poda sobe o erro médio da validação.

  | *k* | CER médio | Perda | n-gramas (PT + EN) | Memória a mais | Disco |
  | ---: | ---: | ---: | ---: | ---: | ---: |
  | 1 (sem poda) | 16,87 % | — | 1,70 M | 289 MB | 29,8 MB |
  | 2 | 17,24 % | +0,37 | 0,87 M | 147 MB | 15,1 MB |
  | 3 | 17,40 % | +0,53 | 0,63 M | 113 MB | 11,0 MB |
  | 5 | 17,80 % | +0,93 | 0,43 M | 75 MB | 7,6 MB |

  Nenhuma poda fica dentro da tolerância de 0,3 ponto, então **o Dp é o D sem poda** (*k* = 1), e no teste os
  dois são iguais. A memória foi medida num processo novo: o *working set* antes e depois de carregar os dois
  modelos.
* **A validação em inglês é nova** (`D:\Leitorum-DI\trabalho\exp-059\validacao-gnhk.json`): 500 linhas do GNHK
  treino fora da lista G1, sorteio `exp-059`. Ver o desvio 2.

## 5. Teste

| Conjunto | Medida | G0 | **Dp** | W |
| :--- | :--- | ---: | ---: | ---: |
| BRESSAY | CER | 29,3 % | **21,1 %** | 19,9 % |
| | WER | 72,3 % | **50,3 %** | 46,7 % |
| | acentos | 75,0 % | **62,5 %** | 59,7 % |
| | omissões (fração do erro) | 30 % | 22 % | 23 % |
| GNHK | CER | 15,1 % | **12,5 %** | 12,6 % |
| | WER | 52,6 % | **37,4 %** | 38,3 % |
| autor | CER | 57,3 % | **53,4 %** | 50,8 % |
| | WER | 94,3 % | **88,3 %** | 83,7 % |
| | acentos | 98,8 % | **97,5 %** | 96,3 % |
| | 20 densas | 66,9 % | **61,8 %** | 60,0 % |
| | 42 outras | 48,6 % | **45,9 %** | 42,5 % |

* **Por linha, contra o G0:**

  | Conjunto | Melhoram com Dp | Pioram com Dp | Melhoram com W | Pioram com W |
  | :--- | ---: | ---: | ---: | ---: |
  | BRESSAY | 1.825 | 101 | 1.881 | 71 |
  | GNHK | 898 | 312 | 900 | 301 |
  | autor | 40 | 17 | 44 | 11 |

* **A escolha de língua:**

  | Conjunto | Linhas com o inglês (Dp) | Linhas com o inglês (W) |
  | :--- | ---: | ---: |
  | BRESSAY | 3,3 % | 1,35 % |
  | GNHK | 94,9 % | 85,5 % |
  | autor | 32,3 % | 24,2 % |

  O PTPD é menor que o ENPD, e a escolha manda mais linhas portuguesas para o inglês do que com a Wikipédia.
  No autor, isso pesa: um terço das linhas é lido com o modelo inglês.
* **O custo de ficar só no domínio público** (W contra Dp): 1,2 ponto no BRESSAY, 2,6 no autor, nenhum no GNHK
  (o ENPD é até 0,15 ponto melhor que o EN da Wikipédia).
* **Os acentos melhoram pouco:** no BRESSAY, 75 % → 62,5 %, longe dos 23 % do R1 com o modelo de língua. O
  modelo de língua só escolhe entre as letras que o leitor propõe; se o leitor do site propõe poucas letras
  acentuadas, isso explicaria a diferença, mas não foi medido aqui.

## 6. Custo

| | Dp |
| :--- | ---: |
| Memória a mais (os dois modelos, processo novo) | 289 MB |
| Tamanho em disco (pickle) | 29,8 MB |
| Tempo por linha, mediana (BRESSAY / GNHK / autor) | 0,051 / 0,0065 / 0,040 s |
| Tempo por linha, média (BRESSAY / GNHK / autor) | 0,055 / 0,010 / 0,038 s |
| **Tempo por página** (30 linhas × a maior média) | **1,64 s** |

* O tempo é só da decodificação, em Python puro, num i5-8265U, com os dois modelos já carregados. No site, a
  leitura da página hoje leva ~7 s. A decodificação somaria ~1,6 s a isso, e carregar os modelos custa uma vez
  por processo.
* **A margem de H3 é curta nos dois limites** (11 MB e 0,36 s). Uma mudança pequena de texto ou de máquina pode
  cruzá-los. O formato compacto (contagens em arquivo com `mmap`) previsto para o caso "H3 refutada" segue como
  melhoria natural da spec do produto, mas não é condição para ela.

## 7. Hipóteses e decisão

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| H1 | ajuda o português | BRESSAY(Dp) ≤ G0 − 3,0 | **confirmada** (−8,18) |
| H2 | não estraga o inglês | GNHK(Dp) ≤ G0 | **confirmada** (−2,64) |
| H3 | cabe no site | ≤ 300 MB e ≤ 2 s por página | **confirmada** (289 MB, 1,64 s) |
| H4 | autor (descreve) | — | −3,85 pontos |

**Decisão (regra da spec, escrita antes): o Dp vai ao site, por uma spec própria do Leitorum.** O pedido para
essa spec:
* PTPD e ENPD como arquivos conferidos por SHA-256, com a lista de páginas e revisões (`corpus\*.jsonl`)
  guardada como procedência;
* o feixe 8 e a escolha por linha do EXP-058, com α 0,5 e β 3;
* **paridade com este experimento** nas 2.000 linhas do BRESSAY teste.

**Próximos passos possíveis:**
* a spec do Leitorum para o Dp (fora do subprojeto, com aprovação do usuário);
* mais texto português em domínio público: o PTPD tem 2,2 M de caracteres, e o W (com o L2 de 5 M) fica
  1,2 ponto à frente no BRESSAY;
* β acima de 3 numa validação própria;
* o formato compacto, se a memória do site apertar.

## 8. Desvios do plano

1. **Filtro de domínio público pelas predefinições.** A spec falava em categorias ("PD-…", "Public domain…",
   "Domínio público…"). No Wikisource, a licença vem em predefinições; com só as categorias, sobravam 29 de 614
   páginas do L1. O filtro passou a olhar categorias e predefinições, com a mesma regra de nome (começa com
   PD ou DP, ou contém "public domain"/"domínio público"); os testes conferem que "Not-PD-…", "PDF" e CC BY-SA
   não passam.
2. **Validação em inglês por linhas, não por fotos.** As 2.000 linhas do GNHK da lista G1 tocam todas as 515
   fotos do GNHK treino; não há foto fora da G1. A validação usa 500 das 3.917 linhas fora da G1 (de 437
   fotos). Para o leitor do site, que nunca viu o GNHK, elas são limpas; para os leitores da família R1, elas
   dividem fotos (mesma pessoa, mesma página) com o treino e não são uma validação independente.
3. **Conferência do C0 fora da folga** no BRESSAY e no autor (§2). Os números são os do ONNX, como a spec manda.
4. **Tempo por página pela média, não pela mediana.** A spec não dizia qual. A página soma as linhas, então a
   conta usa a média por linha do conjunto mais lento (BRESSAY); a mediana daria 1,52 s.
5. **Poda sem efeito no teste:** nenhum *k* passou na tolerância, então o Dp é o D, e a linha do Dp repete a
   do D.
6. **Validação em duas etapas:** a grade do W rodou enquanto o ENPD baixava (`run.py validar W`), a do D depois
   (`validar D`), no mesmo `validacao.json`, como no EXP-058.
7. **Leitura esperou memória:** a primeira tentativa ficou parada até haver 1,5 GB livres (o usuário fechou
   programas).

## 9. Regras seguidas

* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) e nenhuma leitura foi para o Git, para relatórios
  ou para o chat. Só números e ids.
* O download foi só de texto e de metadados, por API pública, sem login, com `User-Agent` genérico e sem dados
  do usuário.
* O motor do Leitorum não foi alterado. O ONNX foi lido de onde está, conferido pelo SHA-256 do `config.json`.
* **Dados no D: (`D:\Leitorum-DI\trabalho\exp-059\`, 134 MB):**
  * corpus: `corpus\ENPD.jsonl`, com título, revisão, marcas de licença e SHA-256 de cada página, e
    `corpus\L1-categorias.json`;
  * modelos de língua e podas: `modelos\`;
  * probabilidades (`probs\`), a validação em inglês, as leituras (`teste.json`), as medidas e os logs.
