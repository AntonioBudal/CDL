# EXP-065 — Onde o B1 erra, e o texto do BRESSAY no modelo de língua

* **Criado em:** 2026-12-14
* **Status:** `DONE` em 2026-12-14 ([relatório](./report.md)); `APPROVED` pelo usuário em 2026-12-14 ("Approve")
* **Roadmap:** passo A1 do [roadmap dos 5 %](../../docs/replanejamento-0.13/12-roadmap-5-por-cento-e-modelos-proprios.md)
* **Origem:**
  * o B1 do EXP-064 lê o BRESSAY a 9,2 % com o modelo de língua do motor. A meta do usuário é **5 %** com o leitor
    rápido, sem piorar o GNHK, o autor e o LdoD;
  * antes de gastar 25–50 h de CPU num treino maior (A2), é preciso saber onde estão os 9,2 %;
  * a alavanca mais barata ainda não foi usada: o texto do BRESSAY treino (19.565 linhas, agora `APPROVED`) no
    modelo de língua do português. Hoje o PT é só o PTPD (Wikisource em domínio público, 2,2 M de caracteres),
    que não tem nada de redação;
  * no EXP-064 o α ficou na borda de baixo da grade (0,3) nos dois leitores.
* **Depende de:**
  * os ONNX do B1 (duas sementes) e as probabilidades já gravadas pelo EXP-064;
  * o modelo de língua de caracteres do EXP-057 (`CharLM`, ordem 6, Witten-Bell), a construção, a poda e a
    medida de memória do EXP-059, e a decodificação `decode_rows`;
  * o BRESSAY treino no catálogo (`upe-bressay`, EXP-064).
* **Decide:** se o texto do BRESSAY entra no modelo de língua da trilha A, e qual alavanca o EXP-066 ataca.

---

## 1. Perguntas

1. **Onde o B1 erra?** Que parte dos 9,2 % vem de omissão, acento, pontuação, maiúscula, espaço, linhas
   perdidas e pessoas difíceis? Quanto cada uma tiraria se fosse resolvida?
2. **O texto do BRESSAY treino no modelo de língua do português tira pelo menos 1 ponto do BRESSAY, sem piorar
   o autor, o LdoD e o GNHK, e cabendo na memória do motor?**

## 2. Conjuntos

| Conjunto | Linhas | Uso |
| :--- | ---: | :--- |
| **BRESSAY desenvolvimento (nova)** | 4.109 | a validação oficial do BRESSAY (154 páginas, 4.609 linhas) **menos** as 500 da validação congelada. Só para a análise (pergunta 1); nunca treino nem escolha |
| BRESSAY val 500 (`splits/validacao-v1.json`) | 500 | escolha de α, β, poda e variante (pergunta 2) |
| BRESSAY teste | 2.000 | teste, lido uma vez |
| GNHK teste | 1.918 | teste |
| autor (A2, 512 px) | 62 | teste |
| LdoD | 1.165 | teste (compara condições, não é número absoluto) |

A análise usa só o desenvolvimento e a val 500, para que as escolhas dos próximos experimentos não saiam do
teste.

## 3. Pergunta 1 — análise do erro (só descreve)

Sobre o B1 com a melhor decodificação do motor (condição D abaixo), nas duas sementes, no desenvolvimento:

* **Por operação:** parte do erro em omissão, troca e inserção.
* **Tetos por classe:** o CER se fossem ignorados maiúscula e minúscula, acentos, pontuação ou espaços, um de
  cada vez. A diferença para o CER real é o máximo que resolver aquela classe renderia.
* **Linhas perdidas:** as linhas com CER ≥ 50 %, quantas são e que parte do erro carregam.
* **Por tamanho:** CER por faixa de comprimento da referência.
* **Por pessoa (página):**
  * mediana e pior pessoa;
  * a parte do erro das 10 % piores páginas.
* **Marcas de transcrição:** caracteres da referência fora do alfabeto do leitor ou marcas de transcrição do
  BRESSAY; contagem e parte do erro.
