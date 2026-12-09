# Tarefas: EXP-057 — Modelo de língua de caracteres na decodificação

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios: `clean_text`, `CharLM`, `greedy`, `prefix_beam` e
  H1–H3 nos limites.
- [x] T002 Modelo de língua e busca em feixe em Python puro (`lm.py`, `beam.py`) até os testes passarem.
- [x] T003 Corpus L1 e L2 (`corpus.py`): download retomável, limpeza, filtro de contaminação, lista de páginas
  com revisão e hash.
- [x] T004 Probabilidades do R1 (`probs.py`, ambiente `ft`) nos quatro conjuntos, com a conferência do guloso e
  do autor (51,27 %).
- [x] T005 Validação (`run.py validar`): grade α × β para L1 e L2, e o F; escolha do corpus e da combinação.
- [x] T006 Teste (`run.py testar`) uma vez com a escolha, e decisão (`decide.py`) com `resultados.json` só com
  números.
- [x] T007 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-057(document-inteligence) …`.
