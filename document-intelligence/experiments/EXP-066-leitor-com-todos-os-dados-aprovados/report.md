# EXP-066 — Relatório: leitor com todos os dados aprovados

* **Data:** 2026-12-27 (treino de 2026-12-20 a 2026-12-27, com pausas)
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Com todos os dados aprovados, o leitor (B2) erra 7,2 % no BRESSAY, contra 9,2 % do B1, e melhora também no
GNHK, no autor e no LdoD. H1, H2 e H3 são confirmadas: o B2 passa a ser o candidato ao site, na semente 1234.**
O texto do BRESSAY no modelo de língua, usado só nas linhas em português (variante L), leva o BRESSAY a 5,6 %, mas
piora o autor e o LdoD além dos limites: H4 é refutada. **O portão A (5 %) não passa:** faltam 2,2 pontos.

| Conjunto | B1d (EXP-064) | B2d | Diferença | B2L | L − B2d |
| :--- | ---: | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 9,15 % | **7,23 %** | −1,92 | 5,59 % | −1,64 |
| GNHK (1.918) | 12,30 % | **11,67 %** | −0,63 | 11,98 % | +0,31 |
| autor (62, 512 px) | 38,72 % | **36,44 %** | −2,28 | 37,57 % | +1,13 |
| LdoD (1.165) | 31,52 % | **29,71 %** | −1,81 | 30,63 % | +0,92 |

CER médio das duas sementes, no teste. B1d e B2d: modelo de língua do motor (PTPD + ENPD, α 0,3, β 2).

* **H1 confirmada:** 7,23 % (limite 8,15 %).
* **H2 confirmada:** GNHK 11,67 % (limite 12,47 %, o site), autor 36,44 % (39,22 %), LdoD 29,71 % (32,02 %).
* **H3 confirmada:** cada semente passa sozinha (7,05 % e 7,41 %).
* **H4 refutada em quatro critérios:** autor +1,13 (limite +0,5), LdoD +0,92 (+0,5), GNHK +0,31 (+0,3) e
  2,03 s por página (2). Os dois últimos ficam no limite; o autor e o LdoD bastam para refutar. Passam o BRESSAY
  (−1,64) e a memória (241 MB, limite 300).
* **Decisão, pela regra da spec:** o candidato é o B2, semente 1234 (menor CER na validação). O motor continua
  com um α só, e o texto do BRESSAY sai do modelo de língua de vez.

## 2. Treino

* **Lista:** BFL 11.923 + BRESSAY treino 19.565 + GNHK 4.498 = 35.986 linhas (309 pessoas, 647 pessoas e 513 fotos).
  Nenhum choque com os congelados por id, foto, página ou SHA-256. Ciclos `produto` run-0030 (semente 1234) e
  run-0031 (4321); o portão de promoção passou na abertura dos dois.
* **Tempo:** 16,4 s por passo na semente 1234 (6.750 passos, ~31 h) e 18,8 s na 4321 (4.500 passos, ~24 h, em
  parte com pouca memória livre). O teste e a decodificação levaram ~2 h.
* **Pausas:** o treino parou várias vezes, a pedido do usuário, e retomou da última cópia. No ensaio, parar e
  retomar deu pesos idênticos aos de treinar direto (diferença 0,0).
* **Exportação para ONNX:** diferença máxima de 1,5e-5 nos cinco modelos (tolerância 1e-3).

## 3. Curva das passadas (validação)

| Leitor | BRESSAY val, guloso | BRESSAY val, com ML | GNHK val, guloso | GNHK val, com ML | Média com ML |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 1234, passada 1 | 12,53 % | 8,40 % | 12,27 % | 9,58 % | 8,99 % |
| 1234, **passada 2** | 11,25 % | **7,29 %** | 11,26 % | **8,72 %** | **8,01 %** |
| 1234, passada 3 | 10,75 % | 7,38 % | 11,20 % | 8,80 % | 8,09 % |
| 4321, passada 1 | 12,65 % | 8,39 % | 12,13 % | 9,21 % | 8,80 % |
| 4321, passada 2 | 11,15 % | 7,59 % | 11,50 % | 8,90 % | 8,25 % |

* **A segunda passada rende 1,0 ponto; a terceira, nada** com o modelo de língua (ML), embora o guloso do BRESSAY
  ainda caia 0,5. Mais passadas com esta lista e esta taxa não são o caminho para os 5 %.
* **O B1 (semente 1234) tinha 9,77 % na BRESSAY val.** A passada 1 do B2 já fica 1,4 ponto abaixo.
* **A GNHK val é otimista:** as 244 fotos dela estão no treino (risco da spec). No GNHK teste, com fotos novas, o B2d
  fica em 11,67 %, contra 8,81 % na validação.

