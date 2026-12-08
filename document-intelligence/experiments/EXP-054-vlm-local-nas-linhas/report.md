# EXP-054 — Relatório: modelo visão-linguagem local lendo as linhas

* **Data:** 2026-12-08
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Não há professor local desse tamanho para a letra do autor.** O Qwen3-VL-4B lê bem a letra dos outros, mas
não a do autor, e é lento demais para rotular em volume.

* **H1 refutada:** no autor, o VLM erra 87,6 % contra 51,3 % do R1 (36,3 pontos pior; o critério pedia 10
  melhor). Mesmo tirando as 8 linhas em que ele dispara texto a mais, fica em 43,4 % contra 45,7 % do R1 nas
  mesmas linhas: 2,3 pontos melhor, longe dos 10.
* **H2 confirmada:** no BRESSAY, o VLM erra 19,7 % contra 22,7 % do R1 na mesma amostra. No GNHK, 12,7 % contra
  13,9 %.
* **H3 refutada:** 23,7 s por linha (mediana), acima de 15 s; pico do servidor 4,08 GB, abaixo de 5 GB.
* **Decisão** (regra da spec, escrita antes): com a H1 refutada, **imagens de manuscrito sem transcrição não
  viram dados por esse caminho.**

## 2. Medidas

Sem treino. As mesmas linhas para os dois leitores: autor (62, recorte A2), BRESSAY e GNHK (300 cada, semente
`exp-054`). O R1 repetiu os 51,27 % do EXP-052 no autor.

| Conjunto | Leitor | CER | WER | Omissões | Trocas | Inserções |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| autor | R1 | **51,3 %** | 89,8 % | 50,8 % | 42,4 % | 6,8 % |
| autor | VLM | **87,6 %** | 117,2 % | 8,6 % | 37,2 % | 54,2 % |
| BRESSAY | R1 | **22,7 %** | 62,9 % | 25,9 % | 67,4 % | 6,7 % |
| BRESSAY | VLM | **19,7 %** | 37,7 % | 23,1 % | 64,4 % | 12,5 % |
| GNHK | R1 | **13,9 %** | 46,6 % | 23,7 % | 63,3 % | 13,0 % |
| GNHK | VLM | **12,7 %** | 33,3 % | 10,1 % | 47,5 % | 42,4 % |

Omissões, trocas e inserções são partes do erro de cada leitor (somam 100 %).

**No autor, densas e outras:**

| Leitor | 20 densas | 42 outras |
| :--- | ---: | ---: |
| R1 | 61,1 % | 42,3 % |
| VLM | 85,0 % | 89,9 % |

* **O VLM não pula o que não lê:** escreve outra coisa no lugar. No autor, mais da metade do erro dele é texto a
  mais (54 %), onde o do R1 é omissão (51 %). Nenhuma resposta veio vazia.
* **Um punhado de linhas pesa muito.** Em 8 das 62 linhas do autor e 11 das 300 do GNHK, a resposta tem mais de
  1,5 vez o tamanho da referência (repetição até o teto de 128 tokens). No BRESSAY, nenhuma.

**Por linha (VLM):**

| Conjunto | CER mediano por linha | Linhas com CER < 10 % | Respostas > 1,5× a referência |
| :--- | ---: | ---: | ---: |
| autor | 46,8 % | 3,2 % | 8 de 62 |
| BRESSAY | 16,6 % | 36,0 % | 0 de 300 |
| GNHK | 5,9 % | 61,3 % | 11 de 300 |

**Sem as respostas disparadas** (observação fora das hipóteses; o corte usa o tamanho da referência, que um
rotulador não teria):

| Conjunto | Linhas | R1 | VLM |
| :--- | ---: | ---: | ---: |
| autor | 54 | 45,7 % | 43,4 % |
| GNHK | 289 | 13,3 % | 9,6 % |

## 3. Custo do VLM

