# Tarefas: EXP-066 — Leitor com todos os dados aprovados

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar spec, plano e tarefas como linha de base, antes de rodar.
- [x] T002 Testes primeiro, com dados fictícios:
  * a lista tem as cotas da spec (BFL inteira, BRESSAY inteiro, GNHK nos 12,5 %, sem a GNHK val 500);
  * a conferência para num choque com qualquer congelado ou página do desenvolvimento;
  * a parada antecipada e a escolha da passada (empate fica com a menor);
  * a decodificação L usa a escolha da língua do motor e só redecodifica as linhas em português;
  * H1–H4 e o portão A nos limites, incluindo uma semente que falha sozinha;
  * `resultados.json` sem campos de texto.
- [x] T003 `preparar.py`, `passadas.py`, `decodificar.py`, `analisar.py` e `decide.py` até os testes passarem.
- [x] T004 Lista, conferência dos congelados e ciclos `produto`.
- [x] T005 Semente 1234 por passadas, com exportação e validação no fim de cada uma; escolha da passada.
- [x] T006 Semente 4321 até a passada escolhida.
- [x] T007 Probabilidades de teste e do desenvolvimento; validação do B2 e da L.
- [x] T008 Teste, memória e tempo da L.
- [x] T009 Análise do erro no desenvolvimento.
- [x] T010 Decisão (`resultados.json`).
- [x] T011 Fechamento:
  * `report.md`;
  * `CLAUDE.md`, doc 10 e roadmap 12;
  * commit e merge.