## 4. α e β

* **B2:** vence α 0,3, β 2, no meio da grade: 7,44 % na BRESSAY val. É o mesmo ponto do B1 no EXP-064. **O motor do
  site ainda usa α 0,5 e β 3**, escolhidos para o leitor antigo; a troca do leitor tem de trocar os dois.
* **L (português):** α 0,5, β 2, na borda de cima do α: 5,89 % no desenvolvimento do EXP-065. Com α 0,3 fica
  em 5,94 %. Não foi medido se o α menor pioraria menos o autor e o LdoD.

## 5. Onde o B2 erra (desenvolvimento, 4.109 linhas)

| Medida (com o ML do motor, semente 1234) | B1 (EXP-065) | B2 |
| :--- | ---: | ---: |
| CER | 10,1 % | **7,4 %** |
| sem maiúsculas | 9,5 % | 7,2 % |
| sem acentos | 9,7 % | 7,2 % |
| sem pontuação | 9,0 % | 6,4 % |
| sem espaços | 9,6 % | 7,1 % |
| trocas / omissões / inserções | 64 / 25 / 11 % | 58 / 34 / 8 % |
| linhas perdidas (CER ≥ 50 %) | 1,7 % das linhas, 15 % do erro | 0,7 % das linhas, 8 % do erro |
| página mediana | 7,4 % | 5,2 % |
| pior página | 60 % | 43 % |
| 10 % piores páginas | 31 % do erro | 31 % do erro |

* **A semente 4321 perde mais linhas** (1,1 %, 13 % do erro) e fica em 7,7 %.
* **Os tetos por classe seguem pequenos:** ignorar a pontuação tiraria 1,0 ponto; as outras classes, até 0,4.
* **O erro caiu por igual, mas continua concentrado:** a página mediana está perto dos 5 %, e as 10 % piores páginas
  ainda somam 31 % do erro.

## 6. Descreve

* **Guloso no teste** (média das sementes; B1 → B2): BRESSAY 14,2 → 10,8 %, GNHK 15,3 → 14,6 %, autor 42,5 → 40,4 %,
  LdoD 35,6 → 34,4 %.
* **Palavras e acentos no BRESSAY, B2d:** WER 22,3 % (B1d 27,6 %); erro nos acentos 12,2 % (16,3 %).
* **Por que a L não serve:** o ganho é em redações, o mesmo tipo de texto do treino. No autor e no LdoD, o texto das
  redações atrapalha, como no EXP-065. Limitar o K2 às linhas em português reduziu a piora do GNHK de +0,97 para
  +0,31, mas não a dos outros dois.

## 7. Ressalvas

* **O B2 muda duas coisas em relação ao B1:** mais linhas e mais passadas. A curva separa só uma parte disso.
* **Pares diferentes no α 0,3 da L:** a L usa os três modelos com poda k 2, e o B2d usa o par do motor sem poda. A
  diferença entre eles inclui a poda.
* **Tempo da L:** medido na máquina do usuário, com outros programas abertos; 2,03 s contra o limite de 2 não decide
  nada sozinho.
* **Leitura antecipada do autor:** num ensaio de código, antes do treino, a L leu as 62 linhas do autor com o leitor
  B1. Nenhuma escolha usou esse número.
* **O autor tem só 62 linhas** de 4 páginas em 512 px. As sementes diferem 1,5 ponto entre si.
* **O script que encadeava as etapas** foi apagado com a pasta temporária e recriado com o mesmo conteúdo. Ele só
  chama os programas do `harness/`, na ordem do plano.
* **Conferência:** o CER de 8 combinações de leitor e conjunto foi recalculado com um código independente, com os
  mesmos valores até a quarta casa.

## 8. Próximo passo

* **Site:** o B2 (semente 1234) pode substituir o leitor do motor por uma feature do Leitorum, com as citações da
  BFL e do BRESSAY. O roadmap 12 deixa essa troca como decisão do usuário, sem depender do portão A. Contra o site de
  hoje, o BRESSAY cai de 21,1 % para 7,2 %.
* **EXP-067 (trilha B):** medir de novo o ritmo do rotulador com o B2. Não treina e leva ~2 h.
* **A3 (trilha A):** faltam 2,2 pontos e os dados aprovados acabaram. Proposta para a spec: aumento de dados junto com
  uma taxa que cai no fim do treino, porque a passada 3 mostra que repetir as mesmas linhas com taxa constante parou de
  render. É uma hipótese, ainda sem medida; no EXP-021, degradar as linhas como foto não ajudou, então o aumento teria de
  ser de outro tipo (forma da letra, inclinação, espessura do traço).
* **Autores da BFL e do BRESSAY:** sem aviso por enquanto; ele depende do portão A.
