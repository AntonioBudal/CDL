# Tarefas: EXP-047 — LdoD na receita

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios:
  * extração do identificador interno da transcrição a partir da página da testemunha;
  * regra de documento elegível (páginas da transcrição = fac-símiles);
  * filtro de datilografado por limite de CER;
  * tamanho das listas L1 e L2 (inclusive com LdoD abaixo de 3 mil).
- [x] T002 Coleta do LdoD: lista de documentos manuscritos, transcrição autoral marcada, fac-símiles e manifesto;
  contagens por motivo de exclusão.
- [x] T003 Detecção e leitura com o motor; filtro de datilografado calibrado na amostra do EXP-046 e conferido
  em miniaturas.
- [x] T004 Alinhamento, ingestão em `ldod-uc` e conferência a olho de 50 linhas (H3).
- [x] T005 Listas L1 e L2 como ciclos `experimento`; treino e avaliação, um por vez, retomável, com espera de RAM;
  repetição com a semente 4321 se a spec pedir.
- [x] T006 Fechamento:
  * `report.md` com H1–H3 e a decisão;
  * `resultados.json` só com números;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-047(document-inteligence) …`.
