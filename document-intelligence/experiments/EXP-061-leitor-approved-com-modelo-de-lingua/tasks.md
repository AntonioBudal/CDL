# Tarefas: EXP-061 — Leitor treinado só com dados `APPROVED`, com o modelo de língua do site

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar spec, plano e tarefas como linha de base, antes de rodar.
- [ ] T002 Testes primeiro, com dados fictícios:
  * a média das sementes;
  * a escolha de α e β na BRESSAY val;
  * H1–H3 nos limites, incluindo uma semente que falha sozinha.
- [ ] T003 `export.py`, `probs.py`, `run.py` e `decide.py` até os testes passarem.
- [ ] T004 Exportar as duas sementes para ONNX, com a diferença máxima e o SHA-256.
- [ ] T005 Probabilidades de cada semente nos cinco conjuntos, com a conferência do guloso.
- [ ] T006 Validação e escolha de α e β.
- [ ] T007 Teste e decisão (`resultados.json`).
- [ ] T008 Fechamento:
  * `report.md`;
  * `CLAUDE.md` e os docs 08 e 10;
  * commit e merge.