| Medida | Valor |
| :--- | ---: |
| linhas lidas | 662 |
| mediana por linha | 23,7 s (autor 13,1 s; BRESSAY 23,1 s; GNHK 26,3 s) |
| tempo total de leitura | 5,9 h |
| pico do `llama-server` | 4,08 GB |
| prompt (SHA-256) | `08b646c1055c940dfd38f038ecda14b5c78c735aef9258e1a02e6a507626f86a` |

Nesse ritmo, rotular 8 mil linhas (o tamanho de uma lista de treino da receita) levaria cerca de 53 h.

## 4. Hipóteses

| # | Hipótese | Critério | Medida | Resultado |
| :--- | :--- | :--- | ---: | :--- |
| **H1** | o VLM lê a letra do autor muito melhor | VLM ≤ R1 − 10 pontos no autor | 36,3 pontos **pior** | **refutada** |
| **H2** | o VLM é um leitor geral pelo menos tão bom quanto a receita | VLM ≤ R1 no BRESSAY | 19,7 % contra 22,7 % | **confirmada** |
| **H3** | o VLM cabe como professor local | mediana ≤ 15 s e pico ≤ 5 GB | 23,7 s e 4,08 GB | **refutada** (tempo) |

## 5. Decisão

Pela regra da spec: **H1 refutada → não há professor local desse tamanho para a letra do autor**, e imagens de
manuscrito da internet sem transcrição não viram rótulos por esse caminho.

O que o experimento mostra além disso:

* **O VLM é melhor leitor geral que a receita** (H2), sem nenhum treino, no português do BRESSAY e no inglês do
  GNHK. Na letra do autor, que é a que importa para o produto, ele não é: na melhor leitura possível (sem as
  respostas disparadas), fica a 2,3 pontos do R1.
* **Rótulos dele seriam ruins justamente onde faltam dados.** Uma letra nova e difícil é o caso do autor, e
  nela o VLM inventa texto em vez de deixar lacunas. Esses rótulos ensinariam erros ao leitor.
* **E é caro.** Mesmo onde lê bem, 24 s por linha em CPU tornam uma lista de treino uma tarefa de dias.

A decisão de dados continua sem caminho novo: o que moveu o leitor até agora foi português manuscrito real com
transcrição (R1).

## 6. Desvios do plano

1. **Espera de memória baixada.** A spec pedia ≥ 4,5 GB livres para subir o servidor e ≥ 1,5 GB por linha. A
   máquina tem 7,9 GB, com ~3,3 GB livres parada e ~0,3 GB com o servidor carregado, então nenhuma das duas
   esperas era atingível. Com a permissão do usuário para usar a RAM, os limites viraram 3,0 GB e 0,2 GB. A
   leitura terminou sem falta de memória.
2. **Pico lido depois da rodada.** O `vlm_lines.py` procurava o `llama-server` como filho direto do processo
   que o subia, mas o Python do ambiente é um lançador, e o servidor era neto. Por isso o pico não foi lido
   durante a rodada, e o servidor não foi encerrado no fim. O pico (4,08 GB, `PeakWorkingSet64`, que vale para
   toda a vida do processo) foi lido depois, e o servidor foi encerrado à mão. A busca agora procura o
   `llama-server` da porta 8080.
3. **Uso do professor reescrito antes da leitura** (aprovado pelo usuário em 2026-12-07): "rotular imagens de
   manuscrito da internet" em vez de "corrigir rascunhos de uma coleta". Hipóteses e limites não mudaram.

## 7. Regras seguidas

* O servidor escutou só em 127.0.0.1, e nada saiu da máquina. Nada foi baixado. O modelo é a cópia do
  EXP-027, com os hashes conferidos pelo `vlm_server.py` antes de subir.
* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) e nenhuma leitura do VLM ou do R1 foi para o
  Git, para relatórios ou para o chat. Só números e ids.
* **Dados no D: (`D:\Leitorum-DI\trabalho\exp-054\`):** amostras (`medida/`), leituras (`vlm.json`,
  `leituras_r1.json`), custo e logs.
