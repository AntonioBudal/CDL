# Plano: EXP-054 — Modelo visão-linguagem local lendo as linhas

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-05 · **Status:** `DONE` (2026-12-08, [relatório](./report.md))

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `vlm_server.py` do EXP-027, que confere os SHA-256 do `MODEL.json` e sobe o `llama-server` em 127.0.0.1;
  * `available_mb` do `vlm_reference.py` do EXP-027;
  * a leitura do R1 (`read` do `read.py` do EXP-051);
  * as medidas do EXP-052 (`measures`, com a lista das 20 densas do EXP-051).
* **Ambientes:**
  * a amostra, o cliente do VLM e a decisão rodam no ambiente do subprojeto (stdlib e PIL);
  * a leitura do R1 roda no ambiente `ft` do EXP-014.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-054\`, com `medida\`, `leituras_r1.json`, `vlm.json` e
  `custo.json`.

## Etapas

### 1. Amostras (`harness/sample.py`)

* `sample_items(items, n, seed)`: sorteio fixo com `random.Random(seed)`, mantendo a ordem original.
* Grava `medida\{autor,bressay,gnhk}.json`:
  * autor: as 62 linhas do A2 do EXP-052;
  * BRESSAY e GNHK: 300 linhas cada, sorteadas da medida do EXP-031P com a semente `exp-054`.

### 2. R1 (`harness/read_r1.py`, ambiente `ft`)

Lê os três conjuntos com o R1, grava `leituras_r1.json` e imprime só o CER.

### 3. VLM (`harness/vlm_lines.py`)

* **Servidor:** o `vlm_server.py` do EXP-027, em segundo plano, porta 8080, 4 threads, contexto 4096. Só sobe
  com ≥ 4,5 GB livres.
* **Cliente, para cada linha ainda fora do cache:**
  * espera ≥ 1,5 GB livres;
  * `line_image(path)` faz a altura de 96 px e o limite de 1.600 px e devolve PNG em base64;
  * pede ao `/v1/chat/completions` com o prompt fixo, temperatura 0 e no máximo 128 tokens;
  * `clean(text)` faz a limpeza da spec;
  * grava o texto e o tempo da linha em `vlm.json`.
* **No fim,** o pico de memória do processo `llama-server` (`PeakWorkingSet64`) vai para `custo.json`, e o
  servidor é encerrado.

### 4. Decisão (`harness/decide.py`)

* `measures` do EXP-052 para o R1 e o VLM em cada conjunto;
* a conferência do autor no R1 (51,27 %);
* o tempo mediano por linha;
* H1–H3 e a decisão.

Grava `resultados.json` só com números.

### 5. Testes (`tests/test_exp054.py`, dados fictícios)

* `sample_items`: determinística, sem repetir e na ordem original.
* `scaled_size`: linha de 20 px vai a 96 px de altura; o lado maior fica limitado a 1.600 px.
* `clean`:
  * aspas, crases e blocos de código em volta são tirados;
  * quebras de linha viram espaço;
  * texto comum não muda.
* `decide`:
  * H1–H3 nos limites (9,9 contra 10,0 pontos; empate no BRESSAY conta como H2; 15 s e 5 GB exatos
    confirmam H3);
  * a decisão.

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| Pouca RAM livre (jogos do usuário) | servidor só com ≥ 4,5 GB livres; cada linha espera ≥ 1,5 GB; retomável |
| O VLM comenta em vez de transcrever | prompt fixo e limpeza fixa; o erro conta como erro, sem filtrar à mão |
| Linhas muito pequenas para o codificador de imagem | altura fixa de 96 px, decidida antes de medir; registrada como limite |
| Leitura longa | ~660 linhas; tempo medido e registrado; servidor encerrado no fim |
