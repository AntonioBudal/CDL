# Tarefas: EXP-065 — Onde o B1 erra, e o texto do BRESSAY no modelo de língua

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar spec, plano e tarefas como linha de base, antes de rodar.
- [ ] T002 Testes primeiro, com dados fictícios:
  * o desenvolvimento exclui a val 500 e para em página de treino;
  * a regra de contaminação tira a linha de treino que contém uma linha de medida;
  * os tetos por classe (maiúscula, acentos, pontuação, espaços) e a repartição por operação;
  * H1–H4 nos limites, incluindo uma semente que falha sozinha;
  * `resultados.json` sem campos de texto.
- [ ] T003 `conjuntos.py`, `probs_dev.py`, `construir.py`, `decodificar.py`, `analisar.py` e `decide.py` até os
  testes passarem.
- [ ] T004 Desenvolvimento e probabilidades dele (B1, duas sementes).
- [ ] T005 Modelos de língua K1 e K2, podas e memória.
- [ ] T006 Validação (α × β × k) e teste de D* e K*.
- [ ] T007 Análise do erro no desenvolvimento.
- [ ] T008 Decisão (`resultados.json`).
- [ ] T009 Fechamento:
  * `report.md`;
  * `CLAUDE.md`, doc 10 e roadmap 12;
  * commit e merge.
