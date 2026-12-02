# Tarefas: EXP-050 — Medida em 512 px com a letra de outras pessoas

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios:
  * fator de redução sem ampliação, tamanho final e mínimo de 1 px;
  * linha com fator 1 aponta para a imagem original;
  * H1–H3 nos limites.
- [x] T002 Preparo dos níveis 512 e 384 (linhas reduzidas em `D:\Leitorum-DI\trabalho\exp-050\`, `preparo.json`).
- [x] T003 Avaliação de C0 e R1 nos dois níveis, uma por vez, com espera de RAM.
- [x] T004 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * `resultados.json` só com números;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-050(document-inteligence) …`.
