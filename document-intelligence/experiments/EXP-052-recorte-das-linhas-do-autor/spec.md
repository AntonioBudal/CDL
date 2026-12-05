# EXP-052 — Recorte das linhas do autor: caixa reta ou polígono endireitado

* **Criado em:** 2026-12-04
* **Status:** `DONE` (aprovado por delegação do usuário em 2026-12-04: "Pode continuar", depois da
  oferta de medir as caixas densas sem olhar; concluído em 2026-12-05, [report](./report.md))
* **Origem:** próximo passo 1 do [EXP-051](../EXP-051-erro-por-tipo-de-palavra/report.md), §5
* **Depende de:** EXP-031P (recorte das 62 linhas e avaliação), EXP-048 (modelo R1), EXP-051 (lista das 20
  linhas densas) · **Decide:** como recortar as linhas do autor na medida daqui em diante

---

## 1. Pergunta

No EXP-051, 20 das 62 linhas do autor (as mais densas) concentraram 60 % do erro, quase tudo omissão. As
caixas delas são mais altas (40,5 px contra 28,5 px).

O recorte do EXP-031P é o **retângulo reto** em volta do polígono de cada linha. Os polígonos têm 4 pontos e
são inclinados. Medido para esta spec (só números):

| Linhas | Polígono ÷ retângulo reto (mediana) | Mínimo | Altura do retângulo | Largura |
| :--- | ---: | ---: | ---: | ---: |
| 20 densas | **0,48** | 0,38 | 40,5 px | 349 px |
| 42 outras | 0,69 | 0,43 | 28,5 px | 409 px |

Nas linhas densas, mais da metade do recorte fica fora do polígono, onde pode haver tinta das linhas vizinhas.
Escalado a 48 px de altura, o texto da linha fica pequeno.

**Recortar pelo polígono, em vez do retângulo reto, muda a leitura do autor?**

## 2. Condições

Sem treino. Mesmo texto de referência (1ª passada, sem marcas), mesmas 62 linhas, mesma página de 512 px.

| Recorte | O que é |
| :--- | :--- |
| **A0** | o atual: retângulo reto em volta do polígono (EXP-031P) |
| **A1** | o mesmo retângulo, com tudo o que está fora do polígono pintado da cor de fundo da página |
| **A2** | o polígono endireitado: os 4 pontos levados a um retângulo pela transformação de perspectiva |

* No A2, a largura é a do maior lado de cima ou de baixo e a altura, a do maior lado esquerdo ou direito.
* **A cor de fundo do A1** é a mediana da página em tons de cinza.
* **Os leitores:** C0 (sem ajuste) e R1 (receita).
* **A0 serve de conferência:** tem de repetir 65,82 % (C0) e 57,75 % (R1).

Também é medida, sem hipótese, a **tinta fora do polígono**: a fração dos pixels escuros do recorte A0 que fica
fora do polígono (limiar de Otsu por recorte).

## 3. Onde se mede

CER e WER das 62 linhas, e o CER separado nas 20 linhas densas e nas 42 outras (a lista do EXP-051). Também a
parte do erro que é omissão (repartição do EXP-051).

## 4. Hipóteses

Todas com o R1, comparando A2 com A0.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o recorte pesa na medida do autor | CER das 62 linhas cai ≥ 5 pontos |
| **H2** | o peso está nas linhas densas | CER das 20 densas cai ≥ 10 pontos |
| **H3** | as omissões vinham do recorte | a parte do erro que é omissão fica abaixo de 40 % (era 56 %) |

**Regra de decisão:**
* **H1 confirmada:** o recorte A2 passa a ser o da medida do autor. Os números antigos ficam no histórico com
  a marca "A0", e os novos são comparados só entre si.
* **H1 refutada, mas o A1 cai ≥ 5 pontos:** o A1 passa a ser o recorte da medida.
* **Os dois caem menos de 5 pontos:** o recorte não explica as linhas densas. A medida fica como está, e as
  linhas densas são lidas como letra difícil.

## 5. Regras

* Nenhum treino, nenhum dado novo, nenhum ciclo no catálogo. A anotação e as imagens do autor não mudam: os
  recortes novos são cópias em `D:\Leitorum-DI\trabalho\exp-052\`.
* As leituras do leitor (texto) ficam só em `D:\Leitorum-DI\trabalho\exp-052\`. No Git, no relatório e no chat
  vão só números.
* Nenhuma imagem, recorte ou transcrição do autor vai para o Git, para relatórios ou para o chat.
* O recorte é genérico, o mesmo para qualquer página com polígono: não é ajuste à letra do autor.
* Tudo local, em CPU, com espera de RAM livre.
