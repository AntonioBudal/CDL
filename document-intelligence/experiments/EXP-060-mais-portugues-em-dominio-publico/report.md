# EXP-060 — Relatório: mais português em domínio público para o modelo de língua do site

* **Data:** 2026-12-10
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Não. Mais 4,9 M de caracteres de português em domínio público não melhoram o português do site o bastante, e
o motor fica como está.** O candidato que coube no orçamento ganhou no inglês e no autor, mas não no BRESSAY.

| Conjunto | G0 (guloso) | **Dp (motor hoje)** | C = D2-k2 (candidato) | D2-k1 (sem poda, 368 MB) |
| :--- | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 29,3 % | **21,1 %** | 21,3 % | 20,6 % |
| GNHK (1.918) | 15,1 % | **12,5 %** | 11,6 % | 12,5 % |
| autor (62) | 57,3 % | **53,4 %** | 52,0 % | 53,1 % |

* **H1 refutada:** no BRESSAY, o candidato fica +0,16 ponto **pior** que o Dp (limite −0,5).
* **H2 confirmada:** no GNHK, −0,87 ponto.
* **H3 confirmada:**
  * memória: 192 MB a mais, contra 289 MB do Dp e o limite de 300;
  * carga pelo motor: 1,66 s, contra 2,51 s do Dp;
  * decodificação: 1,55 s por página.
* **H4 (descreve):** o autor fica −1,5 ponto.
* **Decisão: `motor_fica`.** Pela regra da spec, só H1, H2 e H3 juntas trocariam os modelos.

**O que o experimento mostra:**
* **Mais texto, sem poda, ajuda pouco.** O D2-k1 tem 3,2 vezes o texto português do Dp (7,1 M de caracteres
  contra 2,2 M) e ganha só 0,47 ponto no BRESSAY. Além disso, passa da memória (368 MB).
* **A poda devolve a memória e quase não custa qualidade.** O D2-k2 lê como o Dp com 97 MB a menos e carrega
  0,85 s mais rápido. É um ganho de custo, não de leitura, e a regra da spec não o leva ao site.
* **β maior não ajuda:** β 4 e 5 pioram todos os casos. Com o texto novo, o melhor ponto fica no meio da grade.

## 2. O texto novo

| | Páginas | Caracteres |
| :--- | ---: | ---: |
| PTPD (EXP-059) | 291 | 2,20 M |
| PTNOVO (sorteadas agora, domínio público) | 878 | 4,94 M |
| **PTPD2** | 1.169 | **7,14 M** |

* **Download:**
  * sorteadas: 5.693 páginas novas do Wikisource em português, além de 627 repetidas;
  * 3.903 sem texto, 911 sem marca de domínio público e 879 guardadas (855 com a marca na página, 24 na
    obra-mãe);
  * 58 respostas HTTP 429, todas respeitadas pelo `Retry-After`; nenhuma falha.
* **Contaminação:** 1 página nova saiu, porque continha uma linha inteira de um conjunto de medida ou de
  validação.
* **n-gramas do PTPD2:**

  | Poda | n-gramas | Comparação |
  | :--- | ---: | :--- |
  | sem poda | 1,12 M | o PTPD tinha 0,64 M |
  | *k* = 2 | 0,64 M | |
  | *k* = 3 | 0,49 M | |

  O pico ao contar foi de 0,33 GB.

## 3. Custo de cada caso (processo novo)

| Caso | MB a mais (pickle, regra da spec) | MB a mais (`lm.load` do motor) | `.lm.gz` | Carga pelo motor |
| :--- | ---: | ---: | ---: | ---: |
| Dp (PTPD + ENPD) | 289 | 252 | 5,4 MB | 2,51 s |
| D2-k1 | **368** | 323 | 7,2 MB | 3,25 s |
| D2-k2 | 192 | 167 | 4,2 MB | 1,66 s |
| D2-k3 | 152 | 132 | 3,2 MB | 1,21 s |

Na forma em que o motor carrega, a memória fica 12 % a 13 % menor que na contagem do EXP-059.

## 4. Validação (BRESSAY val 500 + GNHK val 500, CER médio)

| Caso | Melhor α | Melhor β | CER médio | Cabe em 300 MB |
| :--- | ---: | ---: | ---: | :--- |
| Dp / Dβ | 0,5 | 3 | 16,87 % | sim |
| D2-k1 | 0,5 | 3 | **16,59 %** | não |
| **D2-k2** | 0,3 | 2 | 16,75 % | sim → **candidato** |
| D2-k3 | 0,3 | 2 | 16,83 % | sim |

