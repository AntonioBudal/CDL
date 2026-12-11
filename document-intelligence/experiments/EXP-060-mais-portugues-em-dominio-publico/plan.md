# Plano: EXP-060 — Mais português em domínio público para o modelo de língua do site

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-10 · **Status:** `DONE` (2026-12-10, [relatório](./report.md))

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-059:
    * as probabilidades e os conjuntos (`D:\Leitorum-DI\trabalho\exp-059\probs\`);
    * o PTPD (as 291 páginas do L1) e o ENPD (`corpus\ENPD.jsonl` e `modelos\ENPD*.lm.pkl`);
    * de `run.py`: `decode_rows`, `memory_child`, `_needles`;
    * `lmtools.prune` e `choose_k`;
    * de `corpus_pd.py`: `Client`, `is_public_domain`, `license_categories` e `parent`;
  * o `lm.py` do motor (`caderno-leitura-0.1/motor/leitorum_motor/lm.py`), só para medir a carga do `.lm.gz` e
    exportar, sem alterar.
* **Ambiente:** o do subprojeto, em Python puro. Não há leitura de imagem.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-060\`.

## Etapas

### 1. Download (`harness/corpus_pt.py`)

O `fetch_en` do EXP-059 é generalizado para o português: `pt.wikisource.org`, `generator=random` no espaço 0,
pulando os títulos do L1. Grava `corpus\PTNOVO.jsonl` e a contagem, retomável, até 5 M de caracteres.

### 2. Modelos (`harness/run.py construir`)

* PTPD2 é o texto do PTPD mais o PTNOVO, sem contaminação.
* Conta o PTPD2 (ordem 6) e as podas *k* = 2 e 3, para o PTPD2 e para o ENPD.
* **Memória e carga** (`run.py memoria`), num processo novo para cada caso:
  * Dp/Dβ (PTPD + ENPD, *k* = 1);
  * D2-*k* (PTPD2 + ENPD), *k* ∈ {1, 2, 3}.

  Para cada caso: MB a mais, tamanho do `.lm.gz` e tempo do `lm.load` do motor.

### 3. Validação (`harness/run.py validar`)

* Grade α {0,3; 0,5; 0,8} × β {2; 3; 4; 5} para o Dβ e cada D2-*k*. Os pontos já medidos no EXP-059 (β 2 e 3,
  sem poda) são relidos do `validacao.json` dele.
* Escolha do candidato pela regra da spec, só entre os que cabem em 300 MB.

### 4. Teste e decisão (`harness/run.py testar`, `harness/decide.py`)

* Decodifica G0, Dp, o candidato C e o D2 sem poda (descrição) nos três conjuntos de teste.
* `decide.py` aplica H1–H3 e grava `resultados.json`, só com números.

### 5. Fechamento

* `report.md` com H1–H4, a decisão e os desvios.
* Atualizar `CLAUDE.md`, o doc 10 (linha E3.1o) e o doc 08.
* Commit `EXP-060(document-inteligence) …` e merge na main. Push só com aprovação.
* Se a decisão for trocar os modelos, a feature do Leitorum é proposta à parte.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Pouco domínio público entre as páginas aleatórias do português | Para em 5 M de caracteres ou se a API recusar; o relatório diz quanto veio. Com menos de 1 M novo, o D2 roda assim mesmo e o relatório marca a limitação. |
| A melhor grade de novo na borda (β 5) | Registrado; a grade não é estendida depois de ver o teste. |
| A carga de um PTPD2 maior pesa no tempo da página | Entra no H3 (carga ≤ Dp + 1 s). |
