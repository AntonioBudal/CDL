# Tarefas: EXP-058 — Modelo de língua que não estraga o inglês

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios: `prefix_beam_scored`, `select`, a escolha da grade e
  H1–H3 nos limites.
- [x] T002 `scored.py` e a escolha da grade até os testes passarem.
- [x] T003 Corpus EN (`corpus_en.py`): download retomável, com a lista de páginas, revisão e hash.
- [x] T004 Modelos EN e M (`run.py construir`), com o filtro de contaminação e o pico de memória.
- [x] T005 Validação (`run.py validar`): grade α × β para P e M, e a conferência do G.
- [x] T006 Teste (`run.py testar`) uma vez por condição, e decisão (`decide.py`) com `resultados.json` só com
  números.
- [x] T007 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-058(document-inteligence) …`.
