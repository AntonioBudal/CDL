# Tarefas: EXP-060 — Mais português em domínio público para o modelo de língua do site

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar spec, plano e tarefas como linha de base, antes de rodar.
- [ ] T002 Testes primeiro, com dados fictícios:
  * a seleção de páginas novas (fora do L1, com domínio público);
  * a regra de escolha do candidato (orçamento de memória, desempate pelo mais barato);
  * H1–H3 nos limites.
- [ ] T003 `corpus_pt.py`, `run.py` e `decide.py` até os testes passarem.
- [ ] T004 Download do PTNOVO (com a autorização da §5 da spec).
- [ ] T005 PTPD2, podas, memória, tamanho e carga de cada caso, num processo novo.
- [ ] T006 Validação: grade para o Dβ e cada D2-*k*; escolha do candidato.
- [ ] T007 Teste: G0, Dp, C e D2 sem poda; decisão e `resultados.json`.
- [ ] T008 Fechamento:
  * `report.md`;
  * atualizar `CLAUDE.md` e os docs 08 e 10;
  * commit e merge.
