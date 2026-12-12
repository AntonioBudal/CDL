# Tarefas: EXP-062 — Descoberta e viabilidade de coleta de manuscrito moderno sem transcrição

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar spec, plano e tarefas como linha de base, antes de rodar.
- [x] T002 Congelar as validações (`splits/validacao-v1.json` e o teste do hash).
- [ ] T003 Testes primeiro, com dados fictícios:
  * a classificação de licença (item × coleção, a tabela do §3);
  * o mínimo seguro de pessoas;
  * os filtros da triagem;
  * a estimativa com *bootstrap*;
  * G1–G3 nos limites.
- [ ] T004 `levantar.py`, `limite.py`, `amostrar.py`, `triar.py` e `decide.py` até os testes passarem.
- [x] T005 Levantamento nos canais e registro das fontes no catálogo.
- [x] T006 Limite de impresso, amostra (≤ 2 GB) e triagem.
- [x] T007 Estimativas, portão e `resultados.json`.
- [x] T008 Fechamento:
  * `report.md`, com a tabela de fontes;
  * apagar as amostras `PENDING_REVIEW`;
  * `CLAUDE.md` e os docs 08 e 10;
  * commit e merge.
