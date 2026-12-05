# EXP-053 — Folga acima e abaixo do polígono endireitado

* **Criado em:** 2026-12-05
* **Status:** `DONE` (aprovado por delegação do usuário em 2026-12-05: "Pode continuar", depois do
  próximo passo 2 do EXP-052; concluído em 2026-12-05, [report](./report.md))
* **Origem:** próximo passo 2 do [EXP-052](../EXP-052-recorte-das-linhas-do-autor/report.md), §5
* **Depende de:** EXP-052 (recorte A2 e geometria), EXP-051 (lista das 20 linhas densas), EXP-048 (R1) ·
  **Decide:** se o recorte da medida do autor ganha uma folga acima e abaixo do polígono

---

## 1. Pergunta

Com o polígono endireitado (A2), a receita R1 erra 51,3 % nas 62 linhas do autor e 61,1 % nas 20 densas.
Metade do erro ainda é texto omitido.

O A2 tem 20 px de altura na mediana, contra 33 px do retângulo reto. Se o polígono anotado for mais fino que a
letra, ele corta hastes e pernas (b, d, l, p, q, g), e o leitor perde letras inteiras.

**Uma folga acima e abaixo do polígono devolve o texto omitido?**

## 2. Condições

Sem treino. Mesmas 62 linhas, mesmo texto de referência, mesma página de 512 px. Os lados esquerdo e direito do
polígono são estendidos para cima e para baixo, cada um por uma fração **p** da própria altura. Depois o
polígono é endireitado como no A2.

| Recorte | Folga de cada lado | Altura final |
| :--- | ---: | ---: |
| **P0** | 0 (o A2 do EXP-052) | 1,0 × |
| **P15** | 15 % | 1,3 × |
| **P30** | 30 % | 1,6 × |
| **P50** | 50 % | 2,0 × |

* Fora da página, a borda é replicada, como no A2.
* **Os leitores:** C0 e R1.
* **P0 serve de conferência:** tem de repetir o A2 pixel a pixel, com 58,93 % (C0) e 51,27 % (R1).

Também é medida, sem hipótese, a **tinta na borda** do P0: a fração das colunas do recorte com pixel escuro na
primeira ou na última linha (limiar de Otsu por recorte). Tinta na borda indica letra cortada pelo polígono.

## 3. Onde se mede

* CER e WER das 62 linhas;
* CER nas 20 densas e nas 42 outras;
* a parte do erro que é omissão.

## 4. Hipóteses

Todas com o R1, comparando com o P0.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | a folga devolve texto | o melhor de P15, P30 e P50 baixa o CER das 62 linhas ≥ 3 pontos |
| **H2** | o ganho está nas linhas densas | nesse mesmo recorte, o CER das densas cai ≥ 6 pontos |
| **H3** | as omissões vinham do corte | nesse mesmo recorte, a omissão fica abaixo de 40 % do erro |

**Regra de decisão** (fixada antes, para não escolher a folga pelo acaso de 62 linhas):
* **H1 confirmada:** a medida do autor passa a usar a **menor** folga cujo CER fica a até 1 ponto do melhor.
  Os números do A2 ficam no histórico.
* **H1 refutada:** o A2 sem folga continua sendo a medida. As linhas densas são lidas como letra difícil, e a
  alavanca volta a ser a decisão de dados.

## 5. Regras

* Nenhum treino, nenhum dado novo, nenhum ciclo no catálogo.
* A anotação e as páginas do autor não mudam. Os recortes e as leituras ficam só em
  `D:\Leitorum-DI\trabalho\exp-053\`.
* No Git, no relatório e no chat vão só números. Nenhuma imagem, recorte ou transcrição do autor.
* A folga é genérica, a mesma para qualquer polígono. Não é ajuste à letra do autor.
* Tudo local, em CPU, com espera de RAM livre.
