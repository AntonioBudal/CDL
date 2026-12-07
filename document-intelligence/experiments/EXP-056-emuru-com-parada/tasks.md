# Tarefas: EXP-056 — Emuru com a parada corrigida

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios: `pick_long_styles`, `token_cap`, `pilot_split` e
  `attempts`.
- [x] T002 Estilos longos e frases (`prepare_inputs.py`).
- [x] T003 Piloto: 80 frases, leitura do C0, P1–P3 e N (`gen.py --only-pilot`, `pilot.py`). Se falhar, pular
  para T007.
- [x] T004 Geração das N frases, filtro, degradação do E1 e do F1 (`gen.py`, `c0_read`, `render` do EXP-055).
- [x] T005 Listas, ciclos no catálogo, treino do E1 e do F1, medida e autor A2 (`prepare` e `run` do EXP-055).
- [x] T006 Decisão (`decide` do EXP-055) e, se a margem pedir, a semente 4321.
- [x] T007 Fechamento:
  * `report.md`;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-056(document-inteligence) …`.
