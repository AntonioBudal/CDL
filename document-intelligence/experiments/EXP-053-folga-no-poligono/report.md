# EXP-053 — Relatório: folga acima e abaixo do polígono endireitado

* **Data:** 2026-12-05 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só números, sem texto nem imagem)
* **Dados:** recortes e leituras em `D:\Leitorum-DI\trabalho\exp-053\`, fora do Git. Sem treino, sem modelo
  novo. A anotação e as páginas do autor não mudaram.

## 1. Resumo

1. **A folga não devolve o texto das linhas densas.** O melhor caso (15 % de cada lado) baixa o CER da receita
   R1 só **0,9 ponto** (51,3 % → 50,4 %), e as linhas densas **pioram** (61,1 % → 62,3 %).
2. **Folga maior traz a tinta das vizinhas de volta:** com 30 %, o R1 vai a 55,2 %; com 50 %, a 63,9 %.
3. **O polígono corta letras, mas sobretudo nas linhas que não são densas.** A tinta encosta na borda em 37 %
   das colunas dessas linhas, contra 17 % nas densas. Nelas, a folga de 15 % ajuda (42,3 % → 39,6 %).
4. **As omissões não vinham do corte:** com a folga de 15 %, a omissão sobe de 51 % para 53 % do erro.
5. **Decisão pela regra da spec (H1–H3 refutadas): o A2 sem folga continua sendo a medida do autor.** As linhas
   densas são lidas como letra difícil, e a alavanca volta a ser a decisão de dados.

## 2. Resultados

62 linhas do autor, mesmo texto de referência. As densas são as 20 linhas listadas no EXP-051. A folga estende
os lados do polígono, para cima e para baixo, numa fração da própria altura, antes de endireitar.

| Leitor | Folga de cada lado | Altura (mediana) | CER | WER | CER densas (20) | CER outras (42) | Omissões no erro |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 | 0 (A2) | 20 px | 58,9 % | 96,0 % | 68,1 % | 50,6 % | 60,3 % |
| C0 | 15 % | 26 px | 56,7 % | 93,1 % | 67,7 % | 46,8 % | 56,3 % |
| C0 | 30 % | 32 px | 65,5 % | 97,4 % | 73,8 % | 58,1 % | 67,0 % |
| C0 | 50 % | 40 px | 75,5 % | 98,4 % | 78,9 % | 72,5 % | 79,2 % |
| **R1** | **0 (A2)** | 20 px | **51,3 %** | 89,8 % | **61,1 %** | 42,3 % | 50,8 % |
| R1 | 15 % | 26 px | 50,4 % | 90,5 % | 62,3 % | 39,6 % | 52,8 % |
| R1 | 30 % | 32 px | 55,2 % | 93,4 % | 65,5 % | 45,8 % | 56,2 % |
| R1 | 50 % | 40 px | 63,9 % | 98,4 % | 71,9 % | 56,5 % | 65,4 % |

**Conferência:** o recorte sem folga é igual, pixel a pixel, ao A2 do EXP-052 nas 62 linhas. Ele dá exatamente
58,93 % (C0) e 51,27 % (R1).

**Tinta na borda do A2** (colunas com pixel escuro na 1ª ou na última linha ÷ largura; mediana): todas 28 %,
densas 17 %, outras 37 %.

**Custo:** oito leituras de 62 linhas, em CPU.

## 3. Hipóteses

Todas com o R1. O melhor recorte com folga foi o de 15 %.

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| **H1** | a folga devolve texto | o melhor de 15, 30 e 50 % baixa o CER ≥ 3 pontos | **refutada**: −0,9 |
| **H2** | o ganho está nas linhas densas | nesse recorte, as densas caem ≥ 6 pontos | **refutada**: +1,2 (pioram) |
| **H3** | as omissões vinham do corte | nesse recorte, a omissão fica abaixo de 40 % | **refutada**: 52,8 % |

Pela regra de decisão (H1 refutada), **o A2 sem folga continua sendo a medida do autor.**

## 4. O que isso quer dizer

* **O polígono anotado é um bom recorte.** Ele corta um pouco da letra nas linhas comuns, e 15 % de folga
  recuperam cerca de 3 pontos nelas. Mas no total o ganho fica abaixo de 1 ponto, e mais folga traz de volta o
  ruído das linhas vizinhas que o EXP-052 tinha tirado.
* **As linhas densas não são um problema de recorte.** Elas encostam menos na borda que as outras, e nenhuma
  folga as ajuda. Com o EXP-051 (o erro não está em palavras curtas, números ou mistura) e o EXP-052 (o
  recorte reto pesava 11 pontos nelas, já tirados), o que resta nessas 20 linhas é a letra e a página.
* **A medida do autor está estável:** recorte A2, R1 51,3 %, C0 58,9 %. O que separa o autor do BRESSAY
  (28,1 pontos) é a letra, e o caminho para ela são dados.

## 5. Decisão

**A medida do autor segue com o recorte A2, sem folga.** Nenhuma receita muda.

**Próximo passo:** a decisão de dados do EXP-047, que continua com o usuário: CLUL/FLY, autores da BFL e do
BRESSAY, ou coleta de páginas de caderno com pessoas conhecidas (Dados-13.G). As medições sem treino que
estavam abertas sobre o autor (tamanho, tipo de palavra, recorte, folga) estão fechadas.

## 6. Limites

* **Só 62 linhas, 4 páginas e uma semente do R1.** A diferença de 0,9 ponto é cerca de 30 caracteres, dentro do
  ruído.
* **A folga é simétrica,** a mesma em cima e embaixo. Uma folga só para as hastes de cima ou só para as pernas
  de baixo não foi testada.
* **A tinta na borda usa o limiar de Otsu** por recorte. Ruído do papel pode contar como tinta.
