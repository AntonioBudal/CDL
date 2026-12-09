# Plano: EXP-058 — Modelo de língua que não estraga o inglês

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-09 · **Status:** `DONE` (2026-12-09, [relatório](./report.md))

## Contexto técnico

* **Reaproveitado sem alteração (importado do EXP-057):**
  * `lm.py` (`CharLM`), `beam.py` (`greedy`, `prefix_beam`);
  * de `corpus.py`: `clean_text`, `needles`, `contaminated`, `_get`;
  * de `run.py`: `norm`, `accent_errors`, `peak_gb`, `frames_of`, `measure`;
  * as probabilidades podadas e o `characters.json` em `D:\Leitorum-DI\trabalho\exp-057\probs\`;
  * o modelo `L2.lm.pkl` e o texto `L2.jsonl` do EXP-057.
* **Ambiente:** só o do subprojeto (Python puro, stdlib). O leitor não roda: nada no ambiente `ft`.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-058\`, com `corpus\`, `validacao.json`, `teste.json` e
  `teste-medidas.json`.

## Etapas

### 1. Corpus EN (`harness/corpus_en.py`)

* `en.wikipedia.org`, com os mesmos parâmetros do `fetch` do EXP-057 (`generator=random`, `grnlimit=20`,
  `prop=extracts|revisions`, `explaintext`, `exintro`), 3 s entre requisições, retomável em `corpus\EN.jsonl`,
  até 5 milhões de caracteres.
* Se a API recusar dez vezes seguidas, o corpus para onde estiver e o relatório registra o tamanho.

### 2. Modelos de língua (`harness/run.py construir`)

* **EN:** `CharLM(6, alfabeto do leitor)` sobre o `EN.jsonl` sem as páginas contaminadas.
* **M:** o mesmo, sobre o L2 do EXP-057 (sem as mesmas páginas contaminadas) mais o EN.
* Cada um grava `corpus\{EN,M}.lm.pkl` e `corpus\{EN,M}.lm.json`, com páginas, caracteres, n-gramas e pico de
  memória. O P usa o `L2.lm.pkl` do EXP-057 como está.

### 3. Busca com pontuação (`harness/scored.py`)

* `prefix_beam_scored(frames, lm, alpha, beta, width)`: a mesma busca do EXP-057, devolvendo a leitura **e** a
  pontuação final (`log P_ctc + α · log P_lm + β · tamanho`).
* `select(frames, lms, alpha, beta, width)`: decodifica com cada modelo e devolve a leitura de maior pontuação e
  o nome do modelo escolhido.

### 4. Validação (`run.py validar`)

* A grade α × β da spec, feixe 8, para P (L2) e M, nas 500 linhas de validação; e o G, para conferir o
  EXP-057.
* Grava `validacao.json` com a grade, a melhor combinação de cada modelo e se ela ficou na borda.

### 5. Teste (`run.py testar`)

* G, P, E, M e S nos três conjuntos, cada um uma vez, com as combinações da validação (E e S com as do P).
* Grava as leituras no D: (`teste.json`), as medidas (`teste-medidas.json`), o tempo por linha e, no S, a
  língua escolhida por linha.
* Confere que o G repete o EXP-057 (BRESSAY 23,15 %, GNHK 14,59 %, autor 51,27 %).

### 6. Decisão (`harness/decide.py`)

* H1–H3 para S e M, e a decisão pela regra da spec.
* As descrições: P contra o L2 do EXP-057, E no GNHK e a fração de linhas por língua no S.
* Grava `resultados.json` só com números.

### 7. Testes (`tests/test_exp058.py`, dados fictícios)

* `prefix_beam_scored` devolve a mesma leitura que o `prefix_beam` do EXP-057, e uma pontuação que confere com
  a conta feita à mão num caso pequeno.
* `select` fica com o modelo que prefere a leitura certa num caso em que os dois modelos discordam.
* A escolha da grade: menor CER; empate fica com o menor α, depois o menor β; a marca de borda.
* `decide`: H1–H3 nos limites; os dois candidatos passando; nenhum passando.

## Riscos

* **Limite de taxa da API:** o EXP-057 já passou pelo HTTP 429 e terminou com lotes de 20 e 3 s entre
  requisições; o mesmo método vale aqui.
* **Memória do M:** o dobro de texto do L2 (pico de 0,37 GB). Se passar de 3 GB, a ordem do M cai para 5,
  registrado no relatório.
* **Tempo do S:** duas decodificações por linha, ~0,06 s por linha; o teste inteiro leva minutos.
