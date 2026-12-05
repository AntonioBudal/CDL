# Tarefas: EXP-052 — Recorte das linhas do autor: caixa reta ou polígono endireitado

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios: `order_quad`, `rect_size`, `fill_ratio` e H1–H3
  nos limites com a escolha entre A2 e A1.
- [x] T002 Recortes A0, A1 e A2 e a tinta fora do polígono (`prepare.py`).
- [x] T003 Leitura com C0 e R1 nos três recortes (`read.py`), com a conferência do A0.
- [x] T004 Decisão (`decide.py`), com `resultados.json` só com números.
- [x] T005 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-052(document-inteligence) …`.
