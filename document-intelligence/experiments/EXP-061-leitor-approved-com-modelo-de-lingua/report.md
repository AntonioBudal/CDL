# EXP-061 — Relatório: leitor treinado só com dados `APPROVED`, com o modelo de língua do site

* **Data:** 2026-12-11
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Não o bastante. Com o modelo de língua do site, o E1 (só `APPROVED`) fica só 0,49 ponto à frente do leitor
de hoje no BRESSAY, e a regra pedia 1 ponto. O motor fica como está.** O E1 melhora tudo um pouco, mas nenhuma
semente passa sozinha.

| Conjunto | G0 (site, guloso) | **Dp (motor hoje)** | E1g (guloso) | E1d (com o modelo de língua) |
| :--- | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 29,3 % | **21,1 %** | 28,1 % | 20,6 % |
| GNHK (1.918) | 15,1 % | **12,5 %** | 13,9 % | 11,5 % |
| autor (62) | 57,3 % | **53,4 %** | 53,6 % | 51,2 % |

E1g e E1d são a média de duas sementes, com α 0,3 e β 2.

* **H1 refutada:** no BRESSAY, −0,49 ponto. Por semente, −0,16 (1234) e −0,82 (4321).
* **H2 confirmada:** no GNHK, −0,95 ponto.
* **H3 refutada:** nenhuma semente passa em H1 sozinha.
* **H4 (descreve):** o autor fica −2,2 pontos.
* **Decisão: `motor_fica`.**

**O que o experimento mostra:**
* **Os ganhos se sobrepõem.** Sem o modelo de língua, o E1 lê 1,2 ponto melhor que o leitor do site no
  BRESSAY. Com ele, a vantagem cai para 0,5 ponto. O modelo de língua rende 7,5 pontos no E1 e 8,2 no leitor do
  site, porque corrige em parte os mesmos erros que o treino com o Emuru corrigiu.
* **O E1 não tira o leitor de hoje do lugar,** mas também não piora nada: os três conjuntos melhoram. Só o
  BRESSAY ficou abaixo do limite da regra.
* **A distância ao R1 com o modelo de língua (15,4 %) continua de 5,2 pontos.** Essa distância é o que o
  português real (a BFL) ensina e o sintético não ensina.

## 2. Exportação e leitura

* **Exportação:**
  * os dois pesos do E1 (EXP-056) foram exportados para ONNX com o roteiro do EXP-017;
  * diferença máxima PyTorch × ONNX: 8,0e-6, em sete larguras de 320 a 3.200 px (tolerância 1e-3);
  * o alfabeto é igual ao do leitor do site (18.710 colunas), e os modelos de língua do motor servem sem mudança;
  * SHA-256 em [export.json](./export.json).
* **Guloso pelo ONNX, com o preparo do motor, contra o PyTorch do EXP-056:**

  | Conjunto | Semente 1234 | Semente 4321 | Diferença |
  | :--- | ---: | ---: | :--- |
  | BRESSAY | 28,3 % | 28,0 % | −0,4 e −0,6 ponto |
  | GNHK | 14,1 % | 13,8 % | 0,0 e 0,0 |
  | autor | 54,3 % | 52,9 % | −2,0 e −1,8 (só descreve) |

  BRESSAY e GNHK ficam dentro da folga de 1 ponto. No autor, ler como o site lê melhora, como já acontecia com o
  leitor do site no EXP-059 (−1,6).
* **A poda das colunas não mudou nenhuma leitura gulosa,** nos cinco conjuntos das duas sementes.

## 3. Validação (BRESSAY val 500; a do GNHK só descreve)

| α \ β | 1 | 2 | 3 |
| :--- | ---: | ---: | ---: |
| 0,3 | 23,5 % | **22,4 %** | 24,6 % |
| 0,5 | 24,9 % | 22,6 % | 23,5 % |
| 0,8 | 28,9 % | 25,2 % | 24,4 % |

Valores: CER médio das duas sementes. O guloso fica em 29,9 %.

