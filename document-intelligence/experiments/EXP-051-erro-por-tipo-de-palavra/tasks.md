# Tarefas: EXP-051 — De onde vem o erro do autor: palavras curtas, números e símbolos

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios:
  * classe de palavra;
  * repartição de trocas, omissões e inserções, com a soma igual à distância;
  * mistura trocada;
  * H1–H4 nos limites.
- [x] T002 Leitura do R1 no autor e no BRESSAY (`read.py`), com a conferência do CER (57,75 % e 23,15 %).
- [x] T003 Repartição e hipóteses (`decompose.py`), com `resultados.json` só com números.
- [x] T004 Fechamento:
  * `report.md` com H1–H4 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-051(document-inteligence) …`.
