# EXP-052 — Relatório: recorte das linhas do autor

* **Data:** 2026-12-05 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só números, sem texto nem imagem)
* **Dados:** recortes e leituras em `D:\Leitorum-DI\trabalho\exp-052\`, fora do Git. Sem treino, sem modelo
  novo. A anotação e as páginas do autor não mudaram.

## 1. Resumo

1. **O recorte pesava na medida do autor.** Endireitar o polígono de cada linha (A2), em vez de usar o
   retângulo reto em volta dele (A0), baixa o CER da receita R1 de **57,8 % para 51,3 %** (−6,5 pontos). O
   leitor sem ajuste C0 vai de 65,8 % para 58,9 % (−6,9).
2. **O ganho está nas linhas densas:** nelas o R1 vai de 72,1 % para **61,1 %** (−11,0). As outras 42 linhas
   ganham 2,4 pontos (44,7 % → 42,3 %).
3. **O retângulo reto pegava tinta de fora da linha:** na mediana, 28 % da tinta do recorte A0 estava fora do
   polígono. Nas linhas densas eram 44 %, contra 24 % nas outras. Os polígonos são pouco inclinados (1,7° na
   mediana; 2,8° nas densas), mas são longos e finos: 20 px de altura endireitados, contra 33 px no retângulo
   reto (40,5 px nas densas).
4. **As omissões continuam:** caem de 56 % para 51 % do erro, longe dos 40 % do H3.
5. **Decisão pela regra da spec (H1 confirmada): o recorte A2 passa a ser o da medida do autor.** A distância
   ao BRESSAY cai de 34,6 para **28,1 pontos**. Os números antigos ficam no histórico com a marca "A0".

## 2. Resultados

62 linhas do autor, mesmo texto de referência. As densas são as 20 linhas listadas no EXP-051.

| Leitor | Recorte | CER | WER | CER densas (20) | CER outras (42) | Omissões no erro |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| C0 | A0 retângulo reto | 65,8 % | 95,8 % | 79,9 % | 53,1 % | 67,7 % |
| C0 | A1 retângulo, fora pintado | 61,1 % | 94,9 % | 74,3 % | 49,1 % | 62,0 % |
| C0 | **A2 polígono endireitado** | **58,9 %** | 96,0 % | 68,1 % | 50,6 % | 60,3 % |
| R1 | A0 retângulo reto | 57,8 % | 93,8 % | 72,1 % | 44,7 % | 56,1 % |
| R1 | A1 retângulo, fora pintado | 54,1 % | 91,8 % | 69,1 % | 40,4 % | 55,9 % |
| R1 | **A2 polígono endireitado** | **51,3 %** | 89,8 % | **61,1 %** | 42,3 % | 50,8 % |

**Conferência:** o A0 refeito é igual, pixel a pixel, ao recorte do EXP-031P nas 62 linhas. Ele dá exatamente
65,82 % (C0) e 57,75 % (R1).

**Os recortes** (medianas):

| Linhas | Tinta fora do polígono (A0) | Inclinação | Altura A0 | Altura A2 |
| :--- | ---: | ---: | ---: | ---: |
| 20 densas | 44 % | 2,8° | 40,5 px | 20 px |
| 42 outras | 24 % | 1,4° | 28,5 px | 20 px |
| todas | 28 % | 1,7° | 33 px | 20 px |

**Custo:** seis leituras de 62 linhas, em CPU. A leitura esperou RAM livre por algumas horas.

## 3. Hipóteses

Todas com o R1, A2 contra A0.

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| **H1** | o recorte pesa na medida do autor | CER cai ≥ 5 pontos | **confirmada**: −6,5 |
| **H2** | o peso está nas linhas densas | CER das densas cai ≥ 10 pontos | **confirmada**: −11,0 |
| **H3** | as omissões vinham do recorte | omissões abaixo de 40 % do erro | **refutada**: 50,8 % |

Pela regra de decisão (H1 confirmada), **o A2 passa a ser o recorte da medida do autor.**

## 4. O que isso quer dizer

* **Parte da distância do autor era da medida, não da letra.** Com o retângulo reto, uma linha longa e
  levemente inclinada leva junto pedaços das linhas de cima e de baixo. Escalada a 48 px de altura, a letra da
  linha fica pequena entre ruídos.
* **O ganho não vem só de apagar a tinta vizinha.** O A1 apaga a tinta de fora e ganha 3,7 pontos. O A2 também
  endireita e corta a altura, e ganha 6,5.
* **O que sobra continua grande:** 51,3 % contra 23,2 % no BRESSAY, e metade do erro ainda é texto omitido.
  As linhas densas seguem as piores (61,1 %). A letra e o caderno continuam sendo o problema principal.
* **O leitor sem ajuste ganha tanto quanto a receita** (−6,9 contra −6,5). O recorte ajuda qualquer leitor;
  não é um efeito do ajuste.
* **Para o produto:** o pipeline que recorta linhas de caderno deve endireitar o polígono, não usar o
  retângulo reto. Fica registrado como pista; nada vai para `src/` sem spec de produto.

## 5. Decisão

**A medida do autor passa a usar o recorte A2** (`D:\Leitorum-DI\trabalho\exp-052\A2\autor.json`, 62 linhas,
mesmo texto). Números de referência daqui em diante: C0 58,9 % e R1 51,3 %. Os números do EXP-031P ao EXP-051
ficam como estão, lidos como "A0".

**Próximos passos possíveis:**
1. A decisão de dados do EXP-047: CLUL/FLY, autores da BFL e do BRESSAY, ou coleta de páginas de caderno com
   pessoas conhecidas (Dados-13.G). É a alavanca maior, e continua com o usuário.
2. Medir por que as linhas densas ainda omitem texto no A2. Alguns candidatos: letra muito apertada, ou o
   polígono cortando parte da letra (20 px de altura).

## 6. Limites

* **Só 62 linhas, 4 páginas e uma semente do R1.** A diferença de 6,5 pontos é cerca de 210 caracteres.
* **Os polígonos foram ajustados à mão pelo usuário** (origem "ajustada"). Um detector automático daria
  polígonos diferentes.
* **A2 usa perspectiva bilinear;** outro filtro ou uma folga acima e abaixo do polígono não foram testados.
* **O A2 não foi aplicado ao BRESSAY nem ao GNHK:** eles já vêm recortados pelos datasets.
