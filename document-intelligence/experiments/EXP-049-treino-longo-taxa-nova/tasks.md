# Tarefas: EXP-049 — Treino mais longo com a taxa nova

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios:
  * cópia dos pesos só nos passos múltiplos de 392, com o nome certo;
  * conferência do passo 392 contra o R1 (dentro e fora de 0,3 ponto);
  * média por condição, diferença entre sementes, H1–H3 e a escolha do menor número de passos.
- [x] T002 Preparo: dois ciclos `experimento` com os itens do run-0011 e cópia da lista do G1.
- [x] T003 Treino da semente 1234 e avaliação da conferência (passo 392); parar se não repetir o R1.
- [x] T004 Avaliação das cópias da semente 1234; treino e avaliação da semente 4321, um por vez, retomável, com
  espera de RAM.
- [x] T005 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * `resultados.json` só com números;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-049(document-inteligence) …`.
