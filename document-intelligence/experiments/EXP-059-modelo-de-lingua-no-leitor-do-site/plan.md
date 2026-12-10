# Plano: EXP-059 — Modelo de língua em domínio público sobre o leitor do site

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-10 · **Status:** `DONE` (2026-12-10, [relatório](./report.md))

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-057: `lm.py` (`CharLM`), `corpus.py` (`_get`, `clean_text`, `needles`, `contaminated`), de `run.py`
    `peak_gb`, `frames_of`, `norm`, `measure`, `_cer`, `_support`; o `prune` de colunas do `probs.py` (99,9 % da
    massa, no máximo 10 letras);
  * do EXP-058: `scored.py` (`prefix_beam_scored`, `select`) e `decide.choose`;
  * do EXP-031P: os conjuntos de medida e o `evaluate.py` (normalização e CER);
  * o corpus L1 (`D:\Leitorum-DI\trabalho\exp-057\corpus\L1.jsonl`), os L2 e EN (só para o W).
* **Leitor:** `PP-OCRv6_rec_small.onnx` do ambiente do motor, lido só para leitura, com o SHA-256 conferido contra o
  `config.json` (`6f3272…`). O preparo da linha (`rec_input`: 48 px, proporção mantida, [−1, 1], margem de
  640 px) é **copiado** do `pipeline.py` do motor, com um teste que confere a cópia.
* **Ambientes:**
  * probabilidades no ambiente `ft` do EXP-014 (tem `onnxruntime` 1.31 e OpenCV);
  * modelos de língua, decodificação e download no ambiente do subprojeto (Python puro).
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-059\`, com `probs\`, `corpus\`, `modelos\`, `validacao.json`,
  `teste.json` e `teste-medidas.json`.

## Etapas

### 1. Conjuntos (`harness/sets.py`)

* BRESSAY validação: o sorteio do EXP-057 (500, semente `exp-057`).
* **GNHK validação:**
  * as fotos do GNHK treino que **não** aparecem na lista G1 (`D:\Leitorum-DI\trabalho\exp-045\listas\G1.json`);
  * 500 linhas sorteadas (semente `exp-059`), lidas do catálogo;
  * a lista das fotos fica gravada em `validacao-gnhk.json`, só com ids e hashes.
* Teste: BRESSAY 2.000 e GNHK 1.918 do EXP-031P, autor A2.

### 2. Probabilidades do leitor do site (`harness/probs.py`, ambiente `ft`)

* `rec_input` copiado do motor. Uma sessão do ONNX em CPU, uma linha por vez, como no motor.
* Softmax, se a saída ainda não estiver em probabilidade. Poda das colunas como no EXP-057.
* Grava `probs\{conjunto}.json` e `characters.json`.
* Confere:
  * o guloso das colunas podadas é igual ao guloso da saída inteira, linha por linha;
  * o CER guloso contra o C0 anterior (29,9 % / 15,1 % / 58,9 %), com folga de 0,5 ponto.

### 3. Corpus em domínio público (`harness/corpus_pd.py`)

* **ENPD:**
  * `en.wikisource.org`, `generator=random` no espaço 0;
  * `prop=extracts|revisions|categories`, com `explaintext` e `cllimit=max`;
  * 20 páginas por requisição, 3 s entre requisições, retomável;
  * guarda só as páginas com categoria de domínio público (`is_public_domain(categories)`), até 5 milhões de
    caracteres.
* **Categorias do L1:** `prop=categories` para os 614 títulos (50 por requisição), gravadas ao lado do
  `L1.jsonl`. O **PTPD** é o L1 com o mesmo filtro.
* Contaminação contra todos os conjuntos de medida e de validação.

### 4. Modelos de língua (`harness/run.py construir`)

* PTPD e ENPD, ordem 6, sem poda, gravados com o pico de memória da contagem.
* `prune(model, k)`: tira os n-gramas de ordem ≥ 2 com contagem < *k* e reconta os totais (`stats`) de cada
  contexto. *k* ∈ {2, 3, 5}.
* Para cada *k*, num **processo novo**:
  * memória antes e depois de carregar os dois modelos (`WorkingSetSize`);
  * tamanho do arquivo.

### 5. Validação (`run.py validar`)

* A grade α × β com o D (PTPD + ENPD, escolha por linha, sem poda) nas duas validações, pelo CER médio.
* Com o α e o β vencedores, a poda *k* ∈ {2, 3, 5}: fica o maior *k* que perde ≤ 0,3 ponto.
* A mesma grade para o W (L2 + EN do EXP-058).
* Retomável pelo `validacao.json`.

### 6. Teste (`run.py testar`)

* G0, D, Dp e W nos três conjuntos, uma vez cada.
* Tempo por linha e tempo por página estimado (30 linhas).
* Fração de linhas que a escolha manda para o inglês.

### 7. Decisão (`harness/decide.py`)

* H1–H3 e a decisão pela regra da spec; H4 e as descrições.
* `resultados.json` só com números.

### 8. Testes (`tests/test_exp059.py`, dados fictícios)

* `rec_input` copiado devolve o mesmo tensor que o do motor numa imagem fictícia (o teste lê o motor só se ele
  existir; senão é pulado).
* `is_public_domain`: reconhece "PD-old", "Public domain", "Domínio público" e recusa "CC-BY-SA-4.0", lista
  vazia e categorias sem relação.
* `prune`:
  * as probabilidades continuam somando 1 em contexto visto e não visto;
  * os n-gramas raros saem;
  * os unigramas ficam.
* `choose_k`: maior *k* dentro da perda de 0,3 ponto; sem nenhum dentro, fica *k* = 1.
* `decide`: H1–H3 nos limites e os três desfechos.

## Riscos

* **Pouco texto em domínio público no Wikisource em inglês:**
  * muitas páginas aleatórias são índices sem texto (no Wikisource em português, 68 %);
  * o filtro de categorias corta mais;
  * se o download parar abaixo de 5 milhões de caracteres, o relatório registra o tamanho;
  * o EXP-057 mostrou que o domínio público perde pouco no português (0,5 ponto).
* **Categorias na obra, não na página:** no Wikisource, a licença às vezes fica na página da obra e não na
  subpágina. Se o filtro deixar quase nada, ele passa a olhar também a página-mãe (uma requisição a mais por
  lote), registrado como desvio.
* **α e β do leitor do site:** o C0 é mais incerto que o R1, então o melhor α pode mudar. Por isso a grade é
  refeita, não herdada.
* **O ganho pode ser menor que no R1:** um leitor que erra mais deixa leituras piores no feixe. É o que o H1
  mede.
