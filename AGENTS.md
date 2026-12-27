# Regras para Agentes — Leitorum

Este arquivo define regras estritas para qualquer agente de IA que atue neste repositório. O Leitorum é o antigo
Caderno de Leitura (CDL). Visão geral no [README](README.md); como trabalhar no [CONTRIBUTING](CONTRIBUTING.md).

## 1. Preservação de Dados e Privacidade
- **NUNCA** leia, exiba, resuma ou envie textos do acervo do usuário, notas pessoais, respostas importadas ou conteúdo do banco de dados para o chat ou para serviços externos.
- O banco ativo local (`backend/data/caderno.db`), snapshots, backups (`.db`, `.zip`) e dados pessoais são estritamente privados. Nunca os versione no Git nem os compartilhe.
- Para testes e demonstrações, use exclusivamente dados fictícios (ex.: "Livro de Teste", "Capítulo 1", amostras sintéticas).

## 2. Integridade do Banco e Operações no Ambiente
- **NÃO altere** o banco de dados ativo diretamente (`backend/data/caderno.db`) nem rode migrações sem solicitação explícita do usuário e sem um backup consistente previamente verificado.
- Todo teste automatizado ou script de validação DEVE utilizar bancos descartáveis em diretórios temporários (`tmp_path`).
- Scripts e instaladores nunca devem ser executados sem antes auditar o código e garantir o isolamento total dos dados de produção.

## 3. Estado do Projeto
- **Fonte do estado vivo:** [docs/contexto/HANDOFF.md](docs/contexto/HANDOFF.md). Leia-o antes de mexer em código. Histórico de todos os roadmaps: [docs/HISTORICO-ROADMAPS.md](docs/HISTORICO-ROADMAPS.md); versões: [CHANGELOG.md](CHANGELOG.md).
- Em 2026-12-27: versão `0.14.0-alpha.8`, Roadmap 0.14 "Biblioteca aberta" em andamento (specs 130, 131, 134, 135, 136, 137, 138 e 140). O número 13 não é usado em versões nem roadmaps. Os roadmaps 0.13 a 0.16 do leitor de manuscritos (numeração antiga) estão só planejados, no `document-intelligence/`.
- As linhas "NÃO INICIADA" dos documentos `ROADMAP-0.x.md` e de `docs/arquivo/` são do planejamento original e não descrevem o estado atual.
- **REGRA DE ESTADO:** a presença de patches, rascunhos, código preliminar ou arquivos de contexto NÃO altera o status de nenhuma feature. Nenhuma feature é marcada como iniciada ou concluída sem o ciclo Spec Kit aprovado pelo usuário.

## 4. Fluxo de Trabalho (Spec-Driven Development)
- O fluxo oficial usa o GitHub Spec Kit. Detalhes em [docs/contexto/FLUXO-SPECKIT.md](docs/contexto/FLUXO-SPECKIT.md).
- Spec, plano e tarefas são escritos **juntos** em `specs/NNN-nome/` e aprovados pelo usuário numa vez só. Depois da aprovação, a execução segue até o aceite, parando só em bloqueio real.
- Não implemente funcionalidades sem essa aprovação.
- O subprojeto `document-intelligence/` tem regras próprias no `AGENTS.md` e no `CLAUDE.md` dele.

## 5. Arquitetura e Restrições de Plataforma
- **Stack:** Python 3.13 (FastAPI, SQLAlchemy 2, Alembic, Uvicorn), Vue 3 (TypeScript, Vite, Tailwind/CSS), SQLite local (modo WAL).
- **Ambiente:** Windows local (PowerShell, caminhos com espaços e acentos, preservação de quebras de linha CRLF/LF).
- O servidor roda em processo único local através de `iniciar.py`, atendendo tanto PC quanto dispositivos móveis em rede privada/Tailscale.

## 6. Convenção de Versionamento Git
- **Até a versão 0.4:** o histórico consolida 1 commit por marco de Roadmap (0.1, 0.2, 0.3 e 0.4).
- **A partir da versão 0.5:** cada feature implementada pelo ciclo Spec Kit gera seu próprio commit (**1 Feature = 1 Commit**), logo depois de `npm run build` e dos testes novos. As suítes completas (`pytest` e `npm test`) rodam a cada 5 features; falha de feature anterior vai em commit próprio.
- Mensagens sempre em português, curtas, simples e descritivas: `feature — …`, `correção — …`, `docs — …`, `teste — …`.
  No subprojeto: `EXP-0NN(document-inteligence) …`, `F-DI-NN.NN(document-inteligence) …`, `docs(document-inteligence) …`.
- **Sem micro-commits:** ajuste pequeno da mesma tarefa ainda local (lint, status do roadmap, complemento) entra no mesmo
  commit (`git commit --amend`), sem misturar assuntos. O hook `.githooks/commit-msg` confere a mensagem; ative uma vez
  por clone com `git config core.hooksPath .githooks` ([ADR-004](docs/adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)).
- **Sem coautoria de IA:** commits e PRs não levam `Co-Authored-By` de assistentes de IA nem a linha "Generated with …". Decisão do usuário em 2026-12-11 ([ADR-001](docs/adr/ADR-001-commits-sem-coautoria-de-ia.md)); o histórico foi limpo da coautoria em 2026-12-11 ([ADR-003](docs/adr/ADR-003-reescrita-do-historico-sem-coautoria.md)), e as mensagens foram padronizadas no mesmo dia ([ADR-004](docs/adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)); os hashes antigos estão no [mapa](docs/contexto/MAPA-DE-HASHES-2026-12-11.md).
- Push só quando o usuário pedir. Nunca versionar `.claude/`, `.agents/`, `query` nem `stop`.
- Detalhes: [docs/contexto/CONVENCAO-GIT.md](docs/contexto/CONVENCAO-GIT.md) e [docs/HISTORICO-ROADMAPS.md](docs/HISTORICO-ROADMAPS.md).
