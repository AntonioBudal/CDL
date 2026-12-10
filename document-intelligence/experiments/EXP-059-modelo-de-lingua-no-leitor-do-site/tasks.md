# Tarefas: EXP-059 — Modelo de língua em domínio público sobre o leitor do site

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Commitar o levantamento técnico (`docs/replanejamento-0.13/11-estado-tecnico-2026-12-10.md`) e este
  experimento como linha de base, antes de rodar.
- [x] T002 Testes que falham primeiro, com dados fictícios: `rec_input` copiado, `is_public_domain`, `prune`,
  `choose_k` e H1–H3 nos limites.
- [x] T003 `sets.py`, `prune`, `is_public_domain`, `choose_k` e `decide.py` até os testes passarem.
- [x] T004 Validação em inglês: fotos do GNHK treino fora da G1, 500 linhas, lista gravada.
- [x] T005 Probabilidades do leitor do site (ONNX, ambiente `ft`) nos cinco conjuntos, com as duas conferências.
- [x] T006 Corpus ENPD e categorias do L1 (`corpus_pd.py`), com o filtro de domínio público e de contaminação.
- [x] T007 Modelos PTPD e ENPD, podas *k* ∈ {2, 3, 5}, memória num processo novo e tamanho em disco.
- [x] T008 Validação: grade α × β para D e W; escolha do *k*.
- [x] T009 Teste: G0, D, Dp e W; decisão (`decide.py`) com `resultados.json` só com números.
- [x] T010 Fechamento:
  * `report.md` com H1–H4 e a decisão;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-059(document-inteligence) …`.
