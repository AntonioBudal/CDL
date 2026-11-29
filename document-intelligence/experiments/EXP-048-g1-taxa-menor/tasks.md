# Tarefas: EXP-048 — G1 com taxa menor

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com números fictícios:
  * lista dos treinos novos (nome, taxa, semente);
  * média por condição e diferença entre sementes;
  * H1–H4 e a regra de decisão, nos casos de adotar e de manter a taxa.
- [x] T002 Preparo: três ciclos `experimento` com os itens do run-0011 e cópia da lista do G1.
- [x] T003 Treino e avaliação de G1-s4321, R1 e R1-s4321, um por vez, retomável, com espera de RAM.
- [x] T004 Fechamento:
  * `report.md` com H1–H4 e a decisão;
  * `resultados.json` só com números;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-048(document-inteligence) …`.
