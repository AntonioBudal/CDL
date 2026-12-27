# EXP-066 — Leitor com todos os dados aprovados

* **Criado em:** 2026-12-15
* **Status:** `DONE` em 2026-12-27 ([report](./report.md)); `APPROVED` pelo usuário em 2026-12-20 ("Approve")
* **Roadmap:** passo A2 do [roadmap dos 5 %](../../docs/replanejamento-0.13/12-roadmap-5-por-cento-e-modelos-proprios.md)
* **Origem:**
  * o B1 do EXP-064 lê o BRESSAY a 9,2 % com o modelo de língua do motor. A meta do usuário é **5 %** com o leitor
    rápido, sem piorar o GNHK, o autor e o LdoD (o portão A do roadmap);
  * o EXP-065 mostrou que o erro que resta é do leitor: dois terços são trocas de letra, os tetos por classe são
    pequenos, e as 10 % piores páginas somam 31 % do erro. O texto do BRESSAY no modelo de língua rende no
    BRESSAY (6,9 %), mas piora o GNHK, o autor e o LdoD;
  * o B1 usou 8.000 das 19.565 linhas do BRESSAY treino e 6.000 das 11.923 da BFL, e viu cada linha 0,78 vez.
    Os dados aprovados que sobram nunca foram usados juntos.
* **Depende de:**
  * a receita, o treino e a exportação do EXP-064 (`train.py` do EXP-031P pelo `run.py`, `export.py`,
    `probs.py`, `decodificar.py`);
  * o catálogo com BFL (`ufpr-bfl`, 11.923 linhas), BRESSAY treino (`upe-bressay`, 19.565) e GNHK treino
    (5.917), todos `APPROVED`;
  * o modelo de língua K2 do EXP-065 (PTPD + 3× BRESSAY treino, poda k 2), só para a variante de decodificação;
  * o B1d do EXP-064, relido, como referência.
* **Decide:** se o leitor com todos os dados aprovados substitui o B1 como candidato ao site, e se a
  decodificação com um α por língua entra na receita da trilha A.

---

## 1. Pergunta

**Com todos os dados aprovados, na mesma mistura do B1 e com mais passadas, o leitor erra menos no BRESSAY sem
piorar o resto? E o texto do BRESSAY no modelo de língua, usado só nas linhas em português, rende sem o custo no
inglês?**

## 2. Condições

Ajuste fino do PP-OCRv6 small pela receita do B1 (lotes de 16 linhas, margem 640 px, taxa 2,5e-5 constante,
AdamW), a partir do modelo de base, **duas sementes (1234 e 4321)**.

| Condição | Lista de treino | Para quê |
| :--- | :--- | :--- |
| **B1** | relido do EXP-064 (BFL 6.000 + GNHK 2.000 + BRESSAY 8.000; 784 passos) | referência |
| **B2** | **BFL 11.923 + BRESSAY treino 19.565 + GNHK 4.498** = 35.986 linhas; 2.250 passos por passada, até 3 passadas | todos os dados, a mesma mistura |

* **A mesma mistura do B1:** no B1, a BFL era 37,5 %, o BRESSAY 50 % e o GNHK 12,5 %. No B2, a BFL é 33,1 %, o
  BRESSAY 54,4 % e o GNHK fica nos 12,5 %, para proteger o inglês. As 4.498 linhas do GNHK incluem as 2.000 do
  G1, e nenhuma da GNHK val 500.
* **Passadas:** uma passada vê cada linha uma vez (2.250 passos). O B1 viu cada linha 0,78 vez. A semente 1234
  treina até 3 passadas, com uma cópia no fim de cada uma (6.750 passos, ~34 h).
  * **Escolha da passada:** pela média da BRESSAY val 500 e da GNHK val 500, lidas com o modelo de língua do motor
    (α 0,3, β 2).
  * **Parada antecipada:** se a passada 2 não ganhar da 1 por pelo menos 0,3 ponto, a 3 não roda.
  * A semente 4321 treina até a passada escolhida.
* **Variante de decodificação L (sem treino):** a escolha da língua por linha continua a do motor (PTPD contra
  ENPD, α 0,3, β 2). As linhas que ficam com o português são decodificadas de novo com o K2, com α e β próprios.
  O inglês fica com o ENPD e o α do motor. Aplicada ao B2. **Os três modelos usam a poda k 2** (ver §6).

## 3. Onde se mede

* **Passada, α e β:** só na validação.
  * Passada: BRESSAY val 500 + GNHK val 500.
  * α e β do B2: {0,2; 0,3; 0,5} × {1; 2; 3} na BRESSAY val 500.
  * α e β do português na L: {0,2; 0,3; 0,5} × {1; 2; 3} no desenvolvimento do EXP-065 (4.109 linhas).
* **Teste:** BRESSAY 2.000, GNHK 1.918, autor 62 (A2), LdoD 1.165. Lido uma vez.
* O BRESSAY teste é do mesmo tipo de texto do treino; o autor, o LdoD e o GNHK dizem se o leitor continua geral.

## 4. Hipóteses

