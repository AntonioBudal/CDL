# EXP-065 — Relatório: onde o B1 erra, e o texto do BRESSAY no modelo de língua

* **Data:** 2026-12-14
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**O texto do BRESSAY treino no modelo de língua do português tira o BRESSAY de 9,2 % para 6,9 %, mas piora o
GNHK, o autor e o LdoD além dos limites. H2 é refutada: pela regra da spec, o modelo de língua fica o PTPD.**
A análise do erro mostra que o que resta está nas trocas de letra do leitor, espalhadas pelas linhas. É um
problema do leitor, e não do modelo de língua: o A2 (treino com todo o BRESSAY treino) vale a pena.

| Conjunto | D* (PTPD) | K* (PTPD + 3× BRESSAY) | Diferença | Limite |
| :--- | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 9,15 % | **6,94 %** | −2,21 | ≤ −1,0 (H1) |
| GNHK (1.918) | 12,30 % | 13,27 % | **+0,97** | ≤ +0,3 (H2) |
| autor (62) | 38,72 % | 39,89 % | **+1,17** | ≤ +0,5 (H2) |
| LdoD (1.165) | 31,52 % | 32,22 % | **+0,70** | ≤ +0,5 (H2) |

CER médio das duas sementes do B1, no teste. D*: PTPD, k 1, α 0,3, β 2. K*: o K2, k 2, α 0,5, β 2.

* **H1 confirmada:** −2,2 pontos no BRESSAY; cada semente passa sozinha (9,05 → 6,78 % e 9,25 → 7,11 %).
* **H2 refutada:** as três medidas fora do BRESSAY pioram além do limite.
* **H3 confirmada:** as duas sementes passam em H1.
* **H4 confirmada:** 184 MB a mais para os dois modelos de língua (limite 300) e 1,23 s por página de 30 linhas
  (limite 2).
* **Decisão:** o modelo de língua da trilha A continua o PTPD. O K2 fica a 2,2 pontos melhor no BRESSAY e
  custa 1,0 ponto no GNHK, 1,2 no autor e 0,7 no LdoD.

## 2. Conjuntos e modelos de língua

* **Desenvolvimento:** a validação oficial do BRESSAY tem 4.609 linhas; tiradas as 500 congeladas, ficam
  **4.109 linhas de 154 páginas**. Nenhuma página do desenvolvimento está no treino (647 páginas). Os
  congelados foram conferidos pelo SHA-256 antes de gravar.
* **Texto do BRESSAY treino:** 19.565 linhas da divisão oficial de treino. A regra de contaminação tirou 109
  (linhas que contêm uma linha de medida); ficaram 19.456 linhas, 1.725.901 caracteres. O PTPD tem 9.345
  linhas e 2.200.516 caracteres.
* **Paráfrases:** só 1 das 2.000 linhas do BRESSAY teste fica perto de uma linha de treino (trigramas de
  palavras). O ganho no BRESSAY não vem de cópia de linhas.
* **Memória a mais por modelo de língua (PT + EN):**

| k | D | K1 | K2 |
| ---: | ---: | ---: | ---: |
| 1 | 289 MB | 325 MB | 326 MB |
| 2 | 146 MB | 169 MB | 184 MB |
| 3 | 113 MB | 122 MB | 154 MB |

K1 e K2 sem poda passam dos 300 MB; a regra escolhe k 2 nos dois (dentro de 0,3 ponto do k 1 na validação).

## 3. Validação (desenvolvimento, 4.109 linhas)

Melhor β para cada α, CER médio das duas sementes:

| Modelo, k | α 0,1 | α 0,2 | α 0,3 | α 0,5 |
| :--- | ---: | ---: | ---: | ---: |
| D, k 1 | 11,83 % | 10,58 % | **9,89 %** | 9,99 % |
| K1, k 2 | 10,89 % | 9,04 % | 8,10 % | **7,58 %** |
| K2, k 2 | 10,59 % | 8,73 % | 7,91 % | **7,38 %** |

* **D* repete o B1d do EXP-064** (α 0,3, β 2): estender a grade do α para baixo não rende. No teste, D* dá os
  mesmos 9,15 % do EXP-064.
