# EXP-064 — Leitor do produto treinado com a BFL e o BRESSAY

* **Criado em:** 2026-12-13
* **Status:** `DONE` em 2026-12-14 ([report](./report.md)); `APPROVED` pelo usuário em 2026-12-13 ("Approve")
* **Origem:**
  * em 2026-12-12 os autores da BFL e do BRESSAY autorizaram o uso no Leitorum (não comercial, sem redistribuir
    imagens e transcrições, com citação). As duas fontes estão `APPROVED` no catálogo
    ([respostas](../../docs/replanejamento-0.13/mensagens-de-licenca.md));
  * o R1 (EXP-048: BFL 6 mil + GNHK 2 mil, taxa 2,5e-5, 392 passos) é o melhor leitor medido: BRESSAY 23,2 % no
    guloso e 15,4 % com o modelo de língua da Wikipédia (EXP-058). O site hoje (feature 124) dá 21,1 %;
  * o R1 não pode ser promovido como está: os ciclos dele (run-0018 e run-0019) foram abertos quando a BFL era
    `EXPERIMENT_ONLY`, e o portão de promoção do catálogo recusa, com razão. É preciso treinar de novo, num ciclo
    `produto`;
  * o treino do BRESSAY (19.565 linhas, 647 pessoas, divisão oficial) levou o BRESSAY a 13,6 % no EXP-014, mas
    nunca foi medido fora das redações do próprio BRESSAY.
* **Depende de:**
  * a receita e o treino do EXP-031P/044/048 (`train.py`, `evaluate.py`), a lista do G1 (run-0011);
  * a exportação, as probabilidades e a decodificação do EXP-061 (preparo do site, PTPD + ENPD do motor);
  * o LdoD do EXP-063 (1.165 linhas, `APPROVED`, fora de qualquer treino), como medida de português que não é
    redação do BRESSAY.
* **Decide:** qual leitor (se algum) vai ao site por uma feature do Leitorum que troque o leitor do motor.

---

## 1. Pergunta

**Treinado num ciclo de produto, com a BFL e, a mais, o BRESSAY, o leitor lido como o site lê e com o modelo
de língua do site ganha do leitor de hoje? O BRESSAY acrescenta algo fora das redações dele?**

## 2. Condições

Ajuste fino do PP-OCRv6 small pela receita do R1 (lotes de 16 linhas, margem 640 px, taxa 2,5e-5, modelo
final), **duas sementes (1234 e 4321) e vale a média**, como desde o EXP-048.

| Condição | Lista de treino | Passos | Para quê |
| :--- | :--- | ---: | :--- |
| **Dp** | — (PP-OCRv6 small, o site hoje) | — | referência, relida do EXP-059 |
| **R1p** | a lista do G1: BFL 6.000 + GNHK 2.000 (os itens exatos do run-0011) | 392 | o R1 num ciclo `produto` |
| **B1** | a lista do G1 + **8.000 linhas do BRESSAY treino**, espalhadas pelas 647 pessoas | 784 | o que o BRESSAY acrescenta |

* **B1 tem o dobro de passos** para ver cada linha o mesmo número de vezes que o R1p (16.000 linhas contra
  8.000).
* **R1p deve repetir o R1:** mesma lista, semente e código; o treino em CPU foi determinístico no EXP-049. A
  diferença para o R1 é medida e relatada.
* Os quatro leitores novos viram ONNX e são lidos pelo preparo do motor; o decodificador é o do site (PTPD +
  ENPD, escolha por linha, feixe 8).

## 3. Onde se mede

* **α e β** ({0,3; 0,5; 0,8} × {1; 2; 3}), por condição, com a média das sementes: só na **BRESSAY validação
  500** (`splits/validacao-v1.json`).
* **Teste:** BRESSAY 2.000, GNHK 1.918, autor 62 (A2), como no EXP-061.
* **LdoD 1.165** (EXP-063): o único português manuscrito `APPROVED` fora de qualquer treino. Uma pessoa só e ~6 %
  de rótulos com problema (EXP-047): serve para comparar condições, não como número absoluto.
* O BRESSAY teste é de pessoas que o B1 não viu, mas do mesmo tipo de texto e digitalização. Para o B1, ele
  descreve; o que decide é autor, LdoD e GNHK.

## 4. Hipóteses

Todas com o modelo de língua do site (sufixo *d*) e a média das duas sementes.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o R1p melhora o site | BRESSAY(R1pd) ≤ Dp − 1,0 **e** GNHK(R1pd) ≤ Dp |
| **H2** | o ganho do R1p é estável | as duas sementes passam em H1 sozinhas |
| **H3** | o BRESSAY acrescenta fora das redações | autor(B1d) ≤ autor(R1pd) + 0,5 **e** LdoD(B1d) ≤ LdoD(R1pd) + 0,5 **e** GNHK(B1d) ≤ Dp **e** BRESSAY(B1d) ≤ BRESSAY(R1pd) − 1,0 |
| **H4** | o B1 é estável | as duas sementes do B1 passam em H1 sozinhas |

**Regra de decisão:**
* **H1, H3 e H4 confirmadas:** o candidato ao site é o **B1**.
* **H1 e H2 confirmadas, H3 ou H4 refutada:** o candidato é o **R1p**.
* **H1 refutada:** nada vai ao site; o relatório diz por quanto e onde.
* **Com candidato:** propor ao usuário uma feature do Leitorum que troque o leitor do motor pela semente de menor
  CER na BRESSAY validação, com:
  * a licença de cada fonte e o resumo do ciclo (`resumo-treino`) e o portão `promover-conferir` passando;
  * a citação de Freitas et al. (2008) e Neto et al. (ICDAR 2024), e a atribuição do GNHK, na documentação e
    na tela "Sobre";
  * SHA-256 e paridade, como na 124.
* **Descreve:** o guloso de cada leitor; o R1p contra o R1; quanto o modelo de língua rende em cada um; a
  distância ao R1 com a Wikipédia (15,4 %); os números que o grupo do BRESSAY pediu para conhecer.

## 5. Regras

* Treino **só pelo catálogo**, em ciclos `produto` (só itens `APPROVED`). O BRESSAY entra no catálogo como
  `upe-bressay`, **só a divisão oficial de treino**, com a pessoa (a página) e a divisão em cada item.
* **Congelados intocados:** nenhum item de treino pode ter id ou SHA-256 do BRESSAY teste 2.000, da validação
  congelada (`splits/validacao-v1.json`) ou das 62 linhas do autor. Conferido antes de abrir os ciclos.
* Nenhuma imagem, recorte, transcrição ou leitura vai para o Git, para relatórios ou para o chat. Só números e
  ids.
* Pesos, ONNX, probabilidades e leituras em `D:\Leitorum-DI\`, fora do Git. O BRESSAY no catálogo ocupa ~1 GB.
* O motor do Leitorum não é alterado por este experimento.
* **Memória e tempo:** um treino por vez, retomável, esperando ≥ 1,5 GB livres. R1p ~1 h por semente, B1 ~2 h
  (EXP-048: 52–68 min por 392 passos); ao todo, ~6 h de treino e ~2 h de leitura.
* Sem download.
