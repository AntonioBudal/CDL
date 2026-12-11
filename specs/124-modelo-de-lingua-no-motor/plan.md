# Implementation Plan: Digitalizar Caderno — Modelo de Língua na Leitura

**Branch**: `124-modelo-de-lingua-no-motor` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

## Summary

* **No motor:**
  * um módulo novo, `leitorum_motor/lm.py`, em Python puro: carregar o formato `leitorum-lm/1`, calcular a
    probabilidade de Witten-Bell, fazer a busca em feixe com pontuação e a escolha por linha;
  * uma função `prune_columns`, que poda as colunas da saída do ONNX como no EXP-059;
  * o `PagePipeline._read` passa a usar o feixe quando o bloco `language_model` existe.
* **No `document-intelligence/`:** um script de exportação gera os dois arquivos e a procedência a partir dos
  modelos do EXP-059. Uma conferência local compara o motor com o experimento (SC-001).
* **No backend:** o mínimo da trava de memória é ajustado depois da medida (SC-004).

O frontend, a API e o banco não mudam.

---

## Technical Context

* **Language/Version:** Python 3.13 (motor e backend).
* **Primary Dependencies:** nenhuma nova. O motor já tem NumPy; `gzip` e `hashlib` são da biblioteca padrão.
* **Storage:** arquivos em `motor/models/`. Nada no banco.
* **Testing:**
  * Python puro com dados fictícios: alfabeto de 4 letras e colunas inventadas. Esses testes rodam no `pytest`
    do backend, importando o módulo do motor pelo caminho, como o `fake_motor.py`.
  * O teste do motor real (`test_digitize_motor_smoke.py`) ganha uma leitura com o bloco ligado.
* **Target Platform:** Windows 11 local, a máquina de referência de 8 GB.
* **Constraints:**
  * o motor é um processo por página, então os modelos são carregados a cada página (~1,2 s);
  * o pico de memória sobe ~290 MB.

## Constitution Check

| Princípio | Situação |
| :--- | :--- |
| Proteção do acervo | OK: só dados fictícios e páginas sintéticas; nenhum texto lido em log; banco em `tmp_path`. |
| Banco ativo | Não tocado; sem migração. |
| Licenças | Leitor Apache-2.0 (sem mudança); texto dos modelos só em domínio público, com procedência por página. |
| Escopo do `document-intelligence/` | O subprojeto só ganha o script de exportação e a conferência; o motor muda por esta feature, com aprovação. |
| 1 feature = 1 commit | Commit único `feature — modelo de língua na digitalização`, depois das suítes. |

## Design

### Formato `leitorum-lm/1` (`*.lm.gz`)

```
leitorum-lm/1	order=6	alphabet=18710
<n-grama>	<contagem>
...
```

* O n-grama pode começar com o marcador de início `\x02`. Tabulação e quebra de linha não aparecem nos
  n-gramas, porque o alfabeto do leitor não as tem; a exportação confere isso.
* Ao carregar, o motor recalcula `stats` (total e tipos por contexto) a partir das contagens. A conta é a mesma
  do `CharLM` do EXP-057, e o resultado é igual ao dos modelos do experimento.
* O alfabeto do leitor (18.710 símbolos, da metadata do ONNX) tem de ter o tamanho do cabeçalho. Se não tiver,
  a carga levanta `IntegrityError`.

### `config.json`

```json
"language_model": {
  "models": [
    {"key": "PT", "file": "models/ptpd.lm.gz", "sha256": "…", "name": "PTPD (Wikisource PT)",
     "license": "domínio público", "license_status": "VERIFIED"},
    {"key": "EN", "file": "models/enpd.lm.gz", "sha256": "…", "name": "ENPD (Wikisource EN)",
     "license": "domínio público", "license_status": "VERIFIED"}
  ],
  "alpha": 0.5, "beta": 3.0, "width": 8
}
```

* A ordem dos modelos importa. Num empate de pontuação, fica o primeiro (o português), como no EXP-058.

### Decodificação de uma linha

1. `probs = onnx(...)`, e `text_g, conf = ctc_greedy(probs)`, que dá a confiança de hoje (FR-005).
2. As colunas são podadas como no EXP-059: o branco mais as letras que somam 99,9 %, no máximo 10.
3. `select(frames, models, alpha, beta, width)` devolve o texto. É cópia do `scored.py` do EXP-058 e do
   `beam.py` do EXP-057.

### Exportação e conferência (`document-intelligence/`)

* `experiments/EXP-059-…/harness/exportar.py` lê `PTPD.lm.pkl` e `ENPD.lm.pkl` no D:. Ele grava:
  * os dois `.lm.gz` e a procedência, só com título, revisão e marcas de licença;
  * os SHA-256, para o `config.json`.
* `experiments/EXP-059-…/harness/paridade.py`, no ambiente `ft`, importa o `lm.py` do motor e decodifica as
  probabilidades do BRESSAY teste. O resultado é comparado com `teste.json` (Dp), e na saída vão só contagens.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Carregar a cada página pesa no tempo | Medido no SC-003. Se passar de 5 s, entra um cache de `stats` no próprio arquivo (formato `/2`), medido antes. |
| A trava da 088 fica apertada | É medida de novo; o valor novo e o pico vão ao quickstart. |
| A paridade falha por ponto flutuante | A busca é a mesma, em Python puro, com as mesmas contas. Qualquer diferença é investigada antes do commit, sem relaxar o critério. |
| Repositório com 5,4 MB a mais | Texto em domínio público. A decisão fica com o usuário (Clarifications da spec). |
