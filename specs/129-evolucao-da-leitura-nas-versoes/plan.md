# Implementation Plan: Atualização das versões e evolução da leitura de manuscritos

**Spec**: [spec.md](spec.md) · **Data**: 2026-12-14 · **Status**: aprovado (2026-12-14)

## Contexto técnico

* **Frontend** (`caderno-leitura-0.1/frontend/`): Vue 3, TypeScript e testes `node --test`. O teste
  `tests/feature-114-versoes.test.mjs` lê o `VERSION` e o `versionHistory.ts`.
* **Versão:** `caderno-leitura-0.1/VERSION` é a fonte única, embutida no build (`__APP_VERSION__`);
  `package.json` acompanha.
* **Conteúdo:** os relatórios em `document-intelligence/experiments/*/report.md` e o resumo no
  `document-intelligence/CLAUDE.md`. Só números do BRESSAY e do GNHK.
* **Sem backend, sem banco, sem migração.**

## Etapas

1. **Dados (`src/data/readingHistory.ts`):**
   * tipo `ReadingEntry`: `version`, `title`, `started?`, `closed?`, `status` (`closed`, `in_progress` ou
     `planned`), `highlights`, `steps?`;
   * as nove fases. Na 0.6, os passos são:
     * licenças da BFL e do BRESSAY, entregue;
     * leitor B1 com 9,2 % no BRESSAY, entregue;
     * análise do erro e texto do BRESSAY no modelo de língua (EXP-065), a fazer;
     * treino com todo o BRESSAY (EXP-066), a fazer;
     * meta de 5 % e troca do leitor no site, a fazer.
2. **Patches (`src/data/versionHistory.ts`):** campo `patches` no tipo, e a 0.12.1 no cartão 0.12.
3. **Tela (`src/views/VersionsView.vue`):**
   * no cartão do roadmap, a lista "Atualizações depois do fecho";
   * depois da linha do tempo das versões, um `<section>` "Leitura de manuscritos" com o mesmo cartão e o mesmo
     `period()`;
   * um parágrafo curto que explica a numeração (as fases do motor de leitura, separadas das versões do app);
   * situação "Planejado" e borda tracejada para as fases planejadas.
4. **Versão:**
   * `VERSION` e `package.json` em 0.12.1, com o `package-lock.json` se tiver o campo;
   * `CHANGELOG.md`: a seção `[Não lançado]` vira `[0.12.1] - 2026-12-14`, com a 129;
   * `docs/releases/v0.12.1.md` e o índice;
   * HANDOFF §1.
5. **Testes:**
   * `tests/feature-129-leitura.test.mjs` (FR-005);
   * ajuste do teste 114: o roadmap fechado aceita o último *patch* como a versão atual.
6. **Conferência:** `npm run build`, `npm test` completo e `pytest` do backend (suítes completas); a tela vista em
   360 px e em computador, no navegador do app com o servidor de desenvolvimento.
7. **Fechamento:**
   * commit `feature — evolução da leitura de manuscritos e versão 0.12.1 na tela de versões`, com o merge
     fast-forward na `main`;
   * *tag* anotada `v0.12.1` local, com a nota como mensagem;
   * push e reinício do serviço, com o usuário.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Número que não bate com o relatório | Cada frase com número cita o experimento no comentário do dado; conferência contra os relatórios antes do commit |
| Expor a régua do autor (caderno do usuário) | Só BRESSAY e GNHK; teste procura "autor" e "caderno do usuário" nos textos |
| Mostrar números do BRESSAY antes de avisar os autores | A tela é `noindex` e os números já estariam no app quando o leitor fosse ao site. Ainda assim, o texto da 0.6 diz que o leitor novo não está no site. Se o usuário preferir, a 0.6 fica sem números até o aviso |
