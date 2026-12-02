# Plano: EXP-050 — Medida em 512 px com a letra de outras pessoas

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-01 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `evaluate.py` do EXP-031P, pelo invólucro `run.py` do EXP-044 (ele escala cada linha para 48 px de altura e
    lê com margem de 640 px);
  * o modelo `modelos\exp-048\R1.pt`;
  * os conjuntos `trabalho\exp-031p\medida\{bressay,gnhk,autor}.json`;
  * os números originais: C0 do `EXP-031P/resultados.json` e R1 do `EXP-048/resultados.json`.
* **Tamanho da página de cada linha** (só o cabeçalho da imagem é lido):
  * BRESSAY: a página `bressay/data/pages/{página}/{página}.png` no `bressay.zip`; as linhas estão na mesma escala
    da página (largura da linha ≈ largura da página, conferido);
  * GNHK: a foto de trabalho `dataset/processed/exp-007/gnhk/{foto}.jpg` (2.048 px), de onde as linhas foram
    recortadas;
  * autor: `dataset/processed/anotacao/imagens/{página}.jpg` (512 px).
* **Pastas:** `D:\Leitorum-DI\trabalho\exp-050\n512\` e `...\n384\`, cada uma com `medida\` e `resultados.json`.
  Espaço estimado: dezenas de MB.

## Etapas

### 1. Preparo (`harness/prepare.py`)

Para cada nível (512, 384) e conjunto:
* fator = min(1, alvo / lado maior da página da linha);
* fator < 1: a linha é reduzida com filtro Lanczos para (round(largura × fator), round(altura × fator)), mínimo de
  1 px, e gravada em PNG em `n{alvo}\medida\{conjunto}\`;
* fator = 1: a entrada aponta para a imagem original, sem regravar;
* o texto de referência é copiado sem mudança.

`preparo.json` (só números): por nível e conjunto, número de linhas, fração reduzida e altura mediana antes e
depois.

### 2. Avaliação (`harness/run.py`)

Invólucro que roda o `evaluate.py` com `WORK = trabalho\exp-050\n{alvo}` e `MODELS = modelos\exp-048`:

| Nível | Comando |
| :--- | :--- |
| 512 | `run.py evaluate --nivel 512 --conds C0,R1` |
| 384 | `run.py evaluate --nivel 384 --conds C0,R1` |

Quatro avaliações, uma por vez, com espera de RAM (~20 min cada).

### 3. Decisão (`harness/decide.py`)

Lê os dois `resultados.json` e os números originais. Calcula a piora por conjunto e leitor e aplica H1–H3. Grava
`resultados.json` do experimento: originais, níveis, pioras, tamanhos do preparo e hipóteses.

### 4. Testes (`tests/test_exp050.py`, dados fictícios)

* fator: redução só quando a página passa do alvo, nunca ampliação;
* tamanho da linha reduzida e mínimo de 1 px;
* linha com fator 1 aponta para a imagem original;
* H1–H3 nos limites (4,9 contra 5,0 e 16,9 contra 17,0 pontos).

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| Filtro diferente do usado para gerar as fotos do autor | registrar como limite; Lanczos é o filtro comum de exportação |
| Página do BRESSAY já menor que 512 px | fica igual; a fração reduzida vai no relatório |
| Memória ocupada por jogos | o `evaluate.py` já espera 1,5 GB livres |
