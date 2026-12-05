# Tarefas: EXP-055 — Linhas em português geradas pelo Emuru

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios: `sentences`, `pick_styles`, `degrade`, `gates` e
  `decide` nos limites.
- [x] T002 Ambiente `emuru` no D:, cópia do modelo com `MODEL.json` e leitura do código remoto
  (`fetch_model.py`). **Só depois da permissão de download.**
- [x] T003 Frases e estilos (`texts.py`, `styles.py`).
- [x] T004 Piloto: 40 linhas, leitura do C0, P1–P3 e N (`generate.py --only-pilot`, `pilot.py`). Se falhar,
  pular para T008.
- [ ] ~~T005~~ (não executada: P3 reprovado) Geração das N linhas, degradação do E1 e do F1 e
  filtro do E1 (`generate.py`, `render.py`).
- [ ] ~~T006~~ (não executada) Listas, ciclos no catálogo, treino do E1 e do F1, medida e leitura
  do autor (`prepare.py`, `run.py`).
- [ ] ~~T007~~ (não executada) Decisão (`decide.py`) e, se a margem pedir, a semente 4321 nas duas condições.
- [x] T008 Fechamento:
  * `report.md` com o piloto, H1–H3 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-055(document-inteligence) …`.
