# Plano: EXP-057 — Modelo de língua de caracteres na decodificação

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-08 · **Status:** `DONE` (2026-12-08, [relatório](./report.md))

## Contexto técnico

* **Reaproveitado sem alteração:**
  * leitor e carga do R1: `load`, `freeze_batchnorm`, `tensors` do EXP-014/EXP-031P (ambiente `ft`);
  * `norm`, `align` (com erro nos acentos) e `word_distance` do `evaluate.py` do EXP-031P;
  * as medidas do autor do EXP-052 (`measures`, com as 20 densas do EXP-051).
* **Ambientes:**
  * o modelo de língua e a busca em feixe são **Python puro** (`harness/lm.py`, `harness/beam.py`), testados no
    ambiente do subprojeto, sem dependência nova;
  * as probabilidades do R1 saem no ambiente `ft`;
  * o download do corpus usa só a stdlib.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-057\`, com `corpus\`, `probs\`, `validacao.json`, `teste.json`.

## Etapas

### 1. Corpus (`harness/corpus.py`)

* L1: `pt.wikisource.org`, `generator=random` no espaço 0, texto por `action=parse` sem marcação (como o
  EXP-031P). L2: `pt.wikipedia.org`, `generator=random` no espaço 0 com `prop=extracts&explaintext`, sem as
  linhas de título de seção.
* Uma requisição por segundo, `User-Agent` genérico, retomável (`paginas.jsonl` por corpus, com título, id de
  revisão, SHA-256 e tamanho). Para em 5 milhões de caracteres.
* `clean_text(text)`: NFC, espaços colapsados, linhas com menos de 20 caracteres fora.
* Filtro de contaminação: tira as páginas que contêm alguma linha de medida inteira (≥ 20 caracteres).

### 2. Modelo de língua (`harness/lm.py`)

* `CharLM(order, alphabet)`: contagens de n-gramas até a ordem 6, com o início de texto marcado.
* `logprob(context, char)`: Witten-Bell interpolado, descendo até a distribuição uniforme sobre o alfabeto do
  leitor (o piso). Soma 1 sobre o alfabeto em qualquer contexto.
* Guardado em `corpus\L1.lm.pkl` e `corpus\L2.lm.pkl` (contagens), com o pico de memória da contagem.

### 3. Probabilidades do R1 (`harness/probs.py`, ambiente `ft`)

* Para cada conjunto (validação 500, BRESSAY 2.000, GNHK 1.918, autor 62), na ordem e nos lotes do
  `measure`, guarda por linha e coluna as letras que somam 99,9 % (no máximo 10) e a probabilidade do branco,
  em `probs\{conjunto}.json`.
* Confere a decodificação gulosa dessas colunas contra a do `decode` original, linha por linha, e o CER do
  autor contra os 51,27 % do EXP-052.

### 4. Busca em feixe (`harness/beam.py`)

* `greedy(frames)`: o guloso sobre as colunas podadas.
* `prefix_beam(frames, lm, alpha, beta, width)`: CTC por prefixos (probabilidades com e sem branco no fim), em
  log, com o modelo de língua aplicado a cada letra nova e `β` por letra.
* Sem modelo de língua (`lm=None`) é a condição **F**.

### 5. Validação e teste (`harness/run.py`)

* `run.py validar`: a grade α × β com feixe 8 para L1 e L2, e o F, nas 500 linhas de validação. Grava
  `validacao.json` e a escolha (menor CER; empate fica com o menor α).
* `run.py testar`: G, F, o corpus vencedor e o outro corpus, cada um com a sua melhor combinação da validação,
  nos três conjuntos de teste. Grava `teste.json` com as leituras (D:) e o tempo por linha.

### 6. Decisão (`harness/decide.py`)

CER, WER e acentos por condição e conjunto; medidas do EXP-052 no autor; H1–H3 e a decisão pela regra da spec.
Grava `resultados.json` só com números.

### 7. Testes (`tests/test_exp057.py`, dados fictícios)

* `clean_text`: NFC, espaços, linhas curtas.
* `CharLM`: probabilidades somam 1 sobre o alfabeto, com contexto visto e não visto; um n-grama frequente tem
  mais probabilidade.
* `greedy`: colapsa repetições e brancos.
* `prefix_beam`:
  * sem modelo de língua e com uma coluna dominante por vez, devolve o mesmo que o guloso;
  * soma os caminhos: um caso em que o guloso erra e o feixe acerta, porque dois caminhos com branco somam mais;
  * com um modelo de língua que prefere uma palavra, a escolha muda entre duas leituras quase empatadas.
* `decide`: H1–H3 nos limites.

## Riscos

* **Velocidade:** Python puro com feixe 8 e até 10 letras por coluna. Se passar de 1 s por linha na validação,
  o feixe cai para 5 (registrado no relatório).
* **Memória do modelo de língua:** contagens de ordem 6 sobre 5 milhões de caracteres. Se o pico passar de
  3 GB, a ordem cai para 5.
* **Ortografia antiga no Wikisource:** pode puxar grafias como "pharmacia". É uma das razões de medir L2.
