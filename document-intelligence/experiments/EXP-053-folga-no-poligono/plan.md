# Plano: EXP-053 — Folga acima e abaixo do polígono endireitado

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-05 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-052: `geometry.py` (`order_quad`, `rect_size`), `clean_author` do `prepare.py` e `measures` do
    `decide.py`;
  * do EXP-051: a leitura (`read` do `read.py`), `attribute` e `distance` (`decompose.py`), a lista das 20
    linhas densas;
  * o modelo `D:\Leitorum-DI\modelos\exp-048\R1.pt`;
  * a anotação `dataset/raw/anotacao/{p10,p11,p14,p15}.json` e as páginas
    `dataset/processed/anotacao/imagens/{página}.jpg`, só para leitura.
* **Ambientes:** recortes e leitura no ambiente `ft` do EXP-014; a decisão roda no ambiente do subprojeto.

## Etapas

### 1. Recortes (`harness/prepare.py`, ambiente `ft`)

* `expand_quad(quad, p)`, função pura em `harness/geometry.py`: com os pontos em ordem, o lado esquerdo vai de
  `tl − p·(bl − tl)` a `bl + p·(bl − tl)`, e o direito do mesmo jeito.
* O endireitamento é o mesmo do A2 (`getPerspectiveTransform`, bilinear, borda replicada), com o tamanho dado
  por `rect_size` do polígono estendido.
* Os recortes vão para `trabalho\exp-053\{P0,P15,P30,P50}\autor.json` e as imagens em PNG.
* **Conferência:** o P0 é comparado, pixel a pixel, com `trabalho\exp-052\A2`.
* **Tinta na borda do P0:** Otsu por recorte; colunas com pixel escuro na 1ª ou na última linha ÷ largura.
* `preparo.json` (só números): altura de cada recorte e tinta na borda, por linha.

### 2. Leitura (`harness/read.py`, ambiente `ft`)

C0 e R1 nos quatro recortes, pela leitura do EXP-051. As leituras ficam em `trabalho\exp-053\leituras.json`, e
a saída imprime só o CER. São oito leituras de 62 linhas.

### 3. Decisão (`harness/decide.py`, ambiente do subprojeto)

* Usa `measures` do EXP-052 por leitor e recorte.
* Confere o P0: 58,93 % (C0) e 51,27 % (R1).
* Aplica H1–H3 e a escolha da folga, e grava `resultados.json` só com números.

### 4. Testes (`tests/test_exp053.py`, dados fictícios)

* `expand_quad`:
  * retângulo reto com p = 0,5 dobra a altura;
  * quadrilátero inclinado mantém a inclinação dos lados;
  * p = 0 devolve o mesmo polígono.
* `decide`:
  * H1–H3 nos limites (2,9 contra 3,0; 5,9 contra 6,0; 40,0 contra 39,9);
  * escolha da menor folga a até 1 ponto do melhor;
  * sem H1, o recorte fica P0.

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| Escolher a folga pelo acaso de 62 linhas | regra fixada antes: menor folga a até 1 ponto do melhor e limiar de 3 pontos |
| A folga traz de volta a tinta das linhas vizinhas | é o que o P30 e o P50 medem; a curva mostra o ponto em que piora |
| Página cortada perto da borda | borda replicada, como no A2 |