* **K1 e K2 ficam na borda de cima do α** (0,5). Um α maior poderia render mais no BRESSAY, mas a piora fora
  dele (§1) cresce com o peso do modelo de língua.
* **K*:** o K2 (7,38 % contra 7,58 % do K1).

## 4. Onde o B1 erra (desenvolvimento)

| Medida | B1 guloso | B1 com D* |
| :--- | ---: | ---: |
| CER | 15,0 % | 10,1 % |
| sem maiúsculas | 14,2 % | 9,5 % |
| sem acentos | 14,6 % | 9,7 % |
| sem pontuação | 13,9 % | 9,0 % |
| sem espaços | 14,3 % | 9,6 % |
| trocas / omissões / inserções | 62 / 31 / 7 % | 64 / 25 / 11 % |
| linhas perdidas (CER ≥ 50 %) | 1,8 % das linhas, 11 % do erro | 1,7 % das linhas, 15 % do erro |
| página mediana | 12,6 % | 7,4 % |
| 10 % piores páginas | 26 % do erro | 31 % do erro |
| fora do alfabeto | 0 | 0 |

Semente 1234; a 4321 dá o mesmo quadro (CER com D* 10,0 %, 68 linhas perdidas).

* **Os tetos por classe são pequenos.** Com o D*, ignorar a pontuação tiraria 1,1 ponto; as maiúsculas,
  0,6; os espaços, 0,4; os acentos, 0,3. Nenhuma classe sozinha leva perto de 5 %.
* **Dois terços do erro são trocas de letra.** O resto do erro está espalhado: a página mediana fica a 7,4 % e
  as linhas perdidas são 15 % do erro.
* **Uma parte está em poucas pessoas:** as 10 % piores páginas (15 de 154) somam 31 % do erro, e a pior chega
  a 60 %. Mais pessoas no treino (A2) atacam isso diretamente.
* **Nenhum caractere fora do alfabeto** no desenvolvimento: o alfabeto não limita.
* **Tamanho da linha:** as curtas (até 20 caracteres, 39 linhas) erram mais (14 %), mas são 1 % das linhas.

## 5. Descreve

* **Distância à meta de 5 %:** o B1 com o PTPD está a 4,2 pontos no BRESSAY teste. O K2 encurtaria para 1,9,
  mas não passa em H2.
* **Por que o GNHK piora com o K*:** a escolha por linha não muda (94,5 % das linhas do GNHK vão para o inglês
  com D*, 94,3 % com K*). Nas linhas em inglês, o que muda é o α maior (0,5 contra 0,3) e a poda do modelo
  inglês (k 2 contra k 1). Não foi medido qual dos dois pesa mais.
* **A escolha por linha fica com o inglês** em 0,15 % das linhas do BRESSAY teste, 0,4 % do desenvolvimento,
  ~8 % do LdoD, 8–13 % do autor e ~94 % do GNHK. No autor e no LdoD, essas linhas em inglês são leituras de
  português que o leitor erra; a escolha não tem como acertar.
* **O autor não ganha nada com o texto das redações:** na semente 1234 fica igual (40,1 → 40,2 %), na 4321
  piora 2,3 pontos. O texto do BRESSAY ensina o assunto das redações, e não a escrita em geral.

## 6. Próximo passo

* **A2 (EXP-066) segue como planejado:** o erro que resta é do leitor (trocas de letra, poucas pessoas
  difíceis), e mais redações de mais pessoas no treino atacam as duas coisas.
* **Uma variante barata para o A2 medir junto, sem treino:** um α por língua (o K2 só no português, com o inglês
  como hoje). Ela pode manter o GNHK e ainda render no BRESSAY; o autor e o LdoD precisam ser vigiados do mesmo
  jeito, porque também pioram.
* **Riscos honestos:** o K2 rende no BRESSAY porque é texto do mesmo tipo (redações sobre os mesmos temas). Um
  número de 5 % que dependa dele vale para redações, não para a escrita em geral; por isso H2 continua no
  portão.
