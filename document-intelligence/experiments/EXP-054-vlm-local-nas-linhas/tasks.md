# Tarefas: EXP-054 — Modelo visão-linguagem local lendo as linhas

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios: `sample_items`, `scaled_size`, `clean` e H1–H3
  nos limites.
- [x] T002 Amostras (`sample.py`) e leitura do R1 (`read_r1.py`), com a conferência do autor.
- [x] T003 VLM local nas 662 linhas (`vlm_lines.py`), com a espera de RAM, o cache, o pico de memória e o
  servidor encerrado no fim.
- [x] T004 Decisão (`decide.py`), com `resultados.json` só com números.
- [x] T005 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-054(document-inteligence) …`.