* **O Dβ não muda nada.** Com β 4 e 5, o melhor ponto dos modelos de hoje continua α 0,5 e β 3. A borda do
  EXP-059 era falsa: β 4 já piora (18,7 %) e β 5 dispara (22,4 %).
* **Pontos relidos do EXP-059:** os seis pontos do Dp com β 2 e 3 vêm dele (mesmos modelos, conjuntos e
  código).
* **A vantagem na validação era pequena:** o candidato ficava 0,12 ponto à frente do Dp, e no teste ela some
  no BRESSAY.

## 5. Teste

| Conjunto | Medida | Dp | C (D2-k2) | D2-k1 |
| :--- | :--- | ---: | ---: | ---: |
| BRESSAY | CER | 21,1 % | 21,3 % | 20,6 % |
| | WER | 50,3 % | 51,5 % | 48,9 % |
| | acentos | 62,5 % | 65,1 % | 61,8 % |
| | omissões (fração do erro) | 22 % | 28 % | 23 % |
| GNHK | CER | 12,5 % | 11,6 % | 12,5 % |
| | WER | 37,4 % | 36,9 % | 37,5 % |
| autor | CER | 53,4 % | 52,0 % | 53,1 % |
| | 20 densas | 61,8 % | 61,0 % | 60,4 % |
| | 42 outras | 45,9 % | 43,8 % | 46,5 % |

**A escolha de língua:**

| Conjunto | Dp | C | D2-k1 |
| :--- | ---: | ---: | ---: |
| BRESSAY (fração com o inglês) | 3,3 % | 2,4 % | 1,1 % |
| GNHK | 94,9 % | 94,1 % | 94,7 % |
| autor | 32,3 % | 29,0 % | 25,8 % |

Com mais texto português, a escolha erra menos a língua, mas o efeito na leitura é pequeno.

* **O candidato troca acerto por omissão.** Com α 0,3 e β 2, o bônus por letra é menor, e a fração de omissões
  no BRESSAY sobe de 22 % para 28 %. No GNHK, onde o Dp inseria demais (20 % do erro), isso ajuda.
* **O G0 e o Dp foram relidos do EXP-059** (mesmos modelos, α e β), sem decodificar de novo.

## 6. Hipóteses e decisão

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| H1 | melhora o português | BRESSAY(C) ≤ Dp − 0,5 | **refutada** (+0,16) |
| H2 | não piora o inglês | GNHK(C) ≤ Dp + 0,2 | **confirmada** (−0,87) |
| H3 | cabe no site | ≤ 300 MB, carga ≤ Dp + 1 s, ≤ 2 s por página | **confirmada** (192 MB, 1,66 s, 1,55 s) |
| H4 | autor (descreve) | — | −1,49 |

**Decisão: o motor fica como está (feature 124).**

**Próximos passos possíveis:**
* **Custo:** os modelos D2-k2 (192 MB, 1,7 s de carga) dão a mesma leitura do português com menos memória e
  melhoram o inglês e o autor. Isso pede uma decisão própria, com regra escrita antes, porque esta spec só
  admitia trocar por ganho no BRESSAY.
* **Texto:** o modelo de língua de caracteres está perto do teto que o texto aberto dá. Triplicar o português
  rendeu 0,47 ponto. O que separa o site do R1 (15,4 % com o modelo de língua) é o leitor, não o texto.

## 7. Desvios do plano

1. **Medida de memória dupla:** além da medida do EXP-059 (pickle), que a regra usa, também foi medida a
   memória da carga pelo motor (`lm.load` do `.lm.gz`), mais próxima do site. Ela fica 12 % a 13 % menor. A
   escolha não muda com ela.
2. **G0 e Dp relidos do EXP-059** no teste, e os pontos β 2 e 3 do Dp na validação, como o plano previa.

## 8. Regras seguidas

* Nenhuma imagem, recorte, transcrição ou leitura foi para o Git, para relatórios ou para o chat. Só números e
  ids.
* O download foi só de texto e metadados, por API pública, sem login, com `User-Agent` genérico e sem dados do
  usuário.
* O motor do Leitorum não foi alterado.
* **Dados no D: (`D:\Leitorum-DI\trabalho\exp-060\`):**
  * corpus: `corpus\PTNOVO.jsonl`, com título, revisão, marcas de licença e SHA-256 de cada página;
  * modelos e `.lm.gz`;
  * validação, leituras, medidas e logs.
