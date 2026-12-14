# Tarefas: EXP-064 — Leitor do produto treinado com a BFL e o BRESSAY

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar spec, plano e tarefas como linha de base, antes de rodar.
- [x] T002 Testes primeiro, com dados fictícios:
  * a ingestão recusa página fora de `training.txt` e para num id ou SHA-256 congelado;
  * a lista do B1 tem todas as pessoas e só itens `APPROVED`;
  * H1–H4 nos limites, incluindo uma semente que falha sozinha, e a escolha do candidato.
- [x] T003 `ingerir_bressay.py`, `preparar.py`, `run.py`, `decodificar.py` e `decide.py` até os testes passarem.
- [x] T004 Ingerir o BRESSAY treino no catálogo e abrir os quatro ciclos `produto`.
- [x] T005 Treinar R1p e B1, duas sementes cada; conferir o R1p contra o R1.
- [x] T006 Exportar para ONNX e gravar as probabilidades nos cinco conjuntos.
- [x] T007 Validação (α, β) e teste.
- [x] T008 Decisão (`resultados.json`).
- [x] T009 Fechamento:
  * `report.md`;
  * `CLAUDE.md` e os docs 08 e 10;
  * commit e merge.
