# Como trabalhar no Leitorum

Este é um projeto pessoal. As regras abaixo valem para quem mexe no código, gente ou agente de IA. As regras
específicas para agentes estão no [AGENTS.md](AGENTS.md).

## 1. Fluxo: Spec Kit

Toda feature passa pelo [GitHub Spec Kit](https://github.com/github/spec-kit):

1. **Spec, plano e tarefas juntos**, numa pasta nova `specs/NNN-nome/` (`spec.md`, `plan.md`, `tasks.md`), com o
   próximo número livre.
2. **Uma aprovação do usuário** para os três.
3. **Execução até o aceite**, sem parar a cada fase, salvo bloqueio real.

Os modelos ficam em [`.specify/templates/`](.specify/templates/), e a constituição em
[`.specify/memory/constitution.md`](.specify/memory/constitution.md). Detalhes:
[docs/contexto/FLUXO-SPECKIT.md](docs/contexto/FLUXO-SPECKIT.md).

O subprojeto `document-intelligence/` segue o mesmo fluxo para experimentos (`EXP-0xx`), com regras próprias no
[CLAUDE.md](document-intelligence/CLAUDE.md) e no [AGENTS.md](document-intelligence/AGENTS.md) dele.

## 2. Testes

* Entre features: `npm run build` e os testes novos da feature.
* **A cada 5 features**, as suítes completas: `pytest` do backend e `npm test` do frontend.
* Falha de feature anterior é corrigida em **commit próprio**.
* Testes usam só **dados fictícios** e **bancos temporários** (`tmp_path`). Nunca o banco ativo.

Comandos no [README](README.md#testes).

## 3. Commits

* **1 feature = 1 commit**, logo depois do build.
* Mensagem **em português**, curta e descritiva: `feature — …`, `correção — …`, `docs — …`, `teste — …`.
  No subprojeto: `EXP-0NN(document-inteligence) …`, `F-DI-NN.NN(document-inteligence) …`, `docs(document-inteligence) …`.
* **Sem micro-commits:** ajuste pequeno da mesma tarefa ainda local entra no mesmo commit (`git commit --amend`).
* **Hook:** ative uma vez por clone com `git config core.hooksPath .githooks`; ele recusa mensagem fora do padrão e
  coautoria de IA ([ADR-004](docs/adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)).
* **Sem coautoria de IA:** commits e PRs não levam `Co-Authored-By` de assistentes de IA nem a linha
  "Generated with …" ([ADR-001](docs/adr/ADR-001-commits-sem-coautoria-de-ia.md)). Em 2026-12-11 o histórico foi
  reescrito para tirar a coautoria dos commits antigos ([ADR-003](docs/adr/ADR-003-reescrita-do-historico-sem-coautoria.md)); hash antigo citado
  em algum lugar se acha no [mapa](docs/contexto/MAPA-DE-HASHES-2026-12-11.md), que também cobre a padronização das
  mensagens do mesmo dia.
* Nunca versionar `.claude/`, `query`, `stop`, bancos (`*.db`), backups (`*.zip`) nem `.env`.

Convenção completa: [docs/contexto/CONVENCAO-GIT.md](docs/contexto/CONVENCAO-GIT.md).

## 4. Versão

[SemVer 2.0.0](https://semver.org/lang/pt-BR/), com fonte única em `caderno-leitura-0.1/VERSION`. Durante um
roadmap, cada feature concluída sobe o `alpha.N` no mesmo commit; ao fechar, `0.MINOR.0`. Detalhes no
[ROADMAP-0.12](docs/contexto/ROADMAP-0.12.md) e registro no [CHANGELOG](CHANGELOG.md).

Ao fechar uma versão, crie a *tag* anotada `vX.Y.Z` no commit de fecho, com a nota em `docs/releases/vX.Y.Z.md`
(a seção do `CHANGELOG`), e publique a *Release* com o mesmo texto ([notas das versões](docs/releases/README.md),
[convenção](docs/contexto/CONVENCAO-GIT.md)).

## 5. Push e banco

* **Push** só quando o usuário pedir.
* **Migração do banco ativo** só com pedido explícito e backup verificado
  ([AMBIENTE-E-VALIDACAO](docs/contexto/AMBIENTE-E-VALIDACAO.md)).

## 6. Privacidade

Nunca ler, resumir ou enviar textos do acervo, notas pessoais ou o conteúdo do banco, nem para contar. Para
exemplos e testes, só dados inventados ("Livro de Teste", "Capítulo 1").

## 7. Antigravity

A pasta `.agents/` (skills do Spec Kit para o Antigravity) fica **fora do Git**
([ADR-002](docs/adr/ADR-002-agents-fora-do-git.md)). Num clone novo, gere as skills com a ferramenta `specify` do
Spec Kit, com a integração `agy` registrada em [`.specify/init-options.json`](.specify/init-options.json)
(Spec Kit 1.0.1, scripts PowerShell). Confira o comando na documentação do Spec Kit da versão instalada.
