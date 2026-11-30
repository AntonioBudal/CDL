# Plano: EXP-049 — Treino mais longo com a taxa nova

**Spec:** [spec.md](./spec.md) · **Data:** 2026-11-29 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `train.py` e `evaluate.py` do EXP-031P, pelo invólucro `run.py` do EXP-044;
  * a lista `trabalho\exp-045\listas\G1.json` e os itens do ciclo run-0011;
  * os resultados do R1 (`EXP-048/resultados.json`);
  * as medidas de `trabalho\exp-031p\medida\`, copiadas.
* **Pastas:** `D:\Leitorum-DI\trabalho\exp-049\` e `D:\Leitorum-DI\modelos\exp-049\`.

## Etapas

### 1. Preparo (`harness/prepare.py`)

Dois ciclos `experimento` no catálogo (T-s1234 e T-s4321), com os itens exatos do run-0011, a receita (1.568
passos, taxa 2,5e-5, semente) e o commit. Cópia da lista do G1 com o nome de cada treino. `preparo.json` com os
ciclos.

### 2. Treino com cópias (`harness/run.py train`)

O `train.py` do EXP-031P grava o ponto de retomada (modelo, otimizador e passo) a cada `--ckpt-every` passos.
O invólucro do EXP-049 roda o treino com `--steps 1568 --ckpt-every 49` e envolve o `torch.save` só no próprio
processo: quando o ponto de retomada gravado está num passo múltiplo de 392, salva também os pesos como
`T-s1234-784.pt` e assim por diante. O `train.py` não muda. 49 divide 392, então toda cópia cai num ponto de
retomada, e um treino interrompido perde no máximo 49 passos.

| Treino | Comando |
| :--- | :--- |
| T-s1234 | `run.py train --cond T-s1234 --steps 1568 --lr 2.5e-5 --ckpt-every 49` |
| T-s4321 | `run.py train --cond T-s4321 --steps 1568 --lr 2.5e-5 --seed 4321 --ckpt-every 49` |

Um treino por vez, com espera de RAM.

### 3. Avaliação (`harness/run.py evaluate`)

Cópias avaliadas: `T-s1234-392` (conferência), `T-s1234-784`, `-1176`, `-1568` e as três da semente 4321. A
conferência é avaliada primeiro. Se não repetir o R1 a menos de 0,3 ponto, o experimento para.

### 4. Decisão (`harness/decide.py`)

Função pura: médias por condição, diferença entre sementes, H1–H3 e a regra de decisão da spec. O mesmo código
gera o `resultados.json`, com a perda de treino de cada cópia.

## Orçamento

| Item | Custo estimado |
| :--- | :--- |
| Treino | ~4 h por semente (2 treinos, ~8 h) |
| Avaliação | ~15 min por cópia (7 cópias, ~1 h 45 min) |
| Espaço no D: | ~170 MB de modelos e ~20 MB de ponto de retomada |

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| O modelo decora a lista (como o D4) | é o que T3 e T4 medem; perda de treino registrada |
| A cópia do passo 392 não repete o R1 | conferência antes de tudo; se falhar, o experimento para |
| Treino longo disputa memória com os jogos do usuário | espera de RAM, retomada a cada 49 passos |
| Diferenças dentro do ruído | duas sementes por condição; diferença entre sementes no relatório |
