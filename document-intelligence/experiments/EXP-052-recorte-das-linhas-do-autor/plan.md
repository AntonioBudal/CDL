# Plano: EXP-052 — Recorte das linhas do autor: caixa reta ou polígono endireitado

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-04 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do `evaluate.py` do EXP-031P: `norm`, `align`, `word_distance`, `load`, `decode`, `tensors`,
    `freeze_batchnorm`, `wait_ram`;
  * do `decompose.py` do EXP-051: `attribute` (para a parte de omissões);
  * o modelo `D:\Leitorum-DI\modelos\exp-048\R1.pt`;
  * a anotação `dataset/raw/anotacao/{p10,p11,p14,p15}.json` e as páginas
    `dataset/processed/anotacao/imagens/{página}.jpg`, só para leitura;
  * a lista das 20 linhas densas, do `resultados.json` do EXP-051.
* **Ambientes:**
  * recortes e leitura no ambiente `ft` do EXP-014 (cv2, numpy, torch);
  * decisão no ambiente do subprojeto, sem numpy;
  * as funções puras (ordem dos pontos, tamanho do retângulo, área) ficam em `geometry.py`, testável nos
    dois ambientes.

## Etapas

### 1. Recortes (`harness/prepare.py`, ambiente `ft`)

Para cada linha, em ordem de leitura:
* **A0:** o recorte do EXP-031P, refeito (retângulo reto, tons de cinza).
* **A1:** o mesmo retângulo, com uma máscara do polígono. Fora dela, o pixel vira a mediana da página.
* **A2:**
  * `order_quad` põe os pontos na ordem: em cima à esquerda, em cima à direita, embaixo à direita, embaixo à
    esquerda;
  * `rect_size` dá o tamanho do retângulo;
  * `cv2.getPerspectiveTransform` e `warpPerspective` (bilinear, borda replicada) endireitam o polígono.
* **Tinta fora do polígono**, no A0: Otsu por recorte, pixels escuros fora da máscara ÷ pixels escuros.

Grava `trabalho\exp-052\{A0,A1,A2}\autor.json` com os itens `{id, image, text}` e `preparo.json` só com
números: por linha, a fração do polígono, a tinta fora, a altura de cada recorte e a inclinação do lado de cima.

### 2. Leitura (`harness/read.py`, ambiente `ft`)

Para C0 e R1, e para A0, A1 e A2: a mesma leitura do `measure` do EXP-031P (ordem por largura, lotes de 16,
margem de 640). Grava as leituras em `trabalho\exp-052\leituras.json` e imprime só o CER. Seis leituras de 62
linhas, poucos minutos.

### 3. Decisão (`harness/decide.py`, ambiente do subprojeto)

* Por leitor e recorte:
  * CER e WER totais;
  * CER nas 20 densas e nas 42 outras;
  * parte do erro que é omissão.
* Conferência do A0: 65,82 % (C0) e 57,75 % (R1).
* H1–H3 e a decisão.
* Grava `resultados.json` só com números.

### 4. Testes (`tests/test_exp052.py`, dados fictícios)

* `order_quad`:
  * quadrilátero inclinado e em qualquer ordem de entrada;
  * resultado em sentido horário, começando em cima à esquerda.
* `rect_size`: lados de comprimentos diferentes.
* `fill_ratio`: retângulo reto dá 1; losango dá 0,5.
* `decide`: H1–H3 nos limites (4,9 contra 5,0; 9,9 contra 10,0; 40,0 contra 39,9) e a escolha entre A2 e A1.

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| Polígono com pontos fora de ordem | `order_quad` por ângulo em volta do centro; testado |
| Endireitar com perspectiva deforma a letra | é o mesmo que o pipeline faria; A1 serve de comparação sem deformação |
| A0 refeito difere do recorte do EXP-031P | a conferência exata do CER barra |
| Escolher o melhor de dois recortes infla o ganho | regra fixada antes: A2 primeiro, A1 só se o A2 falhar |