* **Guloso × modelo de língua:** o que o modelo de língua já corrige em cada classe.
* **Saída:** uma tabela "se a classe X fosse resolvida, o CER iria a Y" e a recomendação para o EXP-066.

## 4. Pergunta 2 — o texto do BRESSAY no modelo de língua

O leitor é o mesmo em todas: B1, duas sementes. Muda só o modelo de língua do português; o inglês (ENPD) fica.

| Condição | Modelo do português |
| :--- | :--- |
| **D** | PTPD (o motor hoje) |
| **K1** | PTPD + o texto do BRESSAY treino |
| **K2** | PTPD + o texto do BRESSAY treino repetido 3 vezes (mais peso para a redação) |

* **Texto do BRESSAY treino:**
  * só as linhas das 647 páginas de `training.txt`;
  * saem as linhas que contêm uma linha de medida inteira (val 500, desenvolvimento, teste), pela regra de
    contaminação do EXP-057. Quantas saem é relatado.
* **Grade:** α ∈ {0,1; 0,2; 0,3; 0,5} × β ∈ {1; 2; 3}, a mesma para as três condições, na val 500, média das
  sementes. Inclui α menores, porque 0,3 ficou na borda no EXP-064.
* **Poda:** k ∈ {1; 2; 3}, a menor que caiba em **300 MB** e fique a até 0,3 ponto da sem poda (regra do
  EXP-059).
* **Escolha:**
  * D* é a melhor D;
  * K* é a melhor entre K1 e K2, com α, β e k próprios.

## 5. Hipóteses

Todas com a média das duas sementes, no teste.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o texto do BRESSAY ajuda o BRESSAY | BRESSAY(K*) ≤ BRESSAY(D*) − 1,0 |
| **H2** | não estraga o resto | autor(K*) ≤ autor(D*) + 0,5 **e** LdoD(K*) ≤ LdoD(D*) + 0,5 **e** GNHK(K*) ≤ GNHK(D*) + 0,3 |
| **H3** | é estável | as duas sementes passam em H1 sozinhas |
| **H4** | cabe no motor | memória dos dois modelos de língua ≤ 300 MB **e** ≤ 2 s por página de 30 linhas |

**Regra de decisão:**
* **H1–H4 confirmadas:** K* entra na receita da trilha A (o modelo de língua dos próximos experimentos). Não
  vai ao site por este experimento.
* **Alguma refutada:** o modelo de língua fica o PTPD, e o relatório diz por quanto.
* **Em qualquer caso:** a análise da pergunta 1 diz o que o EXP-066 ataca.

**Descreve:**
* D* contra o B1d do EXP-064 (o efeito de estender a grade do α);
* quanto o BRESSAY ainda dista de 5 % e quanto cada classe da análise poderia render;
* a fração das linhas em que a escolha por linha fica com o inglês.

## 6. Regras

* **Sem treino do leitor.** Só decodificação, construção de modelos de língua e contas.
* **O texto do BRESSAY no modelo de língua é treino:** só a divisão oficial de treino, e nunca linha da val 500,
  do desenvolvimento ou do teste.
* **Nada sai do D::** nenhuma imagem, recorte, transcrição, leitura ou trecho de texto vai para o Git, para
  relatórios ou para o chat. Os modelos de língua (que guardam n-gramas do texto) ficam em
  `D:\Leitorum-DI\trabalho\exp-065\`. Só números e ids vão para o Git.
* Os congelados ficam intocados.
* Espera de ≥ 1,5 GB de RAM livre. Sem download.
* **Riscos honestos:**
  * o BRESSAY teste é do mesmo tipo de texto: o ganho no BRESSAY pode não passar para outros textos. É por
    isso que H2 vigia o autor e o LdoD;
  * redações sobre o mesmo tema repetem frases entre pessoas. A regra de contaminação tira as linhas
    idênticas, mas não as paráfrases.