Média das duas sementes, com o modelo de língua do motor (sufixo *d*), salvo na H4.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | mais dados ajudam no BRESSAY | BRESSAY(B2d) ≤ BRESSAY(B1d) − 1,0 (≤ 8,15 %) |
| **H2** | sem piorar o resto | GNHK(B2d) ≤ o site (12,47 %) **e** autor(B2d) ≤ B1d + 0,5 (≤ 39,22 %) **e** LdoD(B2d) ≤ B1d + 0,5 (≤ 32,02 %) |
| **H3** | é estável | as duas sementes passam em H1 sozinhas |
| **H4** | o α por língua rende | BRESSAY(B2L) ≤ BRESSAY(B2d) − 1,0 **e** GNHK(B2L) ≤ GNHK(B2d) + 0,3 **e** autor(B2L) ≤ autor(B2d) + 0,5 **e** LdoD(B2L) ≤ LdoD(B2d) + 0,5 **e** ≤ 300 MB a mais **e** ≤ 2 s por página de 30 linhas |

**Regra de decisão:**
* **H1–H3 confirmadas:** o candidato ao site passa a ser o B2, na semente de menor CER na validação. A troca do
  leitor no site continua esperando o portão A (5 %) e uma feature do Leitorum.
* **H1, H2 ou H3 refutada:** o candidato continua o B1. O relatório diz por quanto, e o A3 sai do que a análise
  mostrar.
* **H4 confirmada:** a L entra na receita da trilha A (o decodificador dos próximos experimentos). Ela não vai ao
  site por este experimento.
* **H4 refutada:** o motor continua com um α só; o texto do BRESSAY sai do modelo de língua de vez.
* **Portão A:** se o B2 (com a L, se H4 passar) chegar a BRESSAY ≤ 5,0 %, com GNHK ≤ site, autor ≤ B1d + 0,5 e
  LdoD ≤ B1d + 0,5, o relatório diz que o portão passou. O aviso aos autores fica com o usuário.
* **Descreve:**
  * a curva das passadas (guloso e com o modelo de língua, na validação);
  * a análise do erro do EXP-065 (operações, tetos, linhas perdidas, 10 % piores páginas) no desenvolvimento,
    para o B2;
  * o guloso de cada leitor;
  * o tempo de treino por passo e no total.

## 5. Regras

* Treino **só pelo catálogo**, em ciclos `produto` (só itens `APPROVED`); o portão `promover-conferir` tem de
  passar na abertura de cada ciclo.
* **Congelados intocados:** nenhum item de treino pode ter id ou SHA-256 do BRESSAY teste 2.000, do GNHK
  teste 1.918 (nem foto dele), da validação congelada (`splits/validacao-v1.json`, que inclui a GNHK val 500), das
  62 linhas do autor ou do LdoD 1.165. Nenhuma página do desenvolvimento do EXP-065 entra no treino (são da validação oficial). Conferido antes de abrir os
  ciclos; um choque para tudo.
* Nenhuma imagem, recorte, transcrição ou leitura vai para o Git, para relatórios ou para o chat. Só números e ids.
* Pesos, ONNX, probabilidades e leituras em `D:\Leitorum-DI\`, fora do Git.
* O motor do Leitorum não é alterado por este experimento.
* **Memória e tempo:**
  * um treino por vez, retomável, esperando ≥ 1,5 GB livres; o treino lê as imagens do disco a cada lote;
  * o B1 custou ~17 s por passo. Estimativa: ~11 h por passada; ~34 h na semente 1234 e de 11 a 34 h na 4321;
    ~5 h de leitura e decodificação. **Ao todo, de 50 a 75 h,** em segundo plano;
  * a máquina é compartilhada: pausas pedidas pelo usuário param o treino numa cópia e retomam dela.
* Sem download.
* **Riscos honestos:**
  * mais BRESSAY pode puxar o leitor para as redações. É por isso que a BFL entra inteira, o GNHK fica nos 12,5 %
    e H2 vigia o autor e o LdoD;
  * mais passadas podem decorar as 647 pessoas do BRESSAY treino. A escolha da passada é na validação, e
    as pessoas da BRESSAY val 500 são novas para o leitor;
  * **a GNHK val 500 não é de pessoas novas:** as linhas não estão no treino, mas as 244 fotos delas estão. Ela
    tende a favorecer mais passadas. O relatório mostra as duas validações separadas, e o GNHK teste (fotos
    novas) é que decide H2;
  * no EXP-049, treinar mais a lista do G1 não ajudou (BRESSAY 23,2 % → 23,9 % com 4× os passos). Aqui a lista é
    4,5 vezes maior, mas as passadas 2 e 3 podem não render; a parada antecipada existe por isso;
  * o B2 muda duas coisas ao mesmo tempo em relação ao B1 (mais linhas e mais passadas). A curva das passadas
    separa uma parte disso: a passada 1 do B2 vê 2,9 vezes as linhas do B1.

## 6. Emenda antes de rodar (2026-12-20, por delegação)

Feita depois da aprovação e antes de qualquer treino, ao conferir o código reaproveitado. Nenhum critério, limite
ou conjunto de teste muda.

* **Poda da variante L.** A L carrega três modelos de língua. Com o par do motor sem poda mais o K2 (k 2), a medida
  deu 384 MB, acima do limite de 300 da H4: a hipótese não poderia passar. Com k 2 nos três, 241 MB. O k 2 é a
  menor poda igual para os três que cabe no limite.
* **Congelados.** O GNHK teste faltava na lista da §5.
* **Riscos.** Entraram a ressalva da GNHK val 500 e o achado do EXP-049.
