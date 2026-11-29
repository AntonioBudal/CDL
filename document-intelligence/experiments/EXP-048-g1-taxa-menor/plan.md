# Plano: EXP-048 — G1 com taxa menor

**Spec:** [spec.md](./spec.md) · **Data:** 2026-11-29 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `train.py` e `evaluate.py` do EXP-031P, pelo invólucro `run.py` do EXP-044 (`--lr` e `--seed` passam direto
    ao treino);
  * a lista `trabalho\exp-045\listas\G1.json` e os itens do ciclo run-0011;
  * o resultado do G1 com a semente 1234 (`EXP-045/resultados.json`), da mesma régua e do mesmo código;
  * as medidas de `trabalho\exp-031p\medida\`, copiadas.
* **Pastas:** `D:\Leitorum-DI\trabalho\exp-048\` e `D:\Leitorum-DI\modelos\exp-048\`.

## Etapas

### 1. Preparo (`harness/prepare.py`)

Para cada treino novo (G1-s4321, R1, R1-s4321):

1. Abrir um ciclo `experimento` no catálogo com os itens exatos do run-0011, a receita (taxa, semente) e o commit.
2. Copiar a lista do G1 com o nome da condição.
3. Gravar `preparo.json` com os ciclos.

### 2. Treino e avaliação (`harness/run.py`)

| Condição | Comando |
| :--- | :--- |
| G1-s4321 | `run.py train --cond G1-s4321 --seed 4321` |
| R1 | `run.py train --cond R1 --lr 2.5e-5` |
| R1-s4321 | `run.py train --cond R1-s4321 --lr 2.5e-5 --seed 4321` |

Um treino por vez, com espera de RAM, e avaliação logo depois (`run.py evaluate --conds …`).

### 3. Decisão (`harness/decide.py`)

Uma função pura recebe as medidas das quatro execuções, calcula as médias por condição e a diferença entre
sementes e aplica H1–H4 e a regra de decisão da spec. O mesmo código gera o `resultados.json`.

## Orçamento

| Item | Custo estimado |
| :--- | :--- |
| Treino | ~1 h 30 min por condição (3 treinos, ~4 h 30 min) |
| Avaliação | ~15 min por condição (~45 min) |
| Espaço no D: | ~70 MB de modelos |

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| Diferenças dentro do ruído entre sementes | duas sementes por condição; diferença entre sementes no relatório |
| A taxa menor aprende menos português (BRESSAY sobe) | é o que o H4 mede |
| Memória disputada com os jogos do usuário | espera de RAM livre e treino retomável por checkpoint |