* **Escolha: α 0,3 e β 2,** na borda de baixo do α. A spec não estende a grade; o α de 0,5 fica só 0,2 ponto
  atrás.
* **O leitor do site no mesmo conjunto:** 23,5 % com α 0,5 e β 3. A vantagem de 1,1 ponto na validação virou
  0,5 no teste.
* **GNHK val (só descreve):** 8,8 % com α 0,3 e β 2, contra 10,3 % do leitor do site. Essas linhas vêm das mesmas
  fotos com que o E1 foi treinado.
* **Semente para o produto,** se fosse o caso: a 4321 (21,9 % na validação).

## 4. Teste por semente

| Conjunto | Medida | Dp | E1d 1234 | E1d 4321 |
| :--- | :--- | ---: | ---: | ---: |
| BRESSAY | CER | 21,1 % | 21,0 % | 20,3 % |
| | WER | 50,3 % | 53,2 % | 51,9 % |
| | acentos | 62,5 % | 57,2 % | 60,9 % |
| GNHK | CER | 12,5 % | 11,7 % | 11,3 % |
| | WER | 37,4 % | 38,4 % | 37,0 % |
| autor | CER | 53,4 % | 52,7 % | 49,7 % |
| | 20 densas | 61,8 % | 57,1 % | 55,6 % |
| | 42 outras | 45,9 % | 48,8 % | 44,3 % |

* **A semente pesa:** 0,7 ponto no BRESSAY e 3,0 no autor. A diferença para o motor de hoje é do tamanho desse
  ruído.
* **O WER do BRESSAY piora** (52,5 % na média, contra 50,3 %), embora o CER melhore. O E1 acerta mais letras,
  mas erra mais palavras.
* **Os acentos melhoram** (59,1 % contra 62,5 %), com o texto de Dom Casmurro nas linhas do Emuru.
* **Tempo:** 0,066 s por linha no pior conjunto, 1,97 s por página de 30 linhas. O leitor de hoje com o modelo
  de língua faz 1,64 s.

## 5. Hipóteses e decisão

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| H1 | o leitor `APPROVED` melhora o português do site | BRESSAY(E1d) ≤ Dp − 1,0 | **refutada** (−0,49) |
| H2 | não piora o inglês | GNHK(E1d) ≤ Dp | **confirmada** (−0,95) |
| H3 | é estável | as duas sementes passam em H1 e H2 sozinhas | **refutada** (H1 falha nas duas) |
| H4 | autor (descreve) | — | −2,24 |

**Decisão: o motor fica como está (feature 124).** Pela spec, o caminho gerador continua fechado, agora também
com o modelo de língua.

**Próximos passos possíveis:**
* **Com o que existe hoje,** o site chegou perto do que dados abertos e de licença limpa dão:
  * mais texto para o modelo de língua rendeu 0,5 ponto (EXP-060);
  * o leitor treinado com o Emuru também rendeu 0,5 ponto (este experimento).

  O que falta é manuscrito em português **com licença para produto**: as respostas dos autores do BRESSAY, da
  BFL ou do CLUL, que estão com o usuário.
* **Juntar os dois ganhos pequenos** (E1 + modelos podados do EXP-060) é uma possibilidade, mas cada um ficou
  dentro do ruído entre sementes. Somados, dariam no máximo cerca de 1 ponto, e a regra pediria repetição.

## 6. Desvios do plano

1. **Conferência do guloso só no BRESSAY e no GNHK.** O autor (62 linhas) ficou fora da folga de 1 ponto, como
   o leitor do site já ficava no EXP-059. O motivo está no §2.
2. **A escolha ficou na borda da grade (α 0,3).** A spec não previa estender, e o α seguinte (0,5) fica a
   0,2 ponto.

## 7. Regras seguidas

* Nenhuma imagem, recorte, transcrição ou leitura foi para o Git, para relatórios ou para o chat. Só números e
  ids.
* Sem treino e sem download. Os ONNX, as probabilidades e as leituras ficam em
  `D:\Leitorum-DI\trabalho\exp-061\`.
* O motor do Leitorum não foi alterado.
