# Registro de Retomada e Transição

Este documento registra as evidências consolidadas em cada ciclo de trabalho e define o ponto exato de continuação para a próxima sessão.

---

## Sessão: Transição e Auditoria Inicial (15/09/2026)

### Evidências Verificadas nesta Rodada
1. **Mapeamento de Diretórios:**
   - Raiz do Git: `C:\Users\User` (Git iniciado no perfil de usuário).
   - Raiz do Workspace Antigravity: `C:\Users\User\caderno`.
   - Raiz Real da Aplicação: `C:\Users\User\caderno\caderno-leitura-0.1`.
2. **Ambiente e Runtimes:**
   - Python 3.13.15 instalado (`py -3.13`) e presente em `backend\.venv\Scripts\python.exe`.
   - Node.js v24.14.1 e npm 11.11.0 disponíveis.
   - uv 0.11.21 e GitHub Spec Kit CLI 1.0.1 disponíveis.
3. **Spec Kit & Antigravity:**
   - Integração `agy` validada com sucesso via `specify integration status` na raiz real (`caderno-leitura-0.1`) e refletida no workspace.
   - Constituição oficial definida em `.specify/memory/constitution.md`.
   - Regras do Antigravity configuradas em `.agents/rules/caderno-leitura.md`.
   - Regras gerais para agentes estabelecidas em `AGENTS.md`.
4. **Auditoria do Patch `infra-0.3.patch`:**
   - Análise de bytes confirmou que a linha 1957 encerra sem caractere de quebra de linha (`\n`) e sem marcação `\ No newline at end of file`.
   - O comando histórico `git apply --check` abortou corretamente sem aplicar qualquer alteração.
   - A base de código está limpa, intacta e consistente com a consolidação da Alpha 0.1 / 0.2.
5. **Banco de Dados e Acervo:**
   - Banco de produção: `backend/data/caderno.db` (32.768 bytes, 10/09/2026).
   - Nenhum arquivo WAL/SHM pendente.
   - O acervo foi preservado sem leitura de registros ou vazamento de dados.
6. **Esquema e Migrações:**
   - Alembic aponta para migração única: `0001_initial_schema.py`.
   - Esquema atual contempla `books`, `chapters` e `studies`.
7. **Recursos de 0.2 Identificados no Código:**
   - `iniciar.py`: Inicialização em rede e QR Code no terminal.
   - `backend/app/services/backups.py` e `routers/backups.py`: Endpoint `/api/backup` já implementa snapshot consistente via SQLite Backup API (`original.backup(snapshot)`).
8. **Preservação de Código:**
   - Nenhuma linha de código da aplicação (`backend/app`, `frontend/src`, `iniciar.py`, `instalar.py`) foi modificada.
9. **Estado das Tarefas do Roadmap 0.3:**
   - **T01 a T10 permanecem estritamente NÃO INICIADAS.**

---

---

## Sessão: Especificação da Feature 001 (17/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação Gerada e Clarificada:**
   - Feature: `001-snapshot-protecao-acervo` (vinculada à fundação de segurança de T09 e T10).
   - Diretório: `specs/001-snapshot-protecao-acervo/`.
   - Arquivo principal: `spec.md` (Status: Ready for Planning).
2. **Decisões de Design Alinhadas com o Usuário:**
   - Local e nomenclatura dos snapshots: subdiretório dedicado `backend/data/backups/` com carimbo UTC `caderno-pre-migracao-YYYYMMDD-HHMMSS.db`.
   - Política de retenção: rotação automática mantendo os 5 snapshots pré-migração mais recentes, sem tocar em backups manuais.
3. **Validação do Checklist:**
   - `specs/001-snapshot-protecao-acervo/checklists/requirements.md`: 100% dos critérios de qualidade e completude atendidos.
4. **Governança e Estado das Tarefas:**
   - Todas as dez tarefas da 0.3 (T01 a T10) permanecem **NÃO INICIADAS**.
   - Nenhuma linha de código de aplicação ou migração de banco foi executada.
5. **Configuração do Spec Kit:**
   - `.specify/feature.json` atualizado com o diretório ativo da feature.

---

---

## Sessão: Planejamento Técnico da Feature 001 (17/09/2026)

### Evidências Verificadas nesta Rodada
1. **Planejamento Técnico Completo (Fase 0 e Fase 1):**
   - Feature: `001-snapshot-protecao-acervo`.
   - `plan.md`: Plano de implementação com Technical Context e Constitution Check (100% PASS).
   - `research.md`: Decisões técnicas D1 a D6 consolidadas (SQLite Backup API, caminhos canônicos absolutos, retenção de 5 cópias, hook no Alembic e inspeção quantitativa não destrutiva).
   - `data-model.md`: Entidades lógicas `DatabaseLocation`, `PreUpgradeSnapshot` e `SnapshotInspectionReport`.
   - `contracts/`: Especificados `contracts/backup-service.md` e `contracts/cli-maintenance.md`.
   - `quickstart.md`: 4 cenários executáveis com dados sintéticos e bancos descartáveis em `tmp_path`.
2. **Governança e Estado das Tarefas:**
   - **T01 a T10 permanecem estritamente NÃO INICIADAS.**
   - Nenhuma alteração foi realizada no código-fonte da aplicação nem no banco de produção.

---

---

## Sessão: Decomposição em Tarefas da Feature 001 (17/09/2026)

### Evidências Verificadas nesta Rodada
1. **Geração de Tarefas (`tasks.md`):**
   - Feature: `001-snapshot-protecao-acervo`.
   - Arquivo: `specs/001-snapshot-protecao-acervo/tasks.md`.
   - Total de tarefas: 18 tarefas atômicas sequenciadas por histórias de usuário e com caminhos exatos de arquivos.
   - Distribuição:
     - Setup & Foundational (T001–T005): 5 tarefas (resolução canônica, caminhos absolutos e modularização da primitiva de backup).
     - US1 (P1 - MVP, T006–T010): 5 tarefas (testes de snapshot, orquestrador pré-migração, rotação de 5 cópias e hook no Alembic).
     - US2 (P2, T011–T013): 3 tarefas (testes de caminhos com acentos/espaços e integração em `iniciar.py`).
     - US3 (P3, T014–T016): 3 tarefas (testes de integridade sem vazamento e utilitário CLI de verificação).
     - Polish (T017–T018): 2 tarefas (validação de quickstart e documentação).
2. **Governança e Estado das Tarefas do Roadmap:**
   - **T01 a T10 permanecem estritamente NÃO INICIADAS.**
   - Nenhum código de aplicação ou migração de banco foi executado.

---

---

## Sessão: Implementação da Feature 001 (17/09/2026)

### Evidências Verificadas nesta Rodada
1. **Implementação da Feature 001 (`001-snapshot-protecao-acervo`):**
   - Infraestrutura de segurança pré-migração entregue com sucesso (fundação crítica para T09 e T10).
   - `backend/app/core/config.py`: Implementado `get_backup_dir()` e validação estrita de caminho absoluto canônico para `get_database_path()`.
   - `backend/app/services/backups.py`: Primitiva `create_database_backup` modularizada aceitando `source` customizado, com limpeza de fragmentos atômica e verificação de chaves.
   - `backend/app/services/maintenance.py`: Criado módulo de manutenção completo contendo:
     - `create_pre_upgrade_snapshot()`: Criação consistente com carimbo UTC em `backend/data/backups/`.
     - `ensure_pre_upgrade_snapshot()`: Barreira atômica pré-migração que aborta a operação caso o backup falhe.
     - `rotate_pre_upgrade_snapshots()`: Política de retenção automática dos 5 snapshots mais recentes, com preservação de backups manuais.
     - `inspect_snapshot()`: Diagnóstico e contagem quantitativa estrita (`SELECT COUNT(*)`), sem qualquer leitura ou vazamento de campos textuais do acervo.
     - Interface de linha de comando (`verificar-snapshot` e `criar-snapshot`).
   - `backend/migrations/env.py`: Hook pré-migração integrado ao ciclo de vida do Alembic (`run_migrations_online` e `run_migrations_offline`), garantindo proteção antes de qualquer DDL.
   - `iniciar.py`: Tratamento defensivo de erro em caminhos na inicialização.
2. **Validação Automatizada com Isolamento Estrito (tmp_path):**
   - Criado `backend/tests/test_backup_pre_upgrade.py` com 11 testes cobrindo todos os cenários do Quickstart (100% PASS).
   - Suíte de regressão do backend: 77 testes executados com sucesso (1 skipped de symlink Windows, 0 falhas).
   - Suíte de testes do frontend: 35 testes executados com sucesso (0 falhas).
3. **Privacidade e Integridade dos Dados:**
   - O banco de produção `backend/data/caderno.db` foi mantido 100% isolado e intocado.
   - Nenhum texto confidencial de acervo foi lido, logado ou exposto.
4. **Governança e Estado das Tarefas do Roadmap 0.3:**
   - **REGRA DE ESTADO: As dez tarefas T01 a T10 do Roadmap 0.3 continuam rigorosamente NÃO INICIADAS.**
   - A Feature 001 entregue nesta sessão cumpre a função de fundação de segurança e infraestrutura prévia indispensável antes de qualquer migração do acervo.

---

## Próximo Passo Recomendado

1. Revisar o relatório de entrega e walkthrough da Feature 001.
2. Com a primitiva de backup atômico e proteção do acervo plenamente operacional, definir junto ao usuário o início planejado da primeira tarefa do Roadmap 0.3 (iniciando pela especificação formal via `/speckit-specify`).

---

## Sessão: Implementação da Feature 002 (17/09/2026)

### Evidências Verificadas nesta Rodada
1. **Implementação Completa da Feature 002 (`002-edicao-livros-estudos`):**
   - **User Story 1 (P1 MVP — Edição de Metadados de Livros):**
     - Novos campos `subtitle`, `year`, `created_at`, `updated_at` no modelo `Book` e migração Alembic incremental `0002_add_book_metadata_and_concurrency.py`.
     - Endpoint `PATCH /api/books/{book_id}` com validação de campos obrigatórios/opcionais (`title` obrigatório e não vazio; `author`, `subtitle` e `year` opcionais no intervalo 1000..2100).
     - Componente modal acessível `BookEditModal.vue` com controle por teclado (foco automático, navegação e fechamento com Escape).
     - Integração na tela `BookView.vue` com exibição de subtítulo, ano e botão "Editar livro".
   - **User Story 2 (P2 — Edição e Reordenação de Capítulos):**
     - Endpoint de renomeação `PATCH /api/books/{book_id}/chapters/{chapter_id}` com validação não vazia e atualização de `updated_at`.
     - Endpoint de reordenação atômica `POST /api/books/{book_id}/chapters/{chapter_id}/move` com direções `"up"` e `"down"`, normalização sequencial e proteção de limites (400 ao ultrapassar extremidades).
     - Controles integrados de movimentação (▲ / ▼) e renomeação inline na lista de capítulos em `BookView.vue`.
   - **User Story 3 (P3 — Blindagem de Concorrência e Imutabilidade de Origem):**
     - Concorrência otimista via `expected_updated_at` e utilitário `check_optimistic_lock()` retornando `409 Conflict`.
     - Imutabilidade absoluta da resposta de origem (`source_response` nunca aceita no PATCH de estudos e mantida inalterada no banco).
     - Proteção contra perda de dados em concorrência no frontend: `StudyEditView.vue` e `useStudyEdit.ts` exibem banner de aviso em caso de HTTP 409 e preservam 100% dos dados digitados no formulário.
2. **Validação Automatizada e Cobertura (100% PASS):**
   - Criados 14 testes de integração isolados em `backend/tests/test_edit_acervo.py` cobrindo todos os cenários de `quickstart.md` e regras da feature (100% aprovados).
   - Suíte de regressão backend: 92 testes aprovados (1 skipped), 0 falhas.
   - Suíte de testes frontend: 36 testes aprovados (1 novo teste de conflito 409), 0 falhas.
   - Build do frontend: `npm run build` executado com sucesso (TypeScript + Vite).
3. **Privacidade e Integridade dos Dados:**
   - O banco de produção `backend/data/caderno.db` foi mantido 100% isolado e intocado.
   - Todos os testes rodaram com bancos SQLite descartáveis em `tmp_path`.
   - Nenhum dado privado do usuário foi lido ou exposto.
4. **Governança e Estado das Tarefas do Roadmap 0.3:**
   - **REGRA DE ESTADO: As dez tarefas T01 a T10 do Roadmap 0.3 continuam registradas como NÃO INICIADAS.**
   - Todas as 22 tarefas atômicas de `specs/002-edicao-livros-estudos/tasks.md` foram 100% concluídas e marcadas com `[X]`.

---

## Próximo Passo Recomendado

1. Validar visualmente a interface ou iniciar o ciclo da próxima fatia de evolução do Caderno de Leitura via GitHub Spec Kit.

---

## Sessão: Implementação da Feature 003 (18/09/2026)

### Evidências Verificadas nesta Rodada
1. **Implementação Completa da Feature 003 (`003-lixeira-soft-delete`):**
   - **User Story 1 (P1 MVP — Envio para a Lixeira e Proteção contra Exclusão Acidental):**
     - Campo `deleted_at: Mapped[datetime | None]` com índices `ix_books_deleted_at` e `ix_studies_deleted_at` nos modelos `Book` e `Study`.
     - Migração Alembic incremental `0003_add_trash_soft_delete.py` com suporte a SQLite e rollback seguro.
     - Serviço centralizado `trash_service.py` (`trash_book`, `trash_study`, `restore_book`, `restore_study`, `permanent_delete_book`, `permanent_delete_study`, `get_trash_items`, `empty_trash`, `purge_expired_trash`).
     - Endpoints `POST /api/books/{id}/trash` e `POST /api/studies/{id}/trash`.
     - Filtro `WHERE deleted_at IS NULL` integrado em todas as consultas normais de acervo ativo (`/books`, `/books/{id}`, `/chapters/{id}/studies`, `/studies/{id}`).
     - Componente reutilizável `TrashConfirmModal.vue` com acessibilidade por teclado (Escape/Enter), armadilha de foco e variantes perigosas.
     - Ações de mover para a lixeira integradas nas visualizações `BookView.vue` (cabeçalho do livro e lista de estudos) e `StudyView.vue`.
   - **User Story 2 (P2 — Visualização da Lixeira e Restauração de Itens):**
     - Router dedicado `backend/app/routers/trash.py` com `GET /api/trash` retornando contagem agregada, livros e estudos com dias restantes até o expurgo de 30 dias.
     - Endpoints de restauração `POST /api/books/{id}/restore` e `POST /api/studies/{id}/restore`.
     - Suporte a restauração em cascata ascendente: ao restaurar um estudo cujo livro pai estava na lixeira, reativa automaticamente o livro e capítulo no acervo ativo.
     - Tela dedicada `TrashView.vue` com filtros por abas (Todos, Livros, Estudos Individuais), contadores de dias restantes e avisos visuais de expurgo iminente.
     - Rota `/lixeira` configurada em `router/index.ts` e link de acesso com ícone SVG no cabeçalho global em `App.vue`.
   - **User Story 3 (P3 — Exclusão Definitiva Consciente e Esvaziamento da Lixeira):**
     - Endpoints de exclusão definitiva atômica: `DELETE /api/books/{id}/permanent` (com remoção de capítulos e estudos subordinados sem violação de chaves estrangeiras) e `DELETE /api/studies/{id}/permanent`.
     - Endpoints de gerenciamento em massa: `POST /api/trash/empty` e `POST /api/trash/purge-expired`.
     - Rotina de purga automática de 30 dias integrada no ciclo de vida da aplicação (`lifespan` em `main.py`) e na leitura de `GET /api/trash`.
     - Diálogos de confirmação enfáticos para exclusão definitiva e esvaziamento total da lixeira em `TrashView.vue`.
2. **Validação Automatizada e Cobertura (100% PASS):**
   - Criados 9 testes de integração herméticos em `backend/tests/test_trash_soft_delete.py` cobrindo todos os 5 cenários do `quickstart.md` (100% aprovados).
   - Suíte completa de regressão do backend: 102 testes aprovados (1 skipped), 0 falhas.
   - Suíte de testes do frontend: 36 testes aprovados, 0 falhas.
   - Build de produção do frontend: `npm run build` executado com sucesso (TypeScript + Vite, sem erros de tipagem).
3. **Privacidade e Integridade dos Dados:**
   - O banco de produção `backend/data/caderno.db` foi mantido 100% isolado e intocado.
   - Todos os testes foram executados com bancos SQLite descartáveis em diretórios efêmeros (`tmp_path`).
   - Nenhum dado privado do acervo do usuário foi lido ou exposto.
4. **Governança e Estado das Tarefas do Roadmap 0.3:**
   - **REGRA DE ESTADO: As dez tarefas T01 a T10 do Roadmap 0.3 continuam registradas como NÃO INICIADAS.**
   - Todas as 31 tarefas atômicas de `specs/003-lixeira-soft-delete/tasks.md` foram 100% concluídas e marcadas com `[X]`.

---

## Próximo Passo Recomendado

1. Apresentar o relatório da Feature 003 e aguardar instruções do usuário para os próximos passos no Caderno de Leitura.

---

## Sessão: Implementação das 5 Superclasses de Interface (18–19/09/2026)

### Evidências Verificadas nesta Rodada
1. **Implementação Completa do Ecossistema das 5 Superclasses de Interface:**
   - **Feature 007 (Zero-G — Flutuante & Magnética):** Físicas de levitação suave, elevação multicamada, sombras amplas difusas, atração magnética via composable `useMagneticHover.ts` e amortecimento elástico (`zero-g.css`).
   - **Feature 008 (Mecânica — Tátil & Responsiva):** Física tátil de resposta imediata, cantos facetados de 2px, sombras sólidas de 3px sem blur, afundamento mecânico push-down (+3px), corte seco de rota (100ms) e switches rápidos em 60ms (`mecanica.css`).
   - **Feature 009 (Invisível — Silenciosa & Editorial) & Poda de Ajustes:** Desmaterialização de caixas e sombras, microinterações horizontais de leitura (+4px) e sublinhado progressivo, transição de rota em cascata temporal (*staggered fade-up*) (`invisivel.css`). Poda limpa dos controles redundantes de `style`, `surface` e `button-style` com retrocompatibilidade e normalização tolerante.
   - **Feature 010 (Dimensional — Cinemática & Profunda):** Ponto de fuga óptico de 1000px, inclinação 3D delimitada nos cartões (rotateX: ±1.5°, rotateY: ±2.0°), sombras dinâmicas projetadas no sentido oposto ao cursor, relevo multicamada escalonado (capa 1px, título 2px, marcadores 3px) e aproximação Z cinemática em ~300ms (`dimensional.css`).
   - **Feature 011 (Monolítica — Pesada & Solene):** Estética brutalista e arquivo perpétuo, cantos estritamente retos (`border-radius: 0px !important`), eliminação total de sombras difusas (`box-shadow: none !important`), hierarquia por bordas sólidas (`calc(var(--border-width, 1px) + 1px)`), microinterações ponderadas (~380ms), inversão de alto contraste no clique (`:active`), dissolução de rotas lapidar em opacidade (~380ms) e blindagem estrita de leitura (`monolitica.css`).
2. **Validação Automatizada e Cobertura (100% PASS):**
   - Suíte de testes do frontend: **71 testes unitários aprovados** em `frontend/tests/superclasses.test.mjs` (100% verde).
   - Build de produção do frontend: `npm run build` (`vue-tsc -b && vite build`) executado com sucesso em 1.60s sem erros de tipagem.
3. **Privacidade e Integridade dos Dados:**
   - O banco de produção `backend/data/caderno.db` foi mantido **100% isolado, intacto e sem modificações**.
   - Nenhum dado privado do acervo do usuário foi lido ou exposto.
4. **Governança e Estado das Tarefas do Roadmap 0.3:**
   - **REGRA DE ESTADO: As dez tarefas T01 a T10 do Roadmap 0.3 continuam registradas como NÃO INICIADAS.**
   - Todas as tarefas atômicas das Features 007, 008, 009, 010 e 011 foram 100% concluídas e marcadas com `[X]`.

---

## Próximo Passo Recomendado

1. Validar visualmente as 5 superclasses no navegador via `iniciar.py` ou `npm run dev`.
2. Iniciar o ciclo de especificação conjunta de infraestrutura consistente para T09 e T10 da versão 0.3 (Backup consistente e restauração atômica pré-migração).

---

## Sessão: Feature 012 — Roteamento, Fonte Global e Limpeza de Ajustes (19/09/2026)

### Evidências Verificadas nesta Rodada
1. **Implementação da Feature 012 (Roteamento, Fonte Global e Limpeza de Ajustes):**
   - **User Story 1 (P1 — Navegação Fluida e Confiável sem Telas Vazias):**
     - Identificada a causa-raiz da falha de renderização: transições `<Transition mode="out-in">` do Vue 3 falhavam silenciosamente ao desmontar/montar views com múltiplos nós raiz (fragmentos no `<template>`).
     - Configurado `:key="$route.fullPath"` no `<component :is="Component" :key="$route.fullPath" />` sob `<Transition>` em `App.vue`.
     - Envolvidas todas as 5 visualizações que continham fragmentos em nós raiz únicos: `BooksView.vue` (`<div class="books-view">`), `BookView.vue` (`<div class="book-view">`), `StudyView.vue` (`<div class="study-view">`), `StudyEditView.vue` (`<div class="study-edit-view">`) e `ImportView.vue` (`<div class="import-view">`).
   - **User Story 2 (P2 — Herança Global e Preview Imediato da Tipografia Escolhida):**
     - Elevada a variável `--font-reading` para a interface global vinculando `--font-ui: var(--font-reading);` em `tokens.css`.
     - Aplicada de forma irrestrita a regra `font-family: var(--font-reading)` a `:root, body, #app, button, input, select, textarea, code, pre` em `style.css`, proporcionando preview imediato de qualquer família de fontes em toda a interface do sistema sem recarregar a página.
   - **User Story 3 (P3 — Poda de Ajustes Redundantes, Purga de `localStorage` e Renumeração Limpa):**
     - Excluídas as 3 opções redundantes absorvidas pelas Superclasses: `5. Movimento` (`motion`), `7. Botões` (`button-width`) e `8. Abas` (`tabs`).
     - Removidos tipos legados em `appearance.d.ts`.
     - Atualizado bootstrap para a versão 72 (`appearance-bootstrap.js`), limpando atributos `data-motion`, `data-button-width`, `data-tabs` do `<html>` e purgando ativamente chaves obsoletas do `localStorage` na inicialização (`caderno.aparencia.v2`).
     - Renumerados sequencialmente os 7 grupos restantes de 1 a 7 (1. Cor de destaque, 2. Densidade, 3. Leitura, 4. Marcação, 5. Acervo, 6. Largura da interface, 7. Superclasse de Interface).
     - Atualizados os textos de dicas contextuais em `AppearanceControls.vue`.
2. **Validação Automatizada e Cobertura (100% PASS):**
   - Suíte de testes do frontend: **74 testes unitários aprovados** em `frontend/tests/superclasses.test.mjs` (100% verde).
   - Build de produção do frontend: `npm run build` (`vue-tsc -b && vite build`) executado com sucesso em 1.94s sem erros de tipagem.
3. **Privacidade e Integridade dos Dados:**
   - O banco de produção `backend/data/caderno.db` foi mantido **100% isolado, intacto e sem modificações**.
   - Nenhum dado privado do acervo do usuário foi lido ou exposto.
4. **Governança e Estado das Tarefas do Roadmap 0.3:**
   - **REGRA DE ESTADO: As dez tarefas T01 a T10 do Roadmap 0.3 continuam registradas como NÃO INICIADAS.**
   - Todas as 20 tarefas atômicas de `specs/012-roteamento-fonte-ajustes/tasks.md` foram 100% concluídas e marcadas com `[X]`.

---

## Próximo Passo Recomendado

1. Testar e navegar pelo Caderno de Leitura em execução local via `iniciar.py` ou `npm run dev`.
2. Iniciar o ciclo de especificação de infraestrutura consistente para T09 e T10 da versão 0.3 (Backup consistente e restauração atômica pré-migração).

---

## Sessão: Feature 013 — Dashboard de Leitura com Calendário e Timeline (19/09/2026)

### Evidências Verificadas nesta Rodada
1. **Implementação da Feature 013 (Dashboard de Leitura com Calendário e Timeline — T06 do Roadmap 0.3):**
   - **User Story 1 (P1 — Visão Geral de Produtividade e Métricas Principais — MVP):**
     - Criados schemas Pydantic de entrada e saída em `backend/app/schemas/dashboard.py` (`DashboardSummary`, `HeatmapPoint`, `TimelineItem`, `DashboardResponse`).
     - Criadas interfaces TypeScript correspondentes em `frontend/src/types.ts` e método `getDashboard` no cliente HTTP `frontend/src/services/api.ts`.
     - Implementado serviço de agregação direta em `backend/app/services/dashboard_service.py` com cálculo de métricas (livros ativos, estudos ativos, total de dias de leitura, média de estudos/livro e streak consecutivo) sem alteração nem migração no banco de dados ativo.
     - Implementado router `GET /api/dashboard` com suporte a `tz_offset`, `days`, `date` e `limit` em `backend/app/routers/dashboard.py` e registrado em `backend/app/main.py`.
     - Registrada a rota `/dashboard` em `frontend/src/router/index.ts` e inserido o atalho de navegação com ícone SVG em `frontend/src/App.vue`.
     - Criada a visualização `frontend/src/views/DashboardView.vue` com envoltório de nó raiz único `<div class="dashboard-view wrap">`, cartões de métricas responsivos e estado vazio acolhedor.
   - **User Story 2 (P2 — Mapa de Calor Responsivo e Frequência em Calendário):**
     - Implementada a projeção de datas no `dashboard_service.py` para gerar pontos do heatmap com 4 níveis de intensidade (0 a 3).
     - Criado componente `frontend/src/components/HeatmapCalendar.vue` com grade de semanas e dias, tooltips por data, suporte a modo E-Ink monocromático e estilização nativa via `color-mix` harmonizada com as Superclasses.
     - Implementado recorte responsivo adaptativo com alternância entre visualização compacta (4 meses) e completa (12 meses com scroll horizontal) para dispositivos móveis.
   - **User Story 3 (P3 — Linha do Tempo Cronológica de Atividades Recentes e Filtros):**
     - Implementada consulta da timeline no `dashboard_service.py` abrangendo criação de livros, criação de estudos e edição de anotações (> 60s), com filtro `?date=YYYY-MM-DD` e exclusão estrita de itens da lixeira.
     - Integrada a timeline em `DashboardView.vue` com badges semânticos de ação, links diretos de leitura e chip de filtro ativo com limpeza.
     - Criada suíte de testes frontend em `frontend/tests/dashboard.test.mjs`.
2. **Validação Automatizada e Cobertura (100% PASS):**
   - **Backend**: 6 testes automatizados específicos em `backend/tests/test_dashboard.py` (e 128 testes na suíte geral do backend) aprovados com 100% de sucesso.
   - **Frontend**: 78 testes automatizados aprovados via `npm test` (incluindo `frontend/tests/dashboard.test.mjs`).
   - **Build**: Compilação estrita de tipos TypeScript e empacotamento Vite via `npm run build` executados com sucesso (0 erros).
3. **Privacidade e Integridade dos Dados:**
   - O banco de produção `backend/data/caderno.db` foi mantido **100% isolado, intacto e sem modificações**.
   - Zero migrações necessárias no SQLite local; cálculo executado via agregação on-the-fly sobre tabelas existentes.
4. **Governança e Estado das Tarefas do Roadmap 0.3:**
   - **REGRA DE ESTADO: As dez tarefas T01 a T10 do Roadmap 0.3 continuam registradas como NÃO INICIADAS.**
   - Todas as 24 tarefas atômicas de `specs/013-dashboard-calendario-timeline/tasks.md` foram 100% concluídas e marcadas com `[X]`.

---

## Sessão: Planejamento Arquitetural e Emissão do Roadmap 0.4 (19/09/2026)

### Evidências Verificadas nesta Rodada
1. **Emissão Oficial do Roadmap 0.4 (`ROADMAP-0.4.md`):**
   - Documento oficial criado e espelhado em:
     - `docs/contexto/ROADMAP-0.4.md`
     - `caderno-leitura-0.1/docs/contexto/ROADMAP-0.4.md`
     - `ROADMAP-0.4.md` (raiz do repositório).
   - Definição completa das 10 features estruturantes (**F01 a F10**):
     - `F01` — Sistema de Visualizações (Grade, Lista, Árvore, Mapa, Canvas)
     - `F02` — Hierarquia Interativa (Árvore expansível, drag-and-drop de reordenação e prevenção formal de ciclos)
     - `F03` — Canvas de Estudos (Espaço 2D infinito, pan, zoom, seleção, minimapa e coordenadas desacopladas)
     - `F04` — Relações entre Estudos (Grafo semântico transversal, backlinks e arestas rotuladas)
     - `F05` — Agrupamento Visual (Projeções modulares por hierarquia, categoria, livro, status, data, cluster e molduras manuais)
     - `F06` — Painéis Redimensionáveis (Split panes ajustáveis, persistência de largura e adaptação mobile)
     - `F07` — Dashboard 2.0 (Cockpit operacional de entrada, retomada rápida de estudos e monitoramento de conexões)
     - `F08` — Busca Global Contextual (Indexação transversal em notas/conceitos com destaque `<mark>` e foco imediato)
     - `F09` — Sistema Visual Profissional (Design sóbrio, substituição total de emojis por iconografia vetorial e erradicação de rótulos de IA)
     - `F10` — Interação Avançada, Movimento e Experiências Visuais (Física inercial, calibração cinemática das Superclasses e renderização acelerada por GPU/WebGL)
2. **Separação Canônica de Responsabilidades (O Quadrilátero do Conhecimento):**
   - Estrutura (Árvore canônica e paternidade de dados).
   - Relações (Grafo semântico transversal com tabela `study_relations`).
   - Agrupamentos (Particionamentos e projeções visuais efêmeras ou molduras do Canvas).
   - Visualizações (Renderers desacoplados e intercambiáveis sem perda de contexto).
3. **Escopo Delimitado e Não-Escopo:**
   - Descartados expressamente da 0.4: Modo Foco / Modo Leitura, Command Palette global / atalhos de teclado e métricas artificiais/gamificação.
4. **Governança e Estado das Features:**
   - **REGRA DE ESTADO: Todas as 10 features (F01 a F10) estão estritamente NÃO INICIADAS.**
   - Nenhuma linha de código de produção, migração de banco ou alteração no schema foi realizada nesta etapa de planejamento.
   - Os dados e banco de produção (`backend/data/caderno.db`) permanecem 100% isolados, protegidos e intactos.
5. **Grafo de Dependências e Ordem Técnica Recomendada:**
   - Ordem sequencial para o fluxo Spec Kit: `F09` → `F06` → `F01` → `F02` → `F04` → `F05` → `F03` → `F07` → `F08` → `F10`.

---

## Sessão: Conclusão do Roadmap 0.4 e Reorganização do Histórico Git (19/09/2026)

### Evidências Verificadas nesta Rodada
1. **Homologação Integral do Roadmap 0.4:**
   - 10 features (F01 a F10) implementadas através do ciclo Spec Kit com 100% de conformidade.
   - Suíte frontend: 223 testes passando (`npm test`).
   - Suíte backend: 199 testes passando, 1 ignorado intencionalmente (`pytest`).
   - Compilação de produção Vite: 0 erros (`npm run build` em 3.07s).
2. **Reconstrução do Histórico Git por Marcos de Roadmap (0.1 a 0.4):**
   - Repositório local inicializado e isolado em `c:\Users\User\caderno\.git`, configurado na branch `main`.
   - Remote oficial configurado: `https://github.com/AntonioBudal/CDL.git`.
   - Cadeia linear de 4 commits autênticos:
     - `485b29a`: `versão 0.1 — base inicial do acervo e estudos` (10/09/2026)
     - `bad8099`: `versão 0.2 — acesso em rede e personalização` (15/09/2026)
     - `3d7fb06`: `versão 0.3 — gestão, visualização e produtividade` (19/09/2026 12:00)
     - `89dc0cd`: `versão 0.4 — navegação espacial, relações e movimento` (19/09/2026 23:20)
   - Zero dados privados ou arquivos `.db`/`.zip` rastreados (`git ls-files` auditado).
3. **Nova Convenção de Versionamento Estabelecida (Roadmap 0.5+):**
   - A partir da versão 0.5: **1 Feature Implementada e Validada = 1 Commit Atômico**.
   - Regra registrada em `docs/HISTORICO-ROADMAPS.md`, `docs/contexto/CONVENCAO-GIT.md` e `AGENTS.md`.

---

## Sessão: Planejamento Arquitetural e Emissão do Roadmap 0.5 (20/09/2026)

### Evidências Verificadas nesta Rodada
1. **Emissão Oficial do Roadmap 0.5 (`ROADMAP-0.5.md`):**
   - Documento oficial criado e espelhado em:
     - `ROADMAP-0.5.md` (raiz do workspace)
     - `docs/contexto/ROADMAP-0.5.md`
     - `caderno-leitura-0.1/docs/contexto/ROADMAP-0.5.md`
   - Definição completa das 10 features estruturantes (**F01 a F10**):
     - `F01` — Fundação Multiusuário e CRUD Geral (Propriedade dos dados `user_id`, migração sem perdas do acervo existente e autorização server-side)
     - `F02` — Autenticação e Sessões (Identidade local, hash adaptativo Argon2id, sessões em cookies HttpOnly/SameSite e controle de dispositivos)
     - `F03` — Conta Google e Vinculação de Identidade (Google Identity Services GIS, claim `sub` estável, ExternalIdentity e suporte a HTTPS Tailscale *.ts.net)
     - `F04` — Sincronização Multidispositivo (PC e celular sincronizados com estado remoto como fonte da verdade e detecção explícita de conflitos HTTP 409)
     - `F05` — Perfil e Privacidade (Identidade pública com `@username` sem vazar e-mails e controles granulares de exposição: Público, Amigos, Privado)
     - `F06` — Sistema de Amizades (Ciclo de vida social completo: solicitar, aceitar, recusar, cancelar, remover, bloquear e busca de descobríveis)
     - `F07` — Compartilhamento e Permissões por Recurso (ACL granular somente-leitura por livro, estudo e dashboard)
     - `F08` — Administração e RBAC (Controle de papéis `ADMIN` vs `USER` validado no servidor e painel administrativo central)
     - `F09` — Notificações e Atividade Social (Feed desacoplado de eventos, solicitações e compartilhamentos com rastreamento de leitura)
     - `F10` — Segurança, Auditoria e Ciclo de Vida da Conta (Rate limiting, audit log sem segredos, desativação/exclusão e portabilidade LGPD/ANPD em ZIP)
2. **Princípios de Arquitetura e Decisões de Engenharia:**
   - O servidor permanece no PC local via `iniciar.py`, atendendo PC e dispositivos móveis (Tailscale).
   - SQLite WAL continua viável para baixa concorrência; camada de dados preparada para eventual migração para PostgreSQL sem refatorar regras de negócio.
   - Compartilhamento é estritamente **Read-Only** nesta versão (edição colaborativa/CRDTs fora de escopo).
3. **Governança e Estado das Features:**
   - **REGRA DE ESTADO: Todas as 10 features (F01 a F10) do Roadmap 0.5 estão estritamente NÃO INICIADAS.**
   - O acervo ativo (`backend/data/caderno.db`) permanece 100% isolado, protegido e intacto.
4. **Grafo de Dependências e Ordem Técnica Sequencial:**
   - Ordem estrita: `F01` → `F02` → `F03` → `F04` → `F05` → `F06` → `F07` → `F08` → `F09` → `F10`.

---

## Sessão: Implementação e Validação da Feature 05 — Perfil e Privacidade (24/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/032-perfil-e-privacidade/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, `checklists/`).
   - Todas as 32 tarefas de `tasks.md` executadas e marcadas como `[X]`.
2. **Backend e Migrações (Alembic):**
   - Modelo relacional `UserProfile` com relacionamento 1:1 com `User` e exclusão em cascata.
   - Migração `0015_add_user_profile.py` com criação de índices e auto-provisionamento para contas existentes.
   - Pipeline de processamento gráfico de avatar via Pillow (`ImageOps.fit`) gerando arquivos quadrados 256x256 WebP em `backend/data/avatars/`.
3. **Validação:**
   - 276 testes de backend passando e 223 testes de frontend passando.

---

## Sessão: Implementação e Validação da Feature 06 — Sistema de Amizades (26/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/033-sistema-de-amizades/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, `checklists/`).
   - Alinhamentos deliberados com o usuário:
     - Q1: A — Recusa de solicitação retorna ao estado neutro (`none`), permitindo novo envio futuro; para impedir em definitivo, utiliza-se o Bloqueio.
     - Q2: A — Hub Social posicionado na barra superior em `/amigos` para usuários autenticados, com 4 abas estruturadas: "Meus Amigos", "Solicitações", "Descobrir Leitores" e "Bloqueados".
     - Q3: A — No perfil público (`/@username`), é exposto unicamente o contador quantitativo (`friends_count`); a listagem nominal é estritamente privada.
   - Todas as 32 tarefas de `tasks.md` executadas e marcadas como `[x]`.
2. **Backend e Migrações (Alembic):**
   - Modelo relacional `Friendship` com par ordenado normalizado `(user_id_a < user_id_b)`.
   - Migração `0016_add_friendships_table.py` com constraints `UNIQUE`, `CHECK` anti-autoamizade e índices compostos de busca.
   - Serviço `friendship_service.py` e router `friends.py` com `commit_changes(session)` em todas as mutações:
     - Resolução automática e atômica de solicitações cruzadas simultâneas.
     - Recusa neutra, cancelamento pelo autor e desfazimento de amizades soberano.
     - Bloqueio unilateral com **blindagem 404 anti-enumeração** e exclusão recíproca em buscas descobríveis.
     - Resumo de contadores consolidados para badges em tempo real (`GET /api/friends/summary`).
3. **Frontend e Experiência do Leitor (Vue 3 / TypeScript):**
   - Composable reativo `useFriends.ts` com gerenciamento de estado e feedback de carregamento.
   - Wrapper de cliente `friendsApi` em `frontend/src/api/friends.ts` e métodos estendidos em `services/api.ts`.
   - Componente tátil `FriendActionButtons.vue` com alvos mínimos de 44px e atributos de acessibilidade WAI-ARIA.
   - Visão centralizada `FriendsView.vue` na rota `/amigos` com 4 abas acessíveis.
   - Navegação global no cabeçalho em `App.vue` com ícone `users` e crachá numérico dinâmico de solicitações pendentes recebidas.
   - Exibição de `friends_count` no perfil público `UserProfileCard.vue`.
4. **Validação e Suítes de Teste:**
   - 284 testes de backend passando (`pytest backend/tests`), incluindo 8 testes dedicados de ponta a ponta em `test_friendships.py`.
   - 230 testes de frontend passando (`npm test`), incluindo suíte dedicada em `friends.test.mjs`.
   - Build de produção do frontend (`npm run build` / `vue-tsc`) 100% aprovado sem erros de tipagem.
   - Commit atômico consolidado: `dcfc3df` (`feature — sistema de amizades`).
5. **Documentação Técnica:**
   - Documento arquitetural criado em `caderno-leitura-0.1/docs/contexto/SISTEMA-DE-AMIZADES.md`.

---

## Sessão: Implementação e Validação da Feature 07 — Compartilhamento e Permissões por Recurso (ACL) (26/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/034-compartilhamento-permissoes/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, `checklists/`).
   - Alinhamentos deliberados com o usuário:
     - Q1: A — Herança com sobrescrita explícita: estudos possuem `visibility: "inherit"` por padrão adotando a visibilidade do livro, com possibilidade de override individual pelo autor.
     - Q2: A — Aba dedicada na Biblioteca (`BooksView.vue`): alternador de abas `[ Meu Acervo | Compartilhados Comigo ]` com feed e busca por texto/autor.
     - Q3: A — Acesso restrito a usuários autenticados, mesmo para estudos e links públicos (`401 Unauthorized` para visitantes anônimos).
   - Todas as 33 tarefas de `tasks.md` executadas e marcadas como `[x]`.
2. **Backend e Migrações (Alembic):**
   - Modelo relacional `ResourcePermission` com constraints de tipo (`study`, `book`), nível (`read`) e unicidade de concessão.
   - Colunas `visibility` adicionadas nos modelos `Book` e `Study`.
   - Migração `0017_add_sharing_and_permissions.py` aplicada com checagem rigorosa de schema.
   - Serviço centralizado `sharing_service.py` com resolução de visibilidade efetiva, herança de livro, verificação de leitura `can_read_study` / `can_read_book`, concessão/revogação nominal e feed consolidado de compartilhados.
   - Blindagem anti-enumeração rigorosa (HTTP 404 para recursos privados ou não autorizados) e proteção de escrita inviolável (HTTP 403 Forbidden para convidados).
   - Supressão incondicional de recursos e recusa de permissões entre usuários em relação de bloqueio bilateral (F06).
   - Endpoints registrados em `studies.py`, `books.py` e novo router dedicado `routers/sharing.py`.
3. **Frontend e Experiência do Leitor (Vue 3 / TypeScript):**
   - Módulo de API `sharingApi` em `frontend/src/api/sharing.ts` e métodos estendidos em `services/api.ts`.
   - Componente modal acessível `ShareModal.vue` com radiogroup de visibilidade, cópia de link direto, listagem de permissões e concessão/revogação nominal com alvos mínimos de 44px.
   - `StudyView.vue` atualizado com **Banner de Somente Leitura** exibindo avatar e `@username` do autor, e ocultação/bloqueio condicional de ações de edição, exclusão e status quando `can_edit=false`.
   - Alternador de abas WAI-ARIA em `BooksView.vue` integrando o componente de feed `SharedStudiesList.vue` com busca por termo e autor.
   - Zero emojis informais em todo o código-fonte, em total conformidade com `visual_system.test.mjs`.
4. **Validação e Suítes de Teste:**
   - 293 testes de backend passando (`pytest backend/tests`), incluindo 8 testes dedicados de ponta a ponta em `test_sharing_and_permissions.py`.
   - 240 testes de frontend passando (`npm test`), incluindo 6 testes dedicados em `sharing.test.mjs`.
   - Compilação e tipagem estrita do frontend (`npm run build` / `vue-tsc`) 100% aprovada sem erros.
5. **Documentação Técnica:**
   - Documento arquitetural criado em `caderno-leitura-0.1/docs/contexto/COMPARTILHAMENTO-ACL.md` e sincronizado na raiz `docs/contexto/COMPARTILHAMENTO-ACL.md`.

---

## Sessão: Implementação e Validação da Feature 08 — Administração e RBAC (26/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/035-administracao-rbac/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, `checklists/`).
   - Alinhamentos deliberados com o usuário:
     - Q1: A — Suspensão atômica com desconexão imediata e purga de todas as sessões ativas do usuário alvo no banco (`revoke_user_all_sessions`), rejeitando requisições subsequentes com HTTP 401/403 em todos os aparelhos conectados (PC e mobile via LAN/Tailscale).
     - Q2: A — Link "Administração" na barra de navegação superior (`App.vue`), visível exclusivamente para usuários autenticados com `role === 'admin'`. A rota `/admin` é blindada por navigation guard no Vue Router redirecionando não-admins para `/` com aviso explicativo.
     - Q3: A — Utilitário CLI em Python (`backend/scripts/create_admin.py`) com modo interativo seguro via `getpass` e modo com flags (`--username`, `--email`, `--password`, `--display-name`), suportando criação de novo admin ou promoção determinística de leitor existente por `@username` (`--promote`).
   - Todas as 30 tarefas de `tasks.md` (T001 a T030) executadas e marcadas como concluídas (`[x]`).
2. **Backend e Autorização RBAC:**
   - Dependência `require_admin` injetada em `AdminUser` com blindagem 403 Forbidden para leitores convencionais (`dependencies.py`).
   - Router administrativo `/api/admin/*` registrado em `main.py` com endpoints de listagem paginada (`/users`), métricas agregadas (`/stats`), suspensão com motivo (`/users/{id}/suspend`), reativação (`/users/{id}/reactivate`), alteração de papel (`/users/{id}/role`) e desconexão forçada de sessões (`/users/{id}/sessions/revoke-all`).
   - Salvaguardas anti-lockout rigorosas: proibição de auto-suspensão e proteção incondicional contra despromoção ou suspensão do último administrador ativo.
   - Script CLI `backend/scripts/create_admin.py` funcional e testado.
3. **Frontend e Experiência Administrativa (Vue 3 / TypeScript):**
   - Módulo `adminApi` e tipos TypeScript em `frontend/src/api/admin.ts` e `frontend/src/types/admin.ts`.
   - Painel `/admin` (`AdminView.vue`) com 5 cards de métricas agregadas, busca textual com debounce, filtros combinados por Status e Papel, paginação e feedback visual.
   - Tabela semântica `AdminUsersTable.vue` com indicadores de status, papel, métricas e botões de ação acessíveis.
   - Diálogo modal acessível `AdminConfirmModal.vue` com suporte WAI-ARIA, foco automático e alvos táteis mínimos de 44px.
   - Link de Administração no `App.vue` e navigation guard no `router/index.ts` blindando o acesso.
   - Zero emojis informais em todo o código-fonte, em total conformidade com `visual_system.test.mjs`.
4. **Validação e Suítes de Teste:**
   - 304 testes de backend passando (`pytest backend/tests`), incluindo 11 testes dedicados de ponta a ponta em `test_admin_and_rbac.py`.
   - 245 testes de frontend passando (`npm test`), incluindo suíte dedicada em `admin.test.mjs`.
   - Compilação e tipagem estrita do frontend (`npm run build` / `vue-tsc`) 100% aprovada sem erros.
5. **Documentação Técnica:**
   - Documento arquitetural criado em `caderno-leitura-0.1/docs/contexto/ADMINISTRACAO-RBAC.md` e sincronizado na raiz `docs/contexto/ADMINISTRACAO-RBAC.md`.

---

## Sessão: Implementação e Validação da Feature 09 — Notificações e Atividade Social (26/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/036-notificacoes-atividade-social/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/notifications-api.yaml`, `tasks.md`, `quickstart.md`).
   - Alinhamentos deliberados com o usuário:
     - Q1: A — Polling leve no cliente a cada 45s via `GET /api/notifications/unread-count` com revalidação imediata no foco da janela (`window.focus`), navegação de rotas e abertura de dropdown.
     - Q2: A — Ações rápidas de amizade diretamente no card da notificação com feedback inline imediato ("Amizade aceita" / "Solicitação recusada") sem sumiço abrupto do card.
     - Q3: A — Alertas institucionais administrativos criam registros individuais na tabela `Notification` para cada usuário ativo no momento do envio.
     - Purga automática periódica de notificações já lidas com mais de 60 dias (`read_at IS NOT NULL`).
   - Todas as 31 tarefas de `tasks.md` (T001 a T031) executadas e marcadas como concluídas (`[x]`).
2. **Backend e Modelo de Dados:**
   - Modelo relacional `Notification` com índices compostos `(user_id, read_at)` e `(user_id, created_at DESC)` em `app/models/notification.py`.
   - Migração Alembic `0018_add_notifications_table.py` criada e validada.
   - Serviço centralizado `notification_service.py` com criação resiliente com captura defensiva (FR-010), contagem de não lidas, listagem paginada, marcação individual e em lote como lida, broadcast administrativo e purga de 60 dias.
   - Integração com `friendship_service.py` disparando notificações automáticas para `friend_request` e `friend_accepted`.
   - Integração com `sharing_service.py` disparando notificações para `study_shared` com títulos canônicos e links para `/estudos/{id}` ou `/livro/{id}`.
   - Endpoints registrados em `routers/notifications.py` e rotas administrativas `/api/admin/notifications/broadcast` e `/api/admin/notifications/purge` em `routers/admin.py`.
   - Rotina de purga preventiva de notificações lidas integrada no ciclo de vida (`lifespan` em `main.py`) e CLI de manutenção (`app/services/maintenance.py purgar-notificacoes`).
3. **Frontend e Experiência do Leitor (Vue 3 / TypeScript):**
   - Tipos TypeScript estritos em `frontend/src/types/notifications.ts`.
   - Cliente de API `notificationsApi` em `frontend/src/api/notifications.ts` e métodos estendidos em `services/api.ts`.
   - Composable reativo `useNotifications` com polling de 45s, debounce no foco da aba e sincronização global.
   - Componente `NotificationItem.vue` com exibição de avatar/iniciais, data relativa amigável, ícones contextuais, links de navegação, ações rápidas de amizade com feedback inline e estilo visual de destaque por severidade para avisos da plataforma.
   - Componente `NotificationsDropdown.vue` com cabeçalho, indicador de pendências, marcação rápida de todas como lidas, abas de filtro ("Todas" / "Não lidas"), fechamento via Escape e clique externo, e conformidade rigorosa WAI-ARIA.
   - Botão de sino com badge numérico integrado na barra de navegação superior (`App.vue`).
   - Zero emojis informais em todo o código-fonte, em total conformidade com `visual_system.test.mjs`.
4. **Validação e Suítes de Teste:**
   - 314 testes de backend passando (`pytest backend/tests`), incluindo 9 testes dedicados de integração e autorização em `test_notifications.py` (313 passed, 1 skipped).
   - 251 testes de frontend passando (`npm test`), incluindo 6 testes dedicados em `notifications.test.mjs`.
   - Compilação e tipagem estrita do frontend (`npm run build` / `vue-tsc`) 100% aprovada sem erros.

---

## Sessão: Implementação e Validação da Feature 9.5 — Refatoração de Temas, Persistência e Correções Visuais (26/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/037-refatoracao-temas-visuais/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, `quickstart.md`).
   - Alinhamentos deliberados com o usuário:
     - Q1: B — Nomenclatura concisa e simplificada para os 5 temas preservados: Sépia (`pergaminho`), E-Ink (`e-ink`), Solarized (`solario`), Nord (`fiorde`) e Cyber (`voltagem`).
     - Q2: A — Tema claro padrão oficial assumido por Papel Fosco (`papel-fosco`, fundo `#f5f5f5`, texto `#333333`) após a exclusão de Porcelana.
     - Q3: A — Unificação de persistência com identificador nominal único em `localStorage` e na store, lido síncronamente antes de `app.mount('#app')`, erradicando a sobreposição de `theme_mode` genérico (`dark`/`light`).
   - Todas as 24 tarefas de `tasks.md` (T001 a T024) executadas e marcadas como concluídas (`[x]`).
2. **Catálogo de Temas e Paletas Minimalistas:**
   - Exclusão total dos 5 temas obsoletos: `porcelana`, `breu`, `vinil`, `sequoia`, `vespera`.
   - Adição e calibração completa dos 5 novos temas minimalistas de baixo contraste em `frontend/src/palettes.css`: `papel-fosco`, `noite-suave`, `cinza-neutro`, `grafite`, `monocromatico`.
   - Normalização e mapa de migração automática para legados em `appearance-bootstrap.js`.
3. **Persistência Síncrona e Prevenção de Reset (F5 e Navegação):**
   - Leitura imediata de preferências em `main.ts` antes de `createApp(App).use(router).mount('#app')`.
   - Remoção de valores padrão genéricos em `usePreferences.ts`, impedindo regressão de `data-theme`.
   - Persistência bidirecional unificada em `SettingsView.vue` comunicando `appearance` e `usePreferences`.
4. **Contenção Dimensional de Vetores (SVG) e Modais:**
   - Estado vazio de estudos compartilhados com contenção dimensional física (`max-width: 120px; max-height: 120px`).
   - Botão `.share-action` em `StudyView.vue` estruturado com `display: inline-flex; align-items: center; gap: 8px; white-space: nowrap` e ícone travado em `1.2em`.
   - Modal de exportação (`ExportModal.vue`) com inputs radio e checkbox fixados rigidamente em 24x24px sem sobreposição.
5. **Contraste Dinâmico e Herança de Tokens:**
   - `ExportModal.vue` padronizado nas variáveis canônicas de `palettes.css` (`--color-surface`, `--color-text`, `--color-muted`, `--color-border`, `--color-accent`).
   - Badges e menu dropdown de status de leitura (`StudyStatusBadge.vue`) calibrados para temas escuros e claros (WCAG AA).
   - Cabeçalhos colapsáveis (`GroupSection.vue`) adaptados com contraste dinâmico absoluto em fundos claros e escuros.
6. **Validação e Suítes de Teste:**
   - 314 testes de backend passando (`pytest backend/tests` / 313 passed, 1 skipped).
   - 262 testes de frontend passando (`npm test`), incluindo 11 novos testes dedicados em `theme_refactor.test.mjs`.
   - Compilação e tipagem estrita do frontend (`npm run build` / `vue-tsc`) 100% aprovada sem erros.
   - Zero emojis informais em todo o código-fonte, em total conformidade com `visual_system.test.mjs`.
---

## Sessão: Implementação e Validação da Feature 10 — Segurança, Auditoria, Ciclo de Vida da Conta e Google OAuth (27/09/2026)

### Evidências Verificadas nesta Rodada
1. **Especificação, Arquitetura e Contratos (Spec Kit):**
   - Ciclo formal Spec Kit completado para `specs/039-seguranca-auditoria-conta/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/`, `tasks.md`, `quickstart.md`).
   - Alinhamentos deliberados com o usuário:
     - Q1: B — Reativação de conta exige confirmação explícita no login. Login de conta desativada retorna HTTP 403 com `{code: "ACCOUNT_DEACTIVATED", message: "..."}`, disparando modal de reativação que chama `POST /api/account/reactivate`.
     - Q2: A — `DELETE /api/account` executa purga física transacional em cascata no SQLite eliminando todos os livros, capítulos, estudos, relações, amizades, permissões, perfil e usuário sem deixar registros órfãos.
     - Q3: A — Exportação em ZIP organiza pastas `[Livro]/[Capítulo]/[Estudo].md` com metadados Frontmatter e arquivo `dados_acervo.json` na raiz.
     - Google OAuth: Suporte a Login com o Google prático sem necessidade de senha local (OAuth 2.0 Web redirect `GET /api/auth/google/login` -> `GET /api/auth/google/callback` e GIS com ID token), auto-associando por e-mail verificado ou criando usuário sem senha.
   - Todas as 43 tarefas de `tasks.md` (T001 a T043) executadas e marcadas como concluídas (`[X]`).
2. **Proteção contra Força Bruta e Enumeração (OWASP):**
   - `InMemoryRateLimiter` com janela deslizante de 5 tentativas a cada 5 minutos por IP e chave em endpoints sensíveis (`/api/auth/login`, `/api/auth/register`, `/api/auth/google`), respondendo com `HTTP 429` e cabeçalho `Retry-After`.
   - Bloqueio progressivo de conta por tentativas incorretas (`failed_login_attempts`, `locked_until`).
   - Padronização rigorosa de mensagens contra enumeração de contas (`"Credenciais inválidas."` unificado para usuário inexistente e senha incorreta).
   - Tratamento defensivo de erro 429 no store de autenticação do frontend com feedback amigável ao leitor.
3. **Google OAuth 2.0 Web & GIS:**
   - Geração de URL com `state` anti-CSRF e troca de código no backend (`google_auth_service.py`).
   - Endpoints `GET /api/auth/google/login` e `GET /api/auth/google/callback` em `auth.py`.
   - Provisionamento automático de novos leitores Google sem exigência de senha local e vínculo seguro a e-mail verificado.
   - Componente `GoogleSignInButton.vue` refinado com fallback redirect e integrado com destaque nas telas de login (`LoginView.vue`) e cadastro (`RegisterView.vue`).
4. **Trilha de Auditoria Estruturada e Sem Segredos (`AuditLog`):**
   - Modelo relacional `AuditLog` e migração Alembic `0019_add_audit_logs_and_user_lifecycle.py`.
   - Serviço central de auditoria (`audit_service.py`) com filtro recursivo sanitizador que elimina segredos (`password`, `token`, `secret`, `credential`, `authorization`).
   - Registro de eventos em autenticação local, Google, alteração de papéis, suspensões e exportações.
   - Endpoint administrativo paginado e filtrado `GET /api/admin/audit-logs`.
5. **Ciclo de Vida da Conta e Portabilidade (LGPD):**
   - Endpoints `POST /api/account/deactivate`, `POST /api/account/reactivate`, `DELETE /api/account` e `GET /api/account/export`.
   - Modais Vue 3: `ReactivateAccountModal.vue`, `DeactivateAccountModal.vue`, `DeleteAccountModal.vue` com WAI-ARIA, confirmação digitada do identificador `@username` e alvos táteis de 44px.
   - Botão e rotina de compilação sob demanda do acervo consolidado em ZIP na tela de ajustes (`SettingsView.vue`).
6. **Validação e Suítes de Teste:**
   - 326 testes de backend passando (`pytest backend/tests` / 326 passed, 1 skipped).
   - 282 testes de frontend passando (`npm test`), incluindo 7 testes dedicados em `security_lifecycle.test.mjs`.
   - Compilação e tipagem estrita do frontend (`npm run build` / `vue-tsc`) 100% aprovada sem erros.
   - Preservação absoluta do banco de dados local de produção (`backend/data/caderno.db`).

---

## Status da Versão 0.5

Com a conclusão da Feature 10 (F10), **todas as dez features do Roadmap 0.5 (F01 a F10) estão 100% implementadas, testadas e aprovadas**:
- F01: Base Multiusuário e Isolamento de Dados
- F02: Autenticação de Sessões e Gestão de Dispositivos
- F03: Edição Avançada do Acervo e Modais
- F04: Relações Semânticas entre Estudos e Grafo
- F05: Perfil Público, Descoberta e Avatar
- F06: Amizades, Interações Sociais e Privacidade
- F07: Dashboard 2.0 e Cockpit de Estudos
- F08: Árvore Hierárquica e Navegação de Estudos
- F09 / F09.5: Notificações, Atividade Social, Refatoração de Temas e Correções Visuais
- F10: Segurança, Auditoria, Ciclo de Vida da Conta e Google OAuth

---

## Sessão: Implementação da Feature F0.6.10 (03/10/2026)

### Evidências Verificadas nesta Rodada
1. **Feature Concluída:**
   - Feature: `049-seguranca-auth-infraestrutura` (Feature F0.6.10 — Segurança de Autenticação, Abuso e Infraestrutura).
   - Diretório: `specs/049-seguranca-auth-infraestrutura/`.
   - Todas as 18 tarefas de `tasks.md` (T001 a T018) executadas e marcadas como concluídas (`[x]`).
2. **Mitigação de Força Bruta e Rate Limiting Volumétrico (US1):**
   - Rastreador em memória `AuthFailureTracker` implementado em `app/core/rate_limiter.py`.
   - Bloqueio temporário de 60 segundos por IP após 5 falhas consecutivas de credenciais em 1 minuto, com resposta `HTTP 429` e cabeçalho `Retry-After: 60`.
   - Cota volumétrica unificada de 30 requisições por minuto nos endpoints de autenticação (`CADERNO_AUTH_MAX_ATTEMPTS_PER_MINUTE`).
   - Interceptor defensivo no frontend (`api.ts`) tratando `RateLimitApiError` com extração do cabeçalho `Retry-After`.
3. **Governança Adaptativa de Cookies de Sessão e Revogação no Servidor (US2):**
   - Helper `resolve_cookie_secure` em `session_service.py` atualizado para detectar tráfego seguro sob proxies e Cloudflare Tunnel (`X-Forwarded-Proto: https`, `CF-Visitor: {"scheme":"https"}`), garantindo `Secure=True` em HTTPS e mantendo compatibilidade com `localhost` HTTP puro.
   - Cookies com diretivas estritas `HttpOnly` e `SameSite=Lax`.
   - Invalidação atômica e redundante de sessão no banco SQLite no logout (remoção pelo `current_session_id` e pelo `token_hash` do cookie), prevenindo reaproveitamento de tokens.
   - Geração de novos tokens opacos a cada login bem-sucedido, prevenindo fixação de sessão.
4. **Resolução Resiliente de IP e Proteção de Recursos Privados/RBAC (US3):**
   - Extração padronizada de IP do cliente em `get_client_ip`, priorizando `CF-Connecting-IP`, `X-Forwarded-For` e aplicando sanitização de portas e sintaxe de IPv4/IPv6.
   - Centralização da extração de IP nos routers `auth.py` e `account.py`.
   - Endpoints de infraestrutura (`/api/backup`, `/api/backup/bundle`, `/api/backup/restore`) estritamente protegidos por RBAC exigindo permissão administrativa (`AdminUser`).
5. **Validação e Suítes de Teste:**
   - 420 testes de backend aprovados (`pytest backend/tests` / 420 passed, 1 skipped).
   - 353 testes de frontend aprovados (`npm test` / 353 passed).
   - Compilação de produção do frontend (`npm run build`) concluída com sucesso.
   - Preservação estrita e integridade do banco de produção (`backend/data/caderno.db`), com testes operando hermeticamente em diretórios temporários (`tmp_path`).
6. **Commit Atômico:**
   - Commit `ce87e88`: `feature — segurança de autenticação, abuso e infraestrutura`.

---

## Sessão: Planejamento Arquitetural do Roadmap 0.7 (03/10/2026)

### Evidências Verificadas nesta Rodada
1. **Elaboração Canônica do Roadmap 0.7:**
   - Documento oficial criado em `docs/contexto/ROADMAP-0.7.md`.
   - Escopo delimitado e estruturado em exatamente **15 features (F 0.7.1 a F 0.7.15)**, distribuídas em três categorias:
     - *Refinamento e Correção de UX:* F 0.7.1 (Header Actions), F 0.7.2 (Mobile Touch & Micro-Toast), F 0.7.3 (Floating Toolbar Dinâmica), F 0.7.9 (Refinamento do Editor & Ícones).
     - *Reestruturação e Diferenciação das 5 Views:* F 0.7.4 (Grid View / Reconhecimento Visual), F 0.7.5 (List View / Busca & Comparação), F 0.7.6 (Tree View / Hierarquia), F 0.7.7 (Map View / Grafo Relacional), F 0.7.8 (Canvas View / Pensamento Espacial).
     - *Novas Capacidades Cognitivas de Estudo:* F 0.7.10 (Central de Revisão), F 0.7.11 (Biblioteca de Highlights), F 0.7.12 (Backlinks & Menções), F 0.7.13 (Inbox de Capturas), F 0.7.14 (Sessões de Estudo), F 0.7.15 (Templates de Estudo).
2. **Análise Técnica Exaustiva (19 Seções por Feature):**
   - Cada uma das 15 features detalhada com os 19 tópicos obrigatórios (Objetivo, Problema atual, Experiência desejada, Componentes afetados, Backend, Banco de dados, API, Dependências, Regras de negócio, Estados e comportamentos, Desktop, Mobile, Acessibilidade, Persistência, Migrações, Riscos técnicos, Riscos de UX, Critérios de aceitação, O que explicitamente NÃO faz parte).
3. **Decisões Arquiteturais Fundamentais:**
   - Diferenciação inequívoca de responsabilidades entre as 5 visualizações (`Grid`, `List`, `Tree`, `Map`, `Canvas`).
   - Reutilização da infraestrutura do modelo `StudyHighlight` para a Central de Revisão e Sessões de Estudo, prevenindo tabelas ou subsistemas paralelos redundantes.
   - Separação estrita entre Relações Semânticas formais (`study_relations`), Menções/Backlinks textuais (`study_mentions`) e nós espaciais do Canvas.
4. **Governança e Estado das Features:**
   - **F 0.7.1 a F 0.7.15 estão estritamente NÃO INICIADAS.**
   - Nenhuma linha de código foi implementada antecipadamente.
5. **Próximos Passos:**
   - Iniciar o ciclo formal do Spec Kit para a primeira fatia de entrega: **Feature F 0.7.1** (`speckit-specify F 0.7.1`).

---

## Sessão: Implementação da Feature F 0.7.1 (03/10/2026)

### Evidências Verificadas nesta Rodada
1. **Feature Concluída:**
   - Feature: `050-ergonomia-header-actions` (Feature F 0.7.1 — Hierarquia e Ergonomia de Header Actions no Leitor).
   - Diretório: `specs/050-ergonomia-header-actions/`.
   - Todas as 18 tarefas de `tasks.md` (T001 a T018) executadas e marcadas como concluídas (`[x]`).
2. **Componente Modular Reutilizável (`DropdownMenu.vue`):**
   - Criado `frontend/src/components/ui/DropdownMenu.vue` e `frontend/src/types/dropdown.ts`.
   - Suporte completo a WAI-ARIA Menu (`role="menu"`, `role="menuitem"`, `aria-haspopup="menu"`, `:aria-expanded`).
   - Navegação cíclica por teclado (`ArrowDown`, `ArrowUp`, `Home`, `End`) com foco dinâmico.
   - Detecção de clique externo (`pointerdown`) e fechamento defensivo com `Escape`.
   - Contenção de propagação de eventos (`stopPropagation`) prevenindo interferência com os atalhos de Active Recall do leitor.
3. **Hierarquia Editorial no Desktop (`StudyView.vue`):**
   - Ação primária "Editar estudo" com destaque visual proeminente (`button primary`).
   - Ação de colaboração "Compartilhar" preservada ao lado do botão primário quando `canEdit === true`.
   - Ferramentas utilitárias secundárias ("Histórico de versões", "Exportar estudo", "Mover para a lixeira") agrupadas de forma limpa no menu suspenso `•••`.
   - Opção "Mover para a lixeira" estilizada com variante semântica de perigo (`danger-item`).
4. **Ergonomia e Responsividade Mobile (`StudyView.vue`):**
   - Breadcrumb em telas estreitas (< 640px) colapsa no botão inteligente de retorno `← Voltar ao capítulo` com truncamento defensivo, poupando espaço vertical.
   - Barra de ações compactada em linha única rígida (`flex-wrap: nowrap`), impedindo quebras e sobreposições.
   - No celular (< 768px), o cabeçalho expõe diretamente apenas "Editar" (compacto) e o menu `•••`, mantendo "Compartilhar" dentro do menu dropdown.
   - Dimensões de toque estritamente respeitando o mínimo de 44x44px em todos os elementos interativos móveis (WCAG 2.1 Critério 2.5.5).
5. **Modo Somente Leitura e Visualização de Visitante:**
   - Para estudos compartilhados sem permissão de edição (`canEdit === false`), ações mutáveis ("Editar estudo", "Compartilhar", "Mover para a lixeira") são omitidas defensivamente, exibindo apenas "Exportar estudo".
6. **Validação e Suítes de Testes:**
   - 420 testes de backend passando (`pytest backend/tests` / 420 passed, 1 skipped).
   - 364 testes de frontend passando (`npm test` / 364 passed), incluindo novos testes unitários e de integração em `dropdown_menu.test.mjs` e `study_header_actions.test.mjs`.
   - Compilação estrita e build de produção (`npm run build` / `vue-tsc`) concluídos sem nenhum erro de tipagem.
   - Preservação estrita e integridade do banco de produção (`backend/data/caderno.db`).




---

## Sessão: Implementação da Feature F 0.7.2 (03/10/2026)

### Evidências Verificadas nesta Rodada
1. **Feature Concluída:**
   - Feature: `051-mobile-toque-microtoast` (Feature F 0.7.2 — Responsividade Mobile, Toque Nativo e Micro-Toast de Ferramentas).
   - Diretório: `specs/051-mobile-toque-microtoast/`.
   - Todas as 17 tarefas de `tasks.md` (T001 a T017) executadas e marcadas como concluídas (`[x]`).
2. **Seleção de Palavra por Duplo Toque e Tolerância a Rolagem (`useTextSelection.ts`):**
   - Implementado rastreamento tátil com tolerância a micro-deslocamentos de rolagem (`isScrolling = Math.hypot(dx, dy) > 15px`).
   - Algoritmo de duplo toque móvel calibrado (`intervalo < 320ms`, `distância < 15px`).
   - Resolução de limites de palavras acentuadas em português (`findWordBoundaries`) e expansão atômica de seleção (`expandRangeToWord`).
   - Cobertura completa de testes unitários em `frontend/tests/mobile_touch_selection.test.mjs`.
3. **Barra Mobile de Ícones Puros de 44x44px (`FloatingActionsToolbar.vue`):**
   - Ocultação de legendas de texto longas no celular (`.is-mobile .toolbar-btn .btn-text { display: none; }`), reduzindo a largura da barra e eliminando overflow horizontal.
   - Botões com alvos de toque estritamente respeitando o mínimo de 44x44px (WCAG 2.1 AA) e ícones centralizados de 22x22px.
   - Paleta de cores de marca-texto com círculos ampliados para 36x36px e espaçamento confortável.
   - Emissão do evento informativo `@tool-selected` para sincronização com o sistema de feedback.
   - Preservação integral do layout desktop com texto + ícone para viewports ≥ 768px.
4. **Mecanismo de Micro-Toast no Topo do Leitor (`useFloatingToast.ts` e `StudyView.vue`):**
   - Criado composable `useFloatingToast.ts` com gerenciamento de estado reativo e cancelamento atômico de timers.
   - Exibição de micro-toast posicionado no topo da área ativa de leitura (`top: 1rem; left: 50%; transform: translateX(-50%)`) com `pointer-events: none` absoluto.
   - Duração exata de 1.8 segundos (1800ms) com animação suave de fade-out de 250ms e suporte a `prefers-reduced-motion`.
   - Disparo instantâneo com mensagens canônicas para cada ferramenta ("Destaque aplicado", "Cor alterada", "Adicionar anotação", "Anotação salva", "Citação copiada", "Trecho ocultado para revisão", "Criar pergunta", "Pergunta cadastrada").
   - Acessibilidade para leitores de tela com `role="status"` e `aria-live="polite"`.
5. **Validação e Suítes de Testes:**
   - 420 testes de backend passando (`pytest backend/tests` / 420 passed, 1 skipped).
   - 381 testes de frontend passando (`npm test` / 381 passed), incluindo novos testes em `floating_toast.test.mjs`, `mobile_touch_selection.test.mjs` e `mobile_toolbar_actions.test.mjs`.
   - Compilação de produção e checagem de tipos estritos (`npm run build` / `vue-tsc -b && vite build`) concluídos com sucesso (código 0).
   - Proteção absoluta do acervo e zero alterações no banco de produção.
6. **Próximos Passos:**
   - Commit atômico da Feature F 0.7.2: `git commit -m "feature — responsividade mobile, toque nativo e micro-toast de ferramentas"`.
   - Prosseguir para a Feature F 0.7.3: *Floating Actions Toolbar Dinâmica e Menos Clumsy* (`speckit-specify F 0.7.3`).

---

## Sessão: Implementação da Feature 080 (F0.8.14 — 12/10/2026)

### Evidências Verificadas nesta Rodada
1. **Feature Concluída:**
   - Feature: `080-visualizacoes-e-destaques-moveis` (F0.8.14 — Visualizações Móveis e Responsividade de Destaques).
   - Diretório: `specs/080-visualizacoes-e-destaques-moveis/`.
   - Todas as 22 tarefas de `tasks.md` (T001 a T022) executadas e marcadas como concluídas (`[x]`).
2. **Biblioteca de Destaques sem Transbordamento e com Navegação Inferior Íntegra (US1):**
   - Eliminada a rolagem horizontal indesejada (`scrollWidth === clientWidth`) em 320px, 375px, 390px, 430px e 767px em `/destaques`.
   - Reorganizada a barra primária de filtros em `HighlightFilterToolbar.vue` com `flex-wrap: wrap`, campo de busca em largura total (100%) no mobile e quebra harmoniosa do alternador de modo e gatilho de filtros.
   - Contenção rigorosa de largura (`max-width: 100%; box-sizing: border-box; overflow-x: hidden;`) e padding inferior canônico (`padding-bottom: calc(var(--mobile-nav-offset, 56px) + 1.5rem);`) em `HighlightsLibraryView.vue`, impedindo colisão com a barra inferior móvel (`MobileTabBar`).
   - Paginação com `flex-wrap: wrap` e alvos mínimos de 44x44px.
   - Micro-toast posicionado com `bottom: calc(var(--mobile-nav-offset, 56px) + 1rem);`.
   - Truncamento e quebra flexível de títulos e ações em `HighlightCard.vue`.
3. **Navegação Tátil e Lista Semântica no Mapa de Estudos (US2):**
   - Handlers multitoque (`touchstart`, `touchmove`, `touchend`, `touchcancel`) no SVG para pan contínuo (1 dedo) e pinch zoom contínuo (2 dedos) restrito ao intervalo canônico de 0.5 a 2.5.
   - Alternador móvel entre exibição em Grafo e Lista Semântica de Relações (`mobile-map-view-mode`).
   - Lista semântica móvel de relações com ações táteis explícitas de inversão, edição e desvinculação com botões >= 44x44px.
4. **Desbloqueio de Rolagem e Compactação no Canvas de Estudos (US3):**
   - Aplicado `touch-action: pan-y;` sob `@media (max-width: 767px)` no contêiner `.canvas-viewport`, permitindo rolagem vertical nativa da página sem bloqueios.
   - Ferramentas secundárias da `CanvasToolbar.vue` compactadas com menu suspenso móvel em telas < 1024px.
5. **Acessibilidade Tátil e Hierarquia na Árvore de Estudos (US4):**
   - Ocultação de `.tree-drag-handle` sob `@media (pointer: coarse)`.
   - Menu contextual tátil (`.mobile-menu-toggle-btn`) como canal primário com botões de 44x44px.
   - Compressão de margens de indentação em nós aninhados sob `@media (max-width: 768px)` em `StudyTreeView.vue` e `StudyTreeNodeItem.vue`.
6. **Validação e Suítes de Testes:**
   - 458 testes de backend passando (`pytest` / 458 passed, 1 skipped).
   - 618 testes de frontend passando (`npm test` / 618 passed), incluindo suíte dedicada em `tests/feature-080-mobile-views-highlights.test.mjs`.
   - Compilação estrita e build de produção (`npm run build` / `vue-tsc -b && vite build`) concluídos com sucesso (código 0).
   - Zero presença de emojis em código ou documentação.
   - Proteção absoluta do acervo e zero alterações no banco de produção.
7. **Versionamento Git:**
   - Commit atômico criado na convenção 1 Feature = 1 Commit: `feature — visualizacoes moveis e biblioteca de destaques`.

---

## Sessão: Implementação da Feature 081 (F0.8.15 — 12/10/2026)

### Evidências Verificadas nesta Rodada
1. **Feature Concluída:**
   - Feature: `081-regressao-responsiva` (F0.8.15 — Bateria Completa de Regressão e Consolidação do Roadmap de Responsividade).
   - Diretório: `specs/081-regressao-responsiva/`.
   - Todas as 18 tarefas de `tasks.md` (T001 a T018) executadas e marcadas como concluídas (`[x]`).
2. **Matriz Completa de Rotas × Viewports sem Transbordamento (US1):**
   - 100% das 25 rotas mapeadas de `src/router/index.ts` validadas contra as 8 viewports normativas (320px, 375px, 390px, 430px, 767px, 768px, 1024px, 1440px) e no modo paisagem móvel (844×390px).
   - Ausência absoluta de transbordamento horizontal (`scrollWidth === clientWidth`).
   - Token `--mobile-nav-offset` formalizado em `:root` (0px no desktop) e `@media (max-width: 767px)` (`calc(56px + env(safe-area-inset-bottom, 0px))`), garantindo compensação canônica para elementos flutuantes e fixos.
3. **Auditoria e Fechamento dos 19 Problemas Históricos (P-01 a P-19) (US2):**
   - 19 de 19 problemas (P-01 a P-19) auditados e com encerramento formal ratificado:
     - P-01 e P-02: Shell móvel com 5 colunas e testes sobre classes físicas reais.
     - P-03: `ShareModal.vue` sem Tailwind residual e com tokens semânticos.
     - P-04 e P-05: Mapa de Estudos com pan/pinch e lista semântica alternativa.
     - P-06 e P-07: Canvas de Estudos com `touch-action: pan-y` e toolbar compacta.
     - P-08: Árvore de Estudos sem drag em `pointer: coarse` e com indentação comprimida.
     - P-09: Dropdown de notificações contido em telas ≤ 430px.
     - P-10: Elementos fixos e rodapés respeitando `--mobile-nav-offset`.
     - P-11: Limites canônicos de breakpoints unificados (767px mobile, 768px tablet/desktop).
     - P-12: Palco de estudos utilizando Container Query `@container study-stage`.
     - P-13: App.vue expurgado de regras scoped obsoletas/mortas.
     - P-14: AdminUsersTable.vue com modo de cartões para mobile.
     - P-15: Grids fluidos com `minmax(min(..., 100%), 1fr)` sem estouro em 320px.
     - P-16: Modais com altura flexível via `dvh`.
     - P-17: BookView.vue com recolhimento de gaveta no mobile.
     - P-18: Efeitos hover protegidos com `pointer: fine`.
     - P-19: Botões de ação globais com `white-space: nowrap` e `flex-shrink: 0`.
4. **Suíte de Testes-Guarda Automatizados (US3):**
   - Criada a suíte `tests/feature-081-responsive-regression.test.mjs` com 24 testes automatizados em `node --test` executando em ~20ms.
   - Validações de alvos táteis mínimos de 44x44px (WCAG 2.1 AA) e limites de breakpoints.
   - Ratificação da infraestrutura leve de testes nativos sem dependências pesadas de navegadores headless (Playwright/Puppeteer).
5. **Protocolo de Homologação Física e Encerramento (US4):**
   - `quickstart.md` detalhado com 5 cenários passo a passo para testes dinâmicos em aparelhos físicos sob rede local ou Tailscale.
   - Marco de Responsividade Móvel (Features 076 a 081 / F0.8.11 a F0.8.15) formalmente consolidado e encerrado.
6. **Validação Completa das Suítes:**
   - 458 testes de backend passando (`pytest` / 458 passed, 1 skipped).
   - 642 testes de frontend passando (`npm test` / 642 passed, 0 failed), incluindo todos os 24 testes de regressão da Feature 081.
   - Build e checagem de tipos estritos (`npm run build` / `vue-tsc -b && vite build`) concluídos com sucesso (código 0).
   - Conformidade estrita de ZERO emojis em todo o código e documentação.
   - Proteção absoluta do acervo e zero alterações no banco de produção.
7. **Próximos Passos:**
   - Commit atômico da Feature 081: `git commit -m "feature — regressao e consolidacao responsiva"`.

---

## Sessão: Remoção Permanente de MapView, CanvasView e TreeView (12/10/2026)

### Evidências Verificadas nesta Rodada
1. **Decisão de Arquitetura e Simplificação do Frontend:**
   - Remoção permanente das visualizações experimentais/complexas de estudos: **MapView** (`StudyMapView.vue`), **CanvasView** (`StudyCanvasView.vue`) e **TreeView** (`StudyTreeView.vue`).
   - Manutenção estrita das duas visualizações canônicas e estáveis que estão plenamente funcionais: **Grade** (`StudyGridView.vue`) e **Lista** (`StudyListView.vue`).
2. **Arquivos e Diretórios Removidos:**
   - Componentes excluídos:
     - `StudyMapView.vue`, `StudyCanvasView.vue`, `StudyTreeView.vue`, `StudyTreeNodeItem.vue`
     - Subpastas completas: `src/components/views/canvas/` e `src/components/views/map/`
   - Composables excluídos:
     - `useStudyHierarchy.ts`, `useMapLayout.ts`, `useCanvasNodes.ts`, `useCanvasConnections.ts`, `useCanvasSelection.ts`, `useCanvasViewport.ts`, `useCanvasFrames.ts`, `useSmartSnapping.ts`
   - Suítes de testes descontinuadas (14 arquivos):
     - `canvas-a11y.test.mjs`, `canvas-frames.test.mjs`, `canvas-minimap.test.mjs`, `canvas-nodes.test.mjs`, `canvas-relations.test.mjs`, `canvas-snapping.test.mjs`, `canvas-viewport.test.mjs`, `study_canvas_view.test.mjs`
     - `study-map.test.mjs`, `study_map_view.test.mjs`
     - `study-tree-a11y.test.mjs`, `study-tree-dnd.test.mjs`, `study-tree.test.mjs`, `study_tree_view.test.mjs`
3. **Ajustes de Tipagem e Preservação da Resiliência:**
   - `types.ts`: `StudyViewMode` restrito a `'grid' | 'list'`; `STUDY_VIEW_OPTIONS` contém apenas Grade e Lista.
   - `types/preferences.ts`: `PreferredViewMode` restrito a `'grid' | 'list'`.
   - `useViewPreference.ts`: `VALID_MODES` restrito ao conjunto `{'grid', 'list'}` com sanitização e fallback automático e silencioso para `'grid'` caso valores legados persistam em `localStorage`.
   - `BookView.vue`: Removidos imports e mapeamentos de renderizadores dinâmicos para árvore, mapa e canvas. Apenas Grade e Lista são registradas. O `ViewSwitcher.vue` renderiza apenas as 2 opções ativas.
4. **Validação Completa das Suítes:**
   - 458 testes de backend passando (`pytest` / 458 passed, 1 skipped).
   - 558 testes de frontend passando (`npm test` / 558 passed, 0 failed).
   - Compilação estrita e build de produção (`npm run build` / `vue-tsc -b && vite build`) concluídos com sucesso (código 0).
   - Zero presença de emojis em código ou documentação.
   - Proteção absoluta do acervo e zero alterações no banco de produção.
5. **Versionamento Git:**
   - Commit atômico: `remover mapview, canvasview e treeview`.

---

## Sessão: Correções Visuais e Responsividade do Leitor (12/10/2026)

### Evidências Verificadas nesta Rodada
1. **Cabeçalho Compacto e Alinhado na Página de Estudos (`StudyView.vue`):**
   - Eliminados `border-top` e `padding-top: 0.75rem` em `.header-actions`, removendo a faixa artificial que inflava a altura vertical em dispositivos móveis.
   - Reduzido `gap` de `0.875rem` para `0.5rem` e `margin-bottom` de `1.25rem` para `0.875rem` em `.page-header.reader-heading`.
   - Reorganizadas as ações em `.header-actions` com `justify-content: flex-start`, `flex-wrap: wrap` e alinhamento natural à esquerda logo abaixo de `.reader-meta-row`.
   - Preservado o divisor `.header-actions-divider` (`display: block; width: 1px; height: 20px; margin: 0 0.125rem;`) separando ações comuns da ação destrutiva de exclusão.
   - Botão de lixeira agrupado naturalmente com `margin-left: 0` junto ao divisor, eliminando o isolamento forçado na ponta direita.
   - Preservados os alvos táteis mínimos de 44x44px e o layout desktop original em telas >= 769px.

2. **Modal de Compartilhamento Descompactado no Mobile (`ShareModal.vue`):**
   - Corrigida a compressão severa da opção de visibilidade (`.share-visibility-option`) no celular garantindo `width: 100%`, `box-sizing: border-box` e `min-width: 0`.
   - Botão de rádio (`.share-radio-input`) protegido com `flex-shrink: 0`, dimensões estáveis de 1.125rem e alinhamento vertical harmonioso.
   - Contêiner de texto (`.share-option-text`) com `flex: 1 1 auto; min-width: 0` e quebra natural de palavras (`overflow-wrap: break-word; word-break: normal;`), preservando títulos e descrições legíveis sem quebras desnecessárias.
   - Linha de link (`.share-input-row`) com `.share-link-input` em `min-width: 0; width: 100%` e botão `.share-copy-btn` com `flex-shrink: 0; white-space: nowrap`.
   - Media query `@media (max-width: 640px)` compactando o padding do backdrop para `0.5rem`, card com altura dinâmica `calc(100dvh - 1rem)` e padding interno do body ajustado para `1rem`.

3. **Alinhamento do Histórico de Versões em Telas Maiores (`StudyHistoryModal.vue` e `StudyDiffViewer.vue`):**
   - Centralização consistente e harmoniosa de `.empty-state` e `.state-loading` dentro da área modal com `flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center;`, eliminando o deslocamento para o topo com vazio inferior.
   - Botões de alternância de abas (`.tab-toggle button`) e botão de restauração (`.restore-button`) com `display: inline-flex; align-items: center; justify-content: center; text-align: center;`.
   - Seção inalterada de diff (`.section-diff-empty` em `StudyDiffViewer.vue`) com `text-align: center; display: flex; align-items: center; justify-content: center;`, centralizando a mensagem explicativa dentro do card de diff em telas maiores.
   - Pílula de status (`.section-status-badge`) e badges de versão (`.current-badge`, `.summary-badge`) com alinhamento centralizado explícito.

4. **Validação Completa das Suítes:**
   - 567 testes de frontend passando (`npm test` / 567 passed, 0 failed), incluindo nova suíte dedicada em `tests/study_responsive_fixes.test.mjs`.
   - Compilação estrita e build de produção (`npm run build` / `vue-tsc -b && vite build`) concluídos com sucesso (código 0).
   - Zero presença de emojis em código ou documentação.
   - Proteção absoluta do acervo e zero alterações no banco de produção.

---

## Sessão: Correções de Layout, Contraste e Espaçamento Mobile (12/10/2026)

### Evidências Verificadas nesta Rodada
1. **Dropdown de Status e Contraste Adaptativo nos 10 Temas:**
   - Adicionados tokens semânticos canônicos (`--color-status-rascunho-text`, `--color-status-estudo-text`, `--color-status-revisado-text`, `--color-status-concluido-text` e respectivas bordas) em `palettes.css` para os 10 temas oficiais do Leitorum (`papel-fosco`, `noite-suave`, `cinza-neutro`, `grafite`, `monocromatico`, `pergaminho`, `e-ink`, `solario`, `fiorde`, `voltagem`).
   - `StudyStatusBadge.vue` atualizado para consumir esses tokens dinâmicos, garantindo conformidade WCAG AA/AAA (texto claro em fundos escuros, texto escuro em fundos claros) tanto na Grid View quanto na List View.
   - O ícone de status ativo (`.current-check-icon`) herda a cor do status em estudo com alto contraste.
   - Implementado cálculo dinâmico de viewport (`opensUpward`) para abrir o dropdown para cima caso o espaço inferior seja menor que 185px.

2. **Prevenção de Clipping na List View (`StudyListView.vue`):**
   - Garantido `overflow: visible` nos contêineres `.study-tabular-list`, `.col-status` e `.study-row-item`.
   - Implementado rastreamento de dropdown aberto (`activeDropdownStudyId` via evento `@toggle-open`) e classe `.has-dropdown-open` com `z-index: 200`, elevando o stacking context da linha ativa e impedindo que linhas inferiores cortem o menu de status.

3. **Alinhamento do Cabeçalho da Lista e Ícone de Ordenação (`StudyListView.vue`):**
   - O ícone SVG de ordenação (`.sort-indicator`) agora herda dinamicamente a cor da coluna com `stroke: currentColor; color: currentColor; display: inline-flex;`, eliminando a invisibilidade do indicador em qualquer tema.
   - Grade tabular (`grid-template-columns`) reorganizada de forma proporcional (`minmax(180px, 3fr) minmax(125px, 1.2fr) minmax(130px, 1.5fr) minmax(105px, 1fr) minmax(115px, 1fr) 52px`) para distribuição harmônica em monitores widescreen.
   - Células e cabeçalhos de seções e ações (`.col-sections`, `.col-actions`) centralizados vertical e horizontalmente em harmonia com os dados.

4. **Compactação de Espaçamentos Excessivos no Mobile (`/livros` e `/livros/.../estudos`):**
   - Em `BookView.vue` (`@media (max-width: 768px)`): redefinidos `.studies-header-bar` com `justify-content: flex-start; gap: 0.5rem; margin-bottom: 0.5rem;`, `.studies-header-bar > div:first-child` com `flex: initial;`, `.studies-area` com `height: auto; min-height: 0; padding: 0.75rem;` e `.book-split-layout` com `min-height: 0; margin-top: 0.75rem;`, eliminando completamente o espaço em branco exagerado entre o título do capítulo e a barra de controles.
   - Em `StudyView.vue` (`@media (max-width: 768px)`): `.page-header.reader-heading` ajustado com `justify-content: flex-start; gap: 0.5rem; margin-bottom: 0.875rem;`, `.reader-heading-main` com `flex: initial; margin-bottom: 0;` e `.header-actions` com `margin-top: 0.25rem; margin-bottom: 0;`, eliminando o vão entre a badge de status e as ações.

5. **Validação Completa das Suítes:**
   - 458 testes de backend passando (`pytest` / 458 passed, 1 skipped).
   - 575 testes de frontend passando (`npm test` / 575 passed, 0 failed), incluindo nova suíte em `tests/study_layout_and_contrast_fixes.test.mjs`.
   - Build de produção (`npm run build` / `vue-tsc -b && vite build`) concluído com sucesso (código 0).
   - Zero presença de emojis em código ou documentação.
   - Proteção estrita do banco de produção (`backend/data/caderno.db` intocado).

---

## Sessão: Feature 086 — Digitalizar Caderno como Estudo (27/10/2026)

Feature avulsa, pedida pelo usuário, fora do Roadmap 0.9. O estado das features da 0.9 não muda. Ciclo Spec Kit
completo, com aprovação a cada artefato: [`specs/086-digitalizar-caderno-estudo/`](../../specs/086-digitalizar-caderno-estudo/spec.md).

### O que foi entregue
1. **Motor de leitura** (`motor/`):
   - pipeline do ADR-008 do `document-intelligence/` com o leitor PP-OCRv6 (Apache-2.0);
   - ambiente próprio `motor/.venv`, instalação opcional por `instalar.py --motor`;
   - um processo por página;
   - modelos conferidos por SHA-256 e leitor só com licença `VERIFIED`;
   - limiar de linha incerta em 0,75.
2. **Backend:**
   - `GET /api/digitize/status` e `POST /api/digitize/preview`, sem migração e sem acesso ao banco;
   - um pedido por vez, recusa com menos de 2 GB livres, tempo limite de 120 s;
   - cancelamento quando o cliente desiste;
   - temporários sempre apagados.
3. **Frontend:**
   - `/digitalizar` reescrita: tirar foto ou escolher imagem, revisão com a foto ao lado, aviso de rascunho e lista
     "Linhas para conferir";
   - salvamento como Estudo "rascunho" pelo `POST /api/studies`, com a leitura bruta em `source_response`;
   - card do Ateliê de Importação: "Rascunho a revisar".

### Evidências
- `pytest`: 487 aprovados e 1 pulado (com `CADERNO_DATABASE_PATH` num banco descartável).
- `npm test`: 615 aprovados. `npm run build`: ok.
- Paridade com o EXP-019: 458/458 linhas idênticas.
- Fluxo pela API num servidor com banco descartável: 6,8 s por página, estudo salvo como rascunho, nenhum
  temporário restante.
- O banco ativo não foi aberto pelo agente.

### Ponto de continuação
- **Validação manual pendente com o usuário** (quickstart §3 e §6):
  - temas (claro, escuro e E-Ink);
  - 320 px e teclado;
  - celular na rede local;
  - leitura com a rede desligada.
- **Tarefa sugerida à parte:** isolar a manutenção de inicialização (`lifespan`) nos testes. Hoje ela abre o banco
  ativo quando `CADERNO_DATABASE_PATH` não está definido.

---

## Sessão: Feature 089 — Organizar nas 4 Seções (27/10/2026)

Feature avulsa, pedida pelo usuário, fora do Roadmap 0.9 (o estado da 0.9 não muda). Ciclo Spec Kit completo, com
aprovação a cada artefato: [`specs/089-organizar-quatro-secoes/`](../../specs/089-organizar-quatro-secoes/spec.md).
Base: EXP-023 e ADR-010 do `document-intelligence/`, aceitos pelo usuário.

### O que foi entregue
1. **Backend:**
   - organizador em Python puro (`app/services/organizer/`). O `engine.py` é cópia literal do EXP-023; o
     artefato `organizer-v1.json` tem SHA-256 fixado;
   - `GET /api/imports/organize/status` e `POST /api/imports/organize`, sem acesso ao banco e sem texto em log;
   - campo aditivo `bbox` nas linhas de `POST /api/digitize/preview`.
2. **Digitalização:**
   - botão "Organizar nas 4 seções" com 4 editores (abas no celular);
   - "Seções para conferir" com "Mover para…";
   - "Voltar para texto único", que restaura o texto exato;
   - salvamento das 4 seções com o registro de origem intacto.
3. **Importação:** "Organizar automaticamente" no texto não classificado, com "Desfazer organização".

### Evidências
- `pytest`: 513 aprovados e 1 pulado (com `CADERNO_DATABASE_PATH` descartável). `npm test`: 633. `npm run build`: ok.
- Paridade com o EXP-023: 144/144 casos, no teste e pela API.
- p95 de 17 ms por página no servidor.
- Sem o artefato, a função fica indisponível e o resto segue igual.
- Banco ativo não aberto.

### Ponto de continuação
- **Conferência visual pendente com o usuário:** temas, 320 px, teclado e celular.
- A qualidade em texto real **não está demonstrada** (0,50 em 3 estudos, EXP-023). Repetir a medida com 30 ou mais
  estudos e ampliar as pistas de Referências (recomendações do ADR-010).

---

## Sessão: Feature 090, fatia A — Armazenamento no HD com migração segura (27/10/2026)

Arquitetura completa (cofre de imagens, ciclo de vida, cotas) planejada e aprovada pelo usuário com as
recomendações Q1–Q6: [`specs/090-armazenamento-hd-cofre-cotas/`](../../specs/090-armazenamento-hd-cofre-cotas/plan.md).
Execução em três fatias, cada uma com o próprio commit. Esta é a **fatia A**.

### O que foi entregue
1. `LEITORUM_STORAGE_ROOT`, com `db/`, `backups/` e as pastas legadas `covers/` e `avatars/`, e o marcador
   `.leitorum-storage.json`. A precedência das variáveis `CADERNO_*` é mantida.
2. **Falha segura:** sem o HD certo (marcador e `storage_id` iguais ao da tabela nova `storage_settings`), o
   `iniciar.py` para e **não cria nada**. Um HD que some com o servidor rodando dá `503`, sem banco novo.
3. Trava `leitorum.lock` enquanto o servidor roda (`app/core/server_lock.py`).
4. Segunda cópia dos backups em `LEITORUM_SECONDARY_BACKUP_DIR`, fora do HD, com SHA-256 conferido.
5. Script `scripts/migrate_storage_to_hd.py` (`--plan`, `--execute`, `--verify`, `--rollback-info`), conforme o
   contrato.
6. Migração Alembic `0030_storage_settings`, com snapshot pré-migração automático.

### Evidências
- `pytest`: 541 aprovados e 1 pulado (com `CADERNO_DATABASE_PATH` descartável). `npm test`: 633. `npm run build`: ok.
- Banco ativo e HD real não tocados.

### Ponto de continuação
- **Fase 6 (A020–A023), com aprovação a cada passo:**
  1. confirmar a pasta no `D:\` (sugestão `D:\Leitorum`) e a segunda cópia de backup;
  2. atualizar o banco ativo (migração 0030, com snapshot);
  3. rodar `--plan`;
  4. rodar `--execute` e `--verify`.
- Depois: fatia B (cofre de imagens) e fatia C (fotos de conferência, retenção, "Minhas Imagens e Espaço", cotas).

### Execução no ambiente real (28/10/2026, com aprovação do usuário a cada passo)
1. **Segunda cópia de backup:** `LEITORUM_SECONDARY_BACKUP_DIR=C:\Users\User\Documents\Leitorum-backups` no `.env`.
2. **Banco ativo:** atualizado de `0029` para `0030_storage_settings`, com snapshot automático verificado
   (`caderno-pre-migracao-20261028-015113.db`, também na segunda cópia).
3. **`--plan` para `D:\Leitorum`:** nenhum impedimento; NTFS; 949 GB livres.
4. **`--execute`:**
   - `result = ok`; 28 tabelas conferidas (167 linhas, SHA-256 lógico igual);
   - 8 backups copiados com SHA-256;
   - origem intacta (`source_sha256_unchanged = true`);
   - `.env` anterior em `.env.bak-20261028-015334`;
   - `storage_id` `a7fe89e7-b725-4bd3-a269-5284d8b984c2`.
5. **`--verify`:** ok.

**Rollback:** com o servidor parado, copiar `.env.bak-20261028-015334` sobre o `.env`. O banco original continua
em `backend\data\caderno.db`; manter por pelo menos 30 dias.

**Pendente com o usuário:** ativar a "Proteção do sistema" no `D:\` e criar o primeiro ponto de restauração.

## Sessão: Feature 090, fatia B — Cofre de imagens criptografadas (28/10/2026)

### O que foi entregue
1. **Formato `.enc` v1** (`app/services/vault.py`): AES-256-GCM, chave por arquivo via HKDF-SHA256, cabeçalho de
   36 bytes e dados associados com `user_id`. Miniatura cifrada `<id>.thumb.enc` com variante própria.
2. **Chave mestra** (`app/core/media_key.py`): DPAPI em `%LOCALAPPDATA%\Leitorum\media-master.key` ou
   `LEITORUM_MEDIA_MASTER_KEY`; recusada dentro do HD; impressão digital em `storage_settings`; código de
   recuperação base32 com verificação. Instalação: `instalar.py --media-key [--restore]` (`scripts/media_key.py`).
3. **Tabela `encrypted_media`** (migração `0031_encrypted_media`, já com os campos da fatia C).
4. **Avatares e capas pelo cofre**, com metadados removidos. Rotas `/api/avatars` e `/api/covers` exigem sessão e
   aplicam a regra de acesso; nova API `/api/media` (listar, ver, miniatura, apagar). Erros `404`, `409`, `422` e
   `503 vault_locked`. Respostas sem cache.
5. **Backup, restauração, exportação e exclusão de conta** cientes do cofre (restauração mantém o `storage_id`
   atual e avisa sobre chave diferente).
6. **Importação dos arquivos antigos:** `migrate_storage_to_hd.py --vault-import-plan` (só leitura) e
   `--vault-import` (snapshot `caderno-pre-cofre-*`, ida e volta conferida, originais mantidos).
7. **Frontend:** tratador global de avatar quebrado (`src/utils/avatarFallback.ts`), no lugar do componente
   previsto em B010b.
8. **Testes nunca herdam do `.env`** a raiz do HD nem a segunda cópia de backup (`config._load_env_file`). Motivo:
   um `alembic upgrade` manual no banco descartável chegou a copiar o snapshot dele para a segunda cópia real. O
   arquivo era só do banco de teste, foi conferido por SHA-256 e retirado de lá.

### Evidências
- `pytest`: 592 aprovados e 1 pulado (linha de base 546 e 1), com `CADERNO_DATABASE_PATH` descartável. `npm test`:
  636 (linha de base 633). `npm run build`: ok.
- Latência (SC-007), página de ruído 2000 × 1500: página p95 16,3 ms (meta 150); miniatura p95 13,6 ms (meta 80).
- Banco no HD continua em `0030`; nenhuma chave instalada; `D:\Leitorum\vault` não existe ainda.

### Ambiente real (B023–B025, concluído em 28/10/2026)
- **Ajuste antes da B023** (commit `e7dc364`): a chave passou a ser protegida pelo DPAPI no escopo da máquina,
  porque o serviço `Leitorum` (NSSM) roda como `LocalSystem`. O `.env` fixa
  `LEITORUM_MEDIA_KEY_FILE=C:\Users\User\AppData\Local\Leitorum\media-master.key`.
- **B023:** o usuário criou a chave; o código de recuperação ficou só com ele.
- **B024:** banco do HD em `0031_encrypted_media`. Snapshot `caderno-pre-migracao-20261028-145912.db` íntegro,
  com segunda cópia conferida por SHA-256.
- **B025:** plano sem nada a importar (nenhuma capa, nenhum avatar); `--vault-import` não foi rodado.

### Ponto de continuação
- Religar o serviço (`Start-Service Leitorum`) e enviar uma capa ou um avatar: é a primeira vez que a conta
  `LocalSystem` abre a chave. Imagem aparecendo = chave lida e impressão digital registrada no acervo. Erro `503`
  = o serviço não abriu a chave.
- Depois: fatia C (fotos de conferência, retenção, "Minhas Imagens e Espaço", cotas).

## Sessão: Feature 090, fatia C — Fotos de conferência, retenção, "Minhas Imagens e Espaço" e cotas (28/10/2026)

Ciclo Spec Kit próprio da fatia: [`spec-C.md`](../../specs/090-armazenamento-hd-cofre-cotas/spec-C.md),
[`plan-C.md`](../../specs/090-armazenamento-hd-cofre-cotas/plan-C.md) e
[`tasks-C.md`](../../specs/090-armazenamento-hd-cofre-cotas/tasks-C.md), aprovados com as recomendações C-Q1 a
C-Q4.

### O que foi entregue
1. **Cotas** (`app/services/media_quota.py`): 1 GiB por usuário, 900 GiB no servidor e 2 GiB de margem livre no HD,
   verificados em toda gravação no cofre (página, capa e avatar), inclusive com envios simultâneos. Recusa com
   `507`. Só o administrador vê os números do servidor.
2. **Foto de conferência:** caixa desmarcada por padrão na revisão da digitalização; com ela, o navegador reenvia a
   foto ao salvar (`POST /api/studies/{id}/media`). Falha na foto nunca desfaz o estudo.
3. **Folha original** no estudo: painel ao lado do texto com divisória (computador) ou abas (celular), zoom,
   manter e apagar.
4. **Retenção** (`app/services/media_retention.py`, na partida e a cada 6 h): 30 dias por idade, 7 dias depois de
   concluído (coluna `completed_seen_at`, migração `0032`), órfãs da lixeira, sobras e reconciliação do cofre. Log
   só com contagens.
5. **Minhas Imagens e Espaço** (`/minhas-imagens`, no menu do usuário e em Ajustes): medidores, lote com prévia,
   filtros, seleção e ações por imagem.
6. Configurações novas no `.env` (`AMBIENTE-E-VALIDACAO.md` §7); valor inválido impede a partida.

### Evidências
- `pytest` 635 aprovados e 1 pulado (linha de base 595); `npm test` 653 (linha de base 639); build ok.
- SC-004 em páginas fictícias: mediana de 101 KB depois da otimização; CER da otimizada 0,00 % contra 0,77 % da
  original.
- Banco no HD continua em `0031`; nada foi gravado no ambiente real.

### Ambiente real (C036–C037, concluído em 28/10/2026)
- **C036:** banco do HD em `0032_media_completed_seen`. Snapshot `caderno-pre-migracao-20261028-164420.db`
  íntegro, com segunda cópia conferida por SHA-256. A primeira tentativa foi adiada porque o `Stop-Service` não
  tinha parado o serviço (PowerShell sem administrador): conferir sempre com `Get-Service Leitorum` antes de migrar.
- **C037:** o usuário digitalizou uma página real com a caixa marcada (69 KB no cofre, cifrada, saída automática
  em 27/11/2026) e conferiu as telas nos temas, em 320 px e no teclado. Rota `media-space` aprovada no contrato
  da feature 081.

### Ponto de continuação
- Feature 090 concluída nas três fatias (A, B e C).
- Ainda com o usuário: ativar a "Proteção do sistema" no `D:\`; conferências visuais pendentes das features 086 e
  089.

---

## Sessão: Feature 091 — Organizador v2 e Registro do Feedback (28/10/2026)

Spec aprovada com as recomendações Q1 a Q5:
[`specs/091-organizer-v2-feedback/`](../../specs/091-organizer-v2-feedback/spec.md). Três fatias:
- **A:** troca para o v2;
- **B:** registro `leitorum-feedback/1`, com migração `0033`;
- **C:** adaptador dormente até 30 estudos revisados.

### Fatia A — organizador v2 (implementada em 28/10/2026)
1. `app/services/organizer/engine_v2.py`: cópia literal do `organizer_v2.py` do EXP-025 (commit `d452003`). São
   as 4 pistas de referência lidas do próprio artefato (`extra_cues`). O `engine.py` não mudou.
2. `loader.py` carrega `organizer-v2.json` (SHA-256 `9f6530a3…8aee`) e responde `version: "2"`. Um artefato com
   pistas diferentes das conhecidas dá `integrity_failed`.
3. `organizer-v1.json` removido. **Para voltar ao v1:** reverter a troca no `loader.py` e restaurar o artefato pelo
   Git.
4. Testes:
   - paridade nos 192 casos do `organizer-parity-v2.json`;
   - nos 144 casos do v1, seções iguais em todos e resultado idêntico nos 140 sem pista;
   - `test_organizer_v2.py`: pistas, referência em lista e artefato adulterado.

### Ponto de continuação
- **Fatia A concluída (A015):** serviço reiniciado às 20:08 (`Stop-Service` e `Start-Service` como administrador);
  o status responde `version: "2"`.
  - **Atenção:** as duas tentativas anteriores não chegaram ao serviço. Para saber se um reinício pegou, conferir
    no log do NSSM (Aplicativo, fonte `nssm`) os eventos 1040 de STOP/START e o horário de criação do processo.
### Fatia B — registro silencioso do feedback (implementada em 28/10/2026)
1. **Migração `0033_organizer_feedback`:** as tabelas `organizer_feedback` (um registro por estudo, `CASCADE` por
   estudo e por usuário) e `organizer_user_state` (vazia até a fatia C).
2. **Diff:** `app/services/organizer/feedback_signal.py`, cópia literal do `diff_signal.py` do EXP-024 (commit
   `7bde2e8`).
3. **Montagem do registro:** `app/services/organizer/feedback.py`, com seções e texto lido vindos do banco.
   - **Proteções:** só o dono, até 10 minutos depois de criar o estudo, um registro por estudo; teto de 256 KB e de
     80 linhas lidas.
   - **Desvio do plano:** o teto de 400 linhas levaria cerca de 26 s de alinhamento.
4. **Rota `POST /api/studies/{id}/organizer-feedback`:** responde sempre `204`; uma falha só vira código no log.
5. **Frontend:** a digitalização envia sempre; a importação, só se organizou. O envio fica fora da espera do
   salvamento, e uma falha não aparece. "Voltar para o texto único" envia a sugestão como `reverted`.
6. **Página "Sobre":** ganhou o parágrafo do registro local (Q2).
7. **Exclusão de conta:** apaga as duas tabelas de forma explícita, além da cascata.
8. **Ambiente real (B024–B027, 28/10/2026):**
   - o banco do D: está em `0033_organizer_feedback`;
   - snapshot `caderno-pre-migracao-20261028-234228.db` (revisão `0032`) íntegro, com o mesmo SHA-256 em
     `D:\Leitorum\backups`, `D:\Leitorum\db\backups` e `Documents\Leitorum-backups`;
   - uma digitalização de teste gerou 1 registro (`digitize`, revisado, 1 920 bytes), conferido só por contagens;
   - **lição:** migrar só com o `.env`, sem `CADERNO_DATABASE_PATH`. Com essa variável, o snapshot vai para
     `db\backups`;
   - **lição:** pedidos de parada e reinício do serviço podem não chegar. Conferir sempre pelo log do NSSM.

### Fatia C — adaptador dormente (implementada em 28/10/2026)
1. **Referência no EXP-025 (F05, commit `e483caa`):**
   - `adapter_v2.py`: E1 + E2 + gating sobre o v2, sem `T_user`, *replay* nem portão-sombra, mais a guarda dos
     últimos 20 registros;
   - medição no teste do EXP-024 (Macro-F1 médio):

     | Regime | v2 | Adaptador sempre ligado | Regra do produto |
     | :--- | ---: | ---: | ---: |
     | R1 | 0,751 | 0,772 | 0,759 |
     | R3 | 0,751 | 0,772 | **0,733** |

   - o P2 perde de 6 a 8 pontos; a guarda herda o viés da sugestão exibida.
2. **Decisão do usuário (opção A):** a ativação fica **desligada** (`LEITORUM_ORGANIZER_ADAPTER=off`, padrão). O
   estado continua sendo aprendido a cada registro. Ligar depende de um experimento com os registros reais.
3. **Produto:**
   - `adapter.py` e `adapter_state.py`: cópias literais, com paridade passo a passo no `adapter-parity-v2.json`;
   - `adapter_service.py`: estado por usuário, lock, teto de 1 MB, liberação (chave, 30 revisados, artefato
     atual e guarda);
   - `engine.adapter` na resposta de `/api/imports/organize`;
   - `lines` no registro da digitalização;
   - `backend/scripts/rebuild_organizer_state.py`: reconstrução com o serviço parado, `--dry-run` por padrão.
4. **Página "Sobre":** a frase passou a "Não enviamos seus textos para treinar modelos de terceiros".

### Ponto de continuação
- **Feature 091 concluída** nas três fatias. O serviço está no v2, com o registro ligado e o adaptador aprendendo
  em silêncio, com a ativação desligada.
- **Próximo passo possível:** com 30 ou mais registros revisados reais, um experimento (só números) para decidir
  se o adaptador liga e com qual guarda.
- **Ainda com o usuário:** a "Proteção do sistema" no `D:\`; as conferências visuais das features 086 e 089.

---

## Sessão: Correção do laço do primeiro acesso (29/10/2026)

- **Sintoma:** num banco novo sem login obrigatório (`REQUIRE_AUTH=false`), com o proprietário ainda sem senha, a
  página travava. O roteador mandava tudo para `/primeiro-acesso`, e a regra de usuário autenticado mandava de
  volta para `/livros`, sem fim. Achado durante as conferências visuais da 086 e da 089.
- **Correção:**
  - a decisão do `router.beforeEach` foi para `frontend/src/router/guard.ts` (`resolveNavigation`, função pura);
  - com o primeiro acesso pendente, só `/primeiro-acesso` é permitido, e essa regra vem antes da de usuário
    autenticado.
- **Testes:**
  - `tests/router-owner-setup-guard.test.mjs` segue os redirecionamentos e falha em caso de laço;
  - o `public_navigation.test.mjs` passou a olhar o `guard.ts`.
- **Validação:**
  - suítes: `pytest` 693 aprovados e 1 pulado; `npm test` 669; build ok;
  - no navegador, com banco temporário: `/livros` → "Primeiro Acesso" → senha de teste → `/livros`.

## Sessão: Contraste dos temas Grafite e Noite Suave (29/10/2026)

- **Origem:** a conferência visual das features 086 e 089, feita pelo agente por auditoria do DOM num servidor de
  validação com dados fictícios. As falhas e o método estão no `tasks.md` das duas features.
- **Correção:**
  - token `--color-link` em `tokens.css` (padrão: a cor de destaque), mais claro na Noite Suave e no Grafite; o
    `.text-link` passa a usá-lo;
  - texto secundário do Grafite mais claro (`#a0a0a0`);
  - erro da Noite Suave mais claro (`#fb7185`);
  - links das ações da digitalização com 44 px.
- **Teste:** `frontend/tests/theme-contrast-tokens.test.mjs`, contraste ≥ 4,5:1 dos pares de texto dos 10 temas,
  calculado do `palettes.css`.
- **Pendente:** a cor de destaque ainda é usada como cor de texto em cerca de 180 regras, além do `.text-link`. Elas
  não foram revisadas uma a uma. A auditoria cobriu só as telas da 086 e da 089.


## Sessão: Contraste das demais telas nos temas Grafite e Noite Suave (29/10/2026)

- **Método:** auditoria do DOM num servidor de validação, com banco temporário e dados fictícios.
  - cada tela carregada do zero num iframe, com o tema salvo nas preferências;
  - 17 telas internas mais as 5 públicas (início, login, cadastro, sobre, apoie).
- **Causas encontradas:**
  1. a cor de destaque usada como cor de texto (170 regras, inclusive pelos apelidos `--color-primary` e `--accent`);
  2. a cor sutil usada em texto;
  3. vermelho e amarelo fixos no código (asterisco de obrigatório, contador de alerta, selo de contradição).
- **Correção:**
  - todo texto que usava o destaque passa a usar `--color-link`. Fora do Grafite e da Noite Suave, ele é igual ao
    destaque, então nada muda nos outros temas;
  - `--color-link` ficou mais claro na Noite Suave (`#a5b4c8`) e no Grafite (`#b8b2ad`), para passar também sobre
    selos e abas;
  - `--color-subtle`: Noite Suave `#959ca8`, Grafite `#9c9c9c`;
  - as cores fixas passaram aos tokens de erro e de aviso.
- **Resultado:** nenhuma falha nas 22 telas nos dois temas. Ficam só os separadores decorativos "·" e "•", que
  não carregam informação.
- **Teste:** `theme-contrast-tokens.test.mjs`. Cobre os novos pares nos dois temas e falha se alguma regra voltar a
  usar o destaque como cor de texto.
- **Fora do escopo (achado pelo cálculo dos tokens):**
  - Cinza Neutro: cor sutil com 3,6 a 4,2:1;
  - Pergaminho: link sobre seleção com 4,06:1.
  Os dois foram corrigidos logo depois (seção abaixo).

## Contraste do Cinza Neutro e do Pergaminho (2026-10-29)

- **Cinza Neutro:**
  - a cor sutil vai de `#71717a` para `#5f5f68`, com pelo menos 4,5:1 sobre página, superfície, superfície suave e
    inset;
  - os selos de status "revisado" e "concluído" falhavam até sobre a superfície (3,7 a 4,4:1) e passam a usar as
    cores de aviso e de sucesso do tema, `#92400e` e `#166534`.
- **Pergaminho:**
  - ganha um `--color-link` próprio, `#7A2A14`, e o selo "em estudo" usa a mesma cor. O destaque `#873018` continua
    nos botões e nas bordas;
  - a cor sutil vai de `#674024` para `#623D22`;
  - o texto de sucesso e o selo "concluído" vão de `#365024` para `#334B21`;
  - antes, todos esses ficavam entre 4,06 e 4,30:1 sobre o fundo selecionado.
- **Conferência:** 22 telas medidas nos dois temas, 17 internas e 5 públicas, com o mesmo método da revisão anterior.
  Nenhuma falha, fora os separadores decorativos e as capas geradas, cujo texto branco fica sobre gradiente escuro.
- **Teste:** `theme-contrast-tokens.test.mjs` tem um teste novo para os dois temas. Ele falha com as cores antigas.
- **Fora do escopo (achado pelo cálculo dos tokens):**
  - Papel Fosco: selos "revisado" e "concluído" com 4,07 a 4,41:1 sobre superfície suave, seleção e fundo de
    informação;
  - Solarized: texto de sucesso sobre seleção com 4,39:1.
  Os dois foram corrigidos logo depois (seção abaixo).

## Contraste do Papel Fosco e do Solarized (2026-10-29)

- **Papel Fosco:** os selos "revisado" e "concluído" passam a usar as cores de aviso e de sucesso do tema, `#92400e`
  e `#166534`, como no Cinza Neutro.
- **Solarized:** o texto de sucesso e o selo "concluído" vão de `#526B00` para `#4E6600`. O marcador e a borda
  continuam `#526B00`.
- **Cor fixa no código:** o aviso de conta Google vinculada em Ajustes (`.identity-status-linked`, em
  `SessionsManager.vue`) usava um verde fixo, `#15803d`. Com ele, o texto ficava em 4,09:1 no Solarized e 2,86:1 nos
  temas escuros. Agora usa `--color-success-text`. Os outros verdes e âmbares fixos trazem fundo próprio e passam de
  4,5:1.
- **Conferência:** 22 telas medidas nos dois temas, 17 internas e 5 públicas, sem falhas.
- **Teste:** o teste de `theme-contrast-tokens.test.mjs` agora cobre Papel Fosco, Cinza Neutro, Pergaminho e
  Solarized. Ele falha com as cores antigas.

## Contraste do E-Ink e do Monocromático (2026-10-29)

- **Método novo: hover.** Além das telas paradas, a conferência simulou o hover elemento por elemento, com até 600
  por tela. As regras `:hover` foram alteradas no próprio lugar da folha de estilo, para manter a ordem e a
  especificidade. Uma primeira versão acrescentava as regras no fim da folha e acusava falsos problemas, porque
  ganhava empates que a regra `.selected` vence no navegador.
- **Causa:** nos dois temas, a seleção é preta. No E-Ink, o hover também era preto: `--color-surface-hover` e
  `--color-tab-hover` com texto branco. Muitos componentes usam esses fundos sem trocar a cor do texto:
  - no hover: abas de navegação, abas de Ajustes, abas da biblioteca, cartões de estudo e linhas de tabela;
  - parados: o contador do painel, o selo da caixa de entrada e o `code` da lista de citações.

  Os apelidos `--color-primary-subtle`, `--color-accent-subtle` e `--accent-subtle` valem a cor de seleção, e com
  isso o selo "Você", a pílula "Modelo" e outros 13 selos de modais e da revisão ficavam com texto preto sobre
  fundo preto.
- **Correção:**
  - **Hover no E-Ink:** sublinha em vez de inverter. O fundo de hover e o de aba em hover viraram branco, e o texto
    de hover, preto. Uma regra no `themes.css` sublinha links, botões e abas sob o mouse;
  - **Tons suaves:** no E-Ink e no Monocromático, `--color-primary-subtle`, `--color-accent-subtle` e
    `--accent-subtle` deixam de ser a seleção: branco no E-Ink, `#f1f5f9` no Monocromático. Nos outros temas nada
    muda;
  - **Seleção:**
    - o número do capítulo selecionado e o botão de foco ativo, na página do livro, passam ao texto de seleção;
    - a linha em foco da lista de estudos passa ao tom suave;
  - **Capas geradas no E-Ink:** fundo preto sólido. O E-Ink remove gradientes, e o texto branco ficava sobre branco.
- **Resultado:** nenhuma falha nas 22 telas nos dois temas, paradas e com hover.
- **Testes:** três novos em `theme-contrast-tokens.test.mjs`:
  - os pares de hover e tom suave nos dois temas;
  - uma varredura que exige o texto de seleção em toda regra com o fundo de seleção;
  - a presença do sublinhado e do fundo das capas no E-Ink.

  Os três falham com o código antigo.
- **Pendente:** os outros oito temas foram conferidos só com as telas paradas, sem a simulação de hover. Feito logo
  depois (seção abaixo).

## Hover nos outros oito temas (2026-10-29)

- **Simulação:** a mesma do E-Ink, nas 22 telas dos oito temas. Ela mede também a página inteira com o `html` em
  hover, e assim cobriu as telas internas paradas do Fiorde e do Voltagem, que ainda não tinham sido conferidas.
- **Achados:**
  - **Branco fixo sobre o destaque:** 27 regras usavam `#fff`, `#ffffff` ou `white` como texto sobre
    `--color-accent` ou `--color-primary`. No Fiorde e no Voltagem o destaque é claro, e o texto ficava com 1,1 a
    1,7:1. Entre elas: selo do segmento ativo da caixa de entrada, aba ativa do editor, botões de login e cadastro,
    botões principais de modais. Também o indicador da aba ativa do editor, numa regra à parte. Todas passam a
    `--color-on-accent`, que nos temas claros já era branco ou quase branco;
  - **Hover do destaque sem trocar o texto:** 13 regras pintavam `--color-accent-hover` sem trocar a cor. Na Noite
    Suave e no Grafite esse fundo é claro, e o texto branco ficava com 2,5:1, por exemplo em "Continuar Leitura" e
    "Criar Conta". Todas passam a `--color-accent-hover-text`, e o mesmo vale para `.hero-continue-btn:hover`;
  - **Descrição das abas de Ajustes:** no hover, sobre `--color-tab-hover`, ficava com 3,9 a 4,1:1 na Noite Suave e
    no Grafite. Agora acompanha `--color-tab-hover-text`.
- **Resultado:** os 10 temas estão sem falhas nas 22 telas, paradas e com hover. Depois da última correção, as
  telas internas foram repetidas nos quatro temas escuros; nos claros, o teste de tokens garante o par.
- **Testes:** em `theme-contrast-tokens.test.mjs`:
  - uma varredura que proíbe branco fixo sobre o destaque;
  - uma varredura que exige `--color-accent-hover-text` onde o fundo é o hover do destaque;
  - a descrição da aba de Ajustes no hover;
  - o par texto e fundo do hover do destaque nos 10 temas.

  As varreduras falham com o código antigo.

## F0.10.01 — Header leve e variante neutra de botão (2026-11-01)

- **Plano:** primeira feature do Roadmap 0.10 (o plano mestre de 2026-11-01 foi renumerado para 0.10, 0.11 e 1.0,
  porque 0.8 e 0.9 já eram roadmaps entregues). Spec, plano e tarefas em `specs/092-header-leve-botao-neutro/`.
- **Causa do "efeito blocos de Lego":** a regra global `:root :is(button, .button):not([role='tab'])…` de
  `appearance-advanced.css` tem especificidade (0,4,0) e pinta todo `<button>` com o destaque. Os estilos dos
  componentes, com (0,2,0), perdem. Abas são `<a>` e escapavam; os controles da direita do header são `<button>`.
- **Solução:** variante `.quiet` (base, hover e disabled) logo depois das regras `outline`, `ghost` e `block`, no
  padrão da `.secondary`: só troca as variáveis `--button-*`, mais `width: auto` contra o modo `block`. Ganchos
  `--quiet-bg` e `--quiet-border` deixam o componente dar fundo e borda sutis.
- **Onde entrou:** "Mais" (header e barra inferior do celular), sincronização, busca, notificações, perfil,
  ferramentas da pílula do capítulo, botões de limpar e modo de visualização não selecionado da estante, e os
  controles do carrossel e da vitrine de temas da landing (que tinham reforços caso a caso). "Capturar" continua
  como a única ação com destaque.
- **Busca em pílula:** "Buscar · Ctrl K" só quando o header tem espaço. Com a grade `1fr auto 1fr` e o contêiner
  padrão de 74rem, a coluna da direita tem ~236 px e a pílula pede ~314 px; com a media query de 1024 px da spec,
  ela invadia o "Mais". Ficou uma container query de 1400 px no `.header-inner`: na prática, a pílula aparece no
  contêiner fluido em telas largas, e no resto o botão é só o ícone.
- **Sincronização:** ícone com ponto de estado (sucesso, sincronizando, offline, erro), sem os hex de fallback;
  alvo de 44 px em telas de toque.
- **Estante:** `LibraryToolbar.vue` trocou aliases antigos com hex de fallback (`--muted`, `--text`, `--bg-hover`,
  `--border`, `--bg-surface`, `--card`, `--accent`) pelos tokens canônicos.
- **Verificação no navegador (servidor de validação, banco fictício):** 2.880 medições na página do livro (10 temas
  × 6 configurações de superclasse × estilos padrão, outline e ghost × largura padrão e block) e 180 na estante:
  nenhum controle neutro com o fundo do destaque, nenhum esticado no modo block, "Capturar" sempre com destaque e o
  modo de visualização ativo também. Contraste em repouso e com hover simulado: 380 medições, nenhuma abaixo de
  4,5:1. Sem rolagem horizontal em 1920, 1366, 768 e 375 px.
- **Testes:** `feature-092-header-leve.test.mjs` (posição das regras, classe `quiet` em cada controle, "Capturar"
  sem ela, modo de visualização, sem hex de fallback); 3 pares novos em `theme-contrast-tokens.test.mjs`. O teste
  da F0.8.01 que proibia o atalho "Ctrl K" na busca passou a exigir a pílula só com espaço no header.

## F0.10.02 — Endurecimento de segurança e privacidade verificável (2026-11-01)

- **Spec, plano e tarefas:** `specs/093-endurecimento-seguranca/` (entregues juntos, aprovação única).
- **CSP:** montada por `build_csp()` a cada pedido. Sem domínios de fontes (são locais), `img-src 'self' data:
  blob:` (imagem externa num Markdown não carrega mais), `object-src 'none'` e `script-src` sem `'unsafe-inline'`.
  `https://accounts.google.com` entra em `script-src`, `connect-src` e `frame-src` só quando `GOOGLE_CLIENT_ID`
  está definido.
- **Bootstrap de aparência:** no build, o plugin do Vite emite `dist/appearance-bootstrap.js` e o chama por
  `<script src>` clássico no `<head>` (bloqueante, antes da pintura); no `vite dev` segue inline.
- **Cabeçalhos:** `Referrer-Policy: same-origin`; `X-Robots-Tag: noindex, nofollow` em tudo, exceto `/`, `/sobre`,
  `/apoie`, `/compartilhado/*`, `/robots.txt`, `/sitemap.xml` e `/.well-known/*`.
- **Origem:** `core/origin_guard.py` recusa com 403 `POST`/`PUT`/`PATCH`/`DELETE` em `/api/` vindos de outra
  origem; aceita `Host`, `X-Forwarded-Host`, `CADERNO_CORS_ORIGINS` e `LEITORUM_TRUSTED_ORIGINS`. Sem `Origin`, só
  recusa com `Sec-Fetch-Site` cross-site ou same-site.
- **`/.well-known/security.txt`:** RFC 9116; contato padrão nos avisos de segurança do GitHub,
  `LEITORUM_SECURITY_CONTACT` substitui.
- **Exclusão física:** `PRAGMA secure_delete=ON` em toda conexão e `checkpoint_after_purge()` (`wal_checkpoint(
  TRUNCATE)` com autocommit, porque a conexão do engine vive em transação) depois de exclusão permanente de livro
  ou estudo, esvaziar a lixeira, expurgo de 30 dias (só se algo saiu) e exclusão de conta (no router, depois do
  commit). Teste com sentinela fictício confere os bytes do `.db` e do `-wal`; o controle sem o pragma encontra o
  sentinela.
- **Verificação:** 34 testes novos; 212 testes de backend relacionados (segurança, SEO, lixeira, conta, auth,
  sessão) passam; build ok. No navegador: landing e `/livros` só com o próprio servidor na aba Rede; `/login` com
  o botão do Google e só `accounts.google.com`; nenhuma violação de CSP no console; criar livro, lixeira e
  restaurar funcionando com a conferência de origem.
- **Limitações registradas:** backups antigos guardam o conteúdo até a rotação; `style-src 'unsafe-inline'` e o
  sanitizador por lista de bloqueio continuam; o efeito do `Referrer-Policy: same-origin` no login com Google só
  foi visto até o botão carregar (sem concluir um login real).
- **Achado:** o sitemap e o `robots.txt` anunciam `/compartilhado/{id}`, rota que não existe no frontend (404).
  Fica para a feature de cadernos públicos do Roadmap 1.0.

## F0.10.02.5 — Correções visuais e gerenciamento de capítulos (2026-11-02, emergência)

- **Spec, plano e tarefas:** `specs/094-correcoes-capa-capitulos/`.
- **Capa no celular:** a regra móvel de `BookView.vue` mirava `:deep(.book-cover)`, classe que não existe mais; o
  `BookCover.vue` usa `.book-cover-container` (140 px no tamanho `md`). A imagem encolhia para 48×72 e o container
  seguia com 140×210, cobrindo o título. Agora a regra mira o container. Desktop sem mudança.
- **Ícones do capítulo selecionado:** as ferramentas usam a variante `.quiet` (texto do tema), mas ficam sobre
  `--color-selected-bg`; nos temas claros davam 1,0 a 2,0:1. A variante ganhou os ganchos `--quiet-fg` e
  `--quiet-fg-disabled`, e a pílula selecionada passa `--color-selected-text`: mínimo de 5,1:1 nos 10 temas (os
  desabilitados ficam em ~2,9:1, visíveis e apagados).
- **Excluir capítulo:** `DELETE /api/books/{id}/chapters/{id}` só para capítulo vazio; com estudos (ativos ou na
  lixeira) responde 409 e nada é apagado; senão renumera as posições. Na interface, botão de lixeira nas
  ferramentas do capítulo (desktop) e item "Excluir" no menu móvel, com confirmação (`TrashConfirmModal`, `danger`);
  com estudos ativos, o aviso aparece antes, sem abrir a confirmação.
- **Celular:** menu "Gerenciar capítulo" (⋯) ao lado do seletor, com mover para trás, mover para frente, renomear e
  excluir; renomear abre um campo abaixo do seletor.
- **Defeitos antigos corrigidos no caminho (mesma tela, mesmas ações):**
  - mover o capítulo selecionado sem `?chapter=` na URL fazia a seleção pular para o novo primeiro capítulo; agora
    a URL fixa o capítulo movido;
  - `editChapterInputRef` dentro do `v-for` vira lista, e `.focus()` lançava erro: nenhum campo de renomear recebia
    foco (desktop inclusive);
  - o rótulo "Selecione o capítulo" usava `.sr-only`, classe inexistente, e aparecia na tela espremendo o seletor.
- **Testes:** `test_chapter_delete.py` (5) e `feature-094-capa-capitulos.test.mjs` (4); o teste da F0.10.01 passou
  a contar 4 ferramentas e a aceitar o gancho `--quiet-fg`. `npm test` 693, 93 testes de backend de capítulos,
  livros e lixeira, build ok.
- **Navegador (banco fictício, 1366 e 375 px):** capa 48×72 sem cobrir o título; renomear, mover e excluir no
  desktop e no celular, conferidos também pela API depois de cada ação; capítulo com estudos recusado.
- **Complemento (mesmo dia): mudar o estudo de capítulo.** `POST /api/studies/{id}/chapter` (`change_study_chapter`
  em `study_service.py`): só capítulos do mesmo livro e do mesmo dono; o estudo vira raiz no fim do capítulo de
  destino, os irmãos da origem são renumerados e a subárvore inteira (inclusive subestudos na lixeira) acompanha;
  aceita `expected_version` (409 se desatualizado). Na tela de leitura, item "Mudar de capítulo" no menu "Mais
  opções", que abre o `ChangeChapterModal` (capítulo atual listado e desabilitado); depois de mover, o contexto é
  recarregado e a trilha mostra o capítulo novo. Testes: `test_study_chapter_change.py` (6) e mais um caso em
  `feature-094-capa-capitulos.test.mjs`; `npm test` 694; 133 testes de backend de estudos e capítulos; navegador em
  1366 e 375 px com dados fictícios.

## F0.10.03 — Painel de Sistema: segurança, backups e soberania (2026-11-03)

- **Spec, plano e tarefas:** `specs/095-painel-sistema-soberania/`.
- **Versão em execução:** `core/build_info.py` lê o commit de `LEITORUM_BUILD_COMMIT` ou do `.git` (HEAD, ref solta,
  `packed-refs`, HEAD destacado, `gitdir:`), sem chamar o `git`, subindo no máximo 3 pastas acima de `backend/`
  (mais que isso acharia repositórios alheios, como um `.git` na pasta do usuário). A interface leva o próprio
  commit no build (`__BUILD_COMMIT__`, `vite.config.ts`). O painel avisa quando os dois diferem — o caso do 405 de
  2026-11-02 — e quando a revisão do banco não é a última migração do código.
- **API:** `GET /api/system/status` (versão, commit, revisão atual e esperada, Google ligado, `secure_delete`; bloco
  de backups só para administrador, sem caminhos) e `POST /api/system/integrity-check` (administrador;
  `quick_check` + `foreign_key_check` em modo somente leitura, mensagem sem o caminho do banco).
- **Backups:** `maintenance.auto_backup_status()` — ligado, intervalo, quantos guardar, quantos há, último, atrasado
  (mais que o dobro do intervalo) e segunda cópia configurada.
- **Tela:** `SystemSovereigntyCard.vue` na aba Sistema, com "Seus dados e a exclusão" (só o que o código faz,
  conferido na F0.10.02) e link para a exportação na aba Conta; o card de conexão mostra o commit da interface; o
  `DatabaseBackup` (backup manual e restauração) passou a aparecer só para administrador, porque a API sempre
  recusava os demais.
- **Testes:** `test_system_status.py` (12) e `feature-095-painel-sistema.test.mjs` (4); `npm test` 698; 142 testes
  de backend relacionados; build ok. Navegador (banco fictício, `LEITORUM_BUILD_COMMIT=1111111` forçado): aviso de
  divergência, integridade "Banco íntegro", bloco de backups, link para Conta, 1366 e 375 px sem rolagem lateral.

## F0.10.04 — Revisão: baldes, sessões de 5/10/15 e gaveta de contexto (2026-11-03)

- **Spec, plano e tarefas:** `specs/096-revisao-baldes-sessao/`.
- **Baldes:** Novos, Difícil, Médio e Fácil, derivados de `last_rating` (sem migração). `GET /api/review/stats`
  devolve `buckets` e aceita `book_id`, `chapter_id` e `kind` só para eles (a faixa de prontidão segue global);
  `GET /api/review/items?bucket=` filtra sem mudar a ordem. Filtros comuns em `_scope_filters()`.
- **Sessão estruturada sem balde:** ao reabrir, o servidor recalcula os cartões pendentes a partir do escopo gravado
  em `study_sessions`, que não guarda o balde; guardar exigiria migração. A tela avisa quando há balde escolhido.
- **Tamanho da sessão:** 5, 10 ou 15 (padrão 10), em `localStorage` (`caderno_review_session_size`), nas três
  entradas (prática no hub, revisar mais e sessão estruturada).
- **Gaveta "Ver o estudo":** `StudyContextDrawer.vue` (Drawer + MarkdownContent com as 4 partes), só depois de
  revelar a resposta, no hub e na sessão estruturada; com a gaveta aberta, os atalhos de teclado do cartão (Espaço,
  1, 2, 3) ficam desligados.
- **Filtros da revisão:** os botões de tipo, balde e tamanho usavam o fundo de destaque mesmo sem estar
  selecionados (regra global de botões) e, no celular, encolhiam cortando o texto. Agora só o selecionado tem
  destaque (`.quiet` nos demais) e eles quebram linha.
- **Testes:** `test_review_buckets.py` (9) e `feature-096-revisao-baldes.test.mjs` (3). Navegador (dados
  fictícios): pedido `limit=5&bucket=hard`, sessão com 3 itens difíceis, gaveta, atalho bloqueado, contraste dos
  filtros nos 10 temas (240 medições, sem falhas), 375 px sem rolagem lateral nem texto cortado.
- **Fecho do lote de 5 (F0.10.01, .02, .02.5, .03 e .04):** `npm test` 701; `pytest` completo 759 aprovados e 1
  pulado depois de corrigir `test_local_server.py` (exigia todo script em `/assets/`; desde a F0.10.02 o bootstrap
  de aparência fica na raiz, com `no-cache`), em commit próprio; build ok.

## F0.10.05 — Destaques: cópia ABNT e tipografia citação × anotação (2026-11-07)

- **Spec, plano e tarefas:** `specs/098-destaques-abnt-tipografia/`. Primeira feature do lote 2.
- **Citação literal × texto do leitor:** quase todo destaque é feito sobre o texto do próprio leitor, mas todo
  cartão aparecia entre aspas e era copiado como citação direta. Agora o leitor marca "Citação literal" no cartão
  (`aria-pressed`, só para Destaque, Anotação e Citação), que grava `kind = quote` pelo `PATCH` existente (sem
  migração; desmarcar volta a `note` se houver nota, senão `highlight`). Atualização otimista com reversão em erro
  e ajuste do resumo por tipo.
- **Tipografia:** citação literal em serifa, com aspas e o rótulo "Palavras do autor"; texto do leitor em sans, sem
  aspas, borda tracejada e o rótulo da seção de origem ("Do seu Resumo", "Do fichamento importado" etc.).
- **ABNT:** `citationFormatter.ts` reescrito. Chamada da NBR 10520:2023 (sobrenome em maiúsculas e minúsculas,
  "Nome Sobrenome" e "Sobrenome, Nome", Júnior/Filho/Neto/Sobrinho, até 3 autores com `;`, 4 ou mais com `et al.`,
  sem autor pela primeira palavra do título, sem ano `[s. d.]`, sem página). Literal → citação direta com aspas
  (aspas internas viram simples); texto do leitor → citação indireta. Novo item "Referência (NBR 6023)", com HTML
  (título em itálico) via `utils/clipboard.ts` (`ClipboardItem` → `writeText` → `textarea`). Markdown com o ano.
- **API:** a biblioteca devolve `book_year` e `book_subtitle`.
- **Cartão:** menu de formatos fecha com Esc (foco volta ao gatilho), clique fora e depois de copiar; "Copiado"
  anunciado em `aria-live`; controles secundários com `.quiet` (Salvar e Confirmar mantêm o destaque).
- **Testes:** `test_highlight_library_book_meta.py` (2) e `feature-098-destaques-abnt.test.mjs` (19); ajustado
  `citation_formatter.test.mjs` ao formato novo; 43 testes de Destaques no frontend e 8 no backend; build ok.
  Navegador (dados fictícios): cópias direta, indireta, referência em texto e HTML, menu com Esc e clique fora,
  alternância persistida, contraste nos 10 temas (mínimo 4,83:1), menu dentro da tela em 375 px.
- **Fora:** página da citação, editora e cidade (exigem migração; referências do 0.11) e a cópia da tela do estudo.

## F0.10.06 — Importar: faixa de metadados da obra e ganchos para referências (2026-11-07)

- **Spec, plano e tarefas:** `specs/099-importar-metadados-referencias/`. O plano mestre não detalhava a feature; a
  leitura aprovada: 3 escopos = **obra** (livro), **trecho** (capítulo e localização do estudo) e **obras citadas**
  (seção Referências). Sem migração e sem mudança no backend.
- **Ganchos:** `utils/referenceScopes.ts` (puro): `parseLocator` ("p. 32–34", "pp. 32-34", "pág. 7", "32-34" →
  página com meia-risca; "Loc. 1820", "posição 1820" → `loc.`; o resto fica como texto), `referenceLines`,
  `buildReferenceScopes` (com `missing` da obra) e `abntCallWithLocator` (reaproveita `abntAuthorCall` da F0.10.05).
  O 0.11 deve gerar CSL-JSON, BibTeX e ABNT/APA a partir dele.
- **Tela:** `components/import/ImportWorkMetaStrip.vue` dentro da faixa da Importar: linha `Autor · Ano · Subtítulo`
  ("sem autor"/"sem ano" em tom neutro), aviso do efeito na citação, "Completar dados do livro" na própria faixa
  (`PATCH /api/books/{id}` com `expected_version`; ano 1000–2100; erro mostrado sem perder o digitado; só com
  `can_edit`), e a prévia "Como este estudo será citado" com a chamada (`(Sobrenome, ano, p. X)`) e os 3 escopos.
  O campo da faixa passou a se chamar "Página ou localização", como no ajuste manual.
- **Testes:** `feature-099-importar-metadados.test.mjs` (9); vizinhos da Importar passando; build ok. Navegador
  (dados fictícios): livro sem ano completado na faixa (ano inválido recusado), prévia `(Modelo Júnior, 1999, p.
  32–34)`, contraste nos 10 temas (mínimo 5,49:1), 320 e 375 px sem rolagem lateral.
- **Achado fora do escopo:** no worktree, `tests/superclasses.test.mjs` (US1 da Invisível) falha porque o CSS saiu
  com CRLF no checkout e o teste procura `button,\n  .button`; no checkout principal passa. Ver no fecho do lote.

## F0.10.07 — Amigos: leituras e estudos em comum (2026-11-07)

- **Spec, plano e tarefas:** `specs/100-amigos-em-comum/`. Sem migração.
- **API:** `GET /api/users/{username}/in-common` (`services/in_common_service.py`, `schemas/in_common.py`). Bloqueio,
  usuário inexistente ou o próprio visitante → 404; não amigo → `is_friend: false` sem listas. Do lado do amigo, só
  livros `friends`/`public` não excluídos e estudos que passam em `can_read_study`; livros privados dele nunca
  aparecem, nem como contagem. Casamento por `normalize_title_key` (sem acentos, caixa, pontuação e subtítulo depois
  de `:`) e, quando os dois têm autor, pelo sobrenome do primeiro autor (`first_author_surname_key`, aceita
  "Sobrenome, Nome" e Júnior/Filho/Neto/Sobrinho). Até 30 livros (`books_truncated`) e 5 estudos por livro (com o
  total); `shared_with_me_total` vem de `get_shared_studies_for_user(author=...)`.
- **Tela:** `components/profile/ProfileInCommon.vue` no perfil de outro leitor (some para quem não é amigo): livros
  em comum com "Seu livro", estudos do amigo com link de leitura, e "N estudos compartilhados com você — Ver todos",
  que abre `/livros?aba=compartilhados&autor=usuario` (a Biblioteca e a `SharedStudiesList` passaram a ler esses
  parâmetros).
- **Testes:** `test_users_in_common.py` (8) e `feature-100-amigos-em-comum.test.mjs` (5); vizinhos de amizade,
  compartilhamento, perfil e Biblioteca passando; build ok. Navegador (banco temporário, amiga fictícia semeada):
  livro privado e estudo privado da amiga ausentes, "Ver todos" abrindo a aba filtrada, contraste nos 10 temas
  (mínimo 5,35:1), 375 px sem rolagem lateral.
- **Fora:** ISBN (0.11), contagem "em comum" nos cartões da lista de amigos, destaques em comum.

## F0.10.08 — Landing: Desafio F12 e custo com fontes e datas (2026-11-07)

- **Spec, plano e tarefas:** `specs/101-landing-confianca-f12/`. Só frontend. O Notion entrou a pedido do usuário.
- **Desafio F12** (`components/landing/TrustChallengeSection.vue`, `#desafio-f12`): três passos para abrir a aba
  Rede; painel "Conferir nesta página" com os endereços que o navegador contatou (Resource Timing, agrupados por
  origem em `utils/networkAudit.ts`, ignorando `data:`/`blob:`), "Conferir de novo" com `aria-live`; a CSP lida do
  cabeçalho de um `HEAD` à raiz (ou o aviso de que não veio); nota sobre extensões e o login com Google.
- **Quanto custa** (`components/landing/CostComparison.vue`, `#custo`, dados em `costSources.ts`): Leitorum
  US$ 0 de licença, sem estimar energia nem máquina; Readwise (Full 9,99/12,99, Highlights 7,99/8,99, Lite
  5,59/6,99 — anual por mês/mensal) e Notion (Free 0; Plus 10/12 por vaga), em dólar, conferidos nas páginas
  oficiais em 07/11/2026. Cada linha mostra a fonte e a data; o teste recusa preço sem `sourceUrl` https ou
  `checkedAt` ISO. **Para atualizar:** conferir as páginas e trocar valores e `checkedAt` no arquivo.
- **Testes:** `feature-101-landing-confianca.test.mjs` (8); vizinhos da landing passando; build ok. Navegador
  (servidor de validação com login exigido, visitante anônimo): painel com só `http://127.0.0.1:8010`, CSP real
  (`default-src`, `script-src`, `img-src`, `connect-src`, `frame-ancestors`), contraste nos 10 temas (mínimo
  5,35:1), 375 px sem rolagem da página (a tabela rola no próprio contêiner, focável).

## F0.10.10 — Correções reservadas do 0.10 (2026-11-07)

- **Spec, plano e tarefas:** `specs/102-correcoes-reservadas-010/`. Não havia lista no repositório; o usuário aprovou
  seis itens (um do HANDOFF, três das pendências do HANDOFF §5, dois achados no lote 2). Sem migração.
- **1. Revisão:** o hub tinha "Praticar Revisão Agora" e "Prática Rápida neste Hub" (a mesma função) e "Iniciar
  Sessão Estruturada". Agora: "Praticar agora (N itens)" na faixa de prontidão e uma única ação secundária
  `.quiet`, "Sessão registrada (até N itens)", com "Fica no histórico e pode ser retomada depois." O resumo do fim
  de sessão dizia "Revisar mais 10" fixo; passou a usar o tamanho escolhido (`moreCount`).
- **2. Licença:** rodapé (`App.vue`, `AppFooter.vue`) diz "Código-fonte público" com link para o repositório; a
  página Apoie diz "com código-fonte público". Escolher uma licença continua com o dono do projeto.
- **3. Digitalização:** `busy` e `low_memory` (`DIGITIZE_TRANSIENT_CODES`) guardam a foto; a tela diz "Não deu para
  ler agora" e oferece "Tentar de novo" (`draft.retry()`), com "Tentar outra foto" como secundário.
- **4. SEO:** `seo_service.PUBLIC_STUDY_PAGES_ENABLED = False` tira `Allow: /compartilhado/` do `robots.txt` e os
  estudos do sitemap enquanto a rota não existe; o 1.0 liga. Testes nos dois estados.
- **5. Cópia na tela do estudo:** a barra flutuante copia citação indireta ABNT com a página do estudo
  (`formatIndirectCitationWithLocator` em `referenceScopes.ts`). `formatQuoteText` ficou (tem testes próprios).
- **6. Teste:** `superclasses.test.mjs` normaliza CRLF ao ler arquivos; passa também no worktree.
- **Testes:** `feature-102-correcoes-reservadas.test.mjs` (5), `test_seo_public_pages_flag.py` (3); ajustados
  `feature-068-revisao-hub`, `review-hub-view`, `feature-086-digitalizar-caderno-estudo` (mais dois casos de "Tentar de
  novo") e `test_seo_and_public_presence` (estado ligado). Navegador: hub com duas entradas em 1366 e 375 px,
  rodapé, `robots.txt` e sitemap sem `/compartilhado/`. A tela de erro passageiro da digitalização e a cópia no
  estudo foram conferidas só pelos testes (o servidor de validação não tem o motor de leitura).

## Fecho do lote 2 do 0.10 (2026-11-07)

- **Features:** F0.10.05 (`0a131bd`), F0.10.06 (`00512e6`), F0.10.07 (`5297907`), F0.10.08 (`c6a8fd0`), F0.10.10
  (`45e1589`). Não há F0.10.09. **Roadmap 0.10 concluído.**
- **Suítes:** `npm test` 749/749 e `pytest` completo 788 aprovados e 4 pulados (sozinho, banco descartável,
  `LEITORUM_SECONDARY_BACKUP_DIR=""`, `LEITORUM_STORAGE_ROOT=""`); build ok.
- **Falha antiga corrigida em commit próprio** (`b13db1c`): quatro testes de código-fonte (`theme-contrast-tokens`,
  `dashboard-theme-contrast`, `feature-077-shell-mobile`, `friends`) falhavam quando o arquivo lido estava com CRLF
  — no checkout principal, o `DigitizeNotebookView.vue` passou a sair com CRLF depois do merge. Novo
  `tests/helpers/normalize-eol.mjs`, importado por eles.
- **Conversa em worktree:** cada commit foi levado ao `main` por fast-forward e o build refeito no checkout
  principal. Push e `Restart-Service -Name Leitorum` ficam com o usuário.

## F0.11.01 — Estados de leitura do livro (2026-11-09)

- **Spec, plano e tarefas:** `specs/103-estados-leitura-livro/`. Primeira feature do Roadmap 0.11. **Com migração**
  (`0034_book_reading_state`).
- **Banco:** `books.reading_state` (`quero_ler`, `lendo`, `lido`, `abandonado` ou nulo, com `CHECK` na coluna),
  `reading_started_on` e `reading_finished_on` (datas), índice `ix_books_user_reading_state`. `ADD COLUMN` simples
  (recriar `books` no SQLite esbarraria no `RESTRICT` de `chapters`); `downgrade` com `DROP COLUMN`. Livros antigos
  ficam sem estado.
- **API:** `BookPatch` aceita os três; `apply_reading_state_rules` (em `routers/books.py`) preenche início ao passar a
  "Lendo" e fim ao passar a "Lido" quando vazios e recusa fim antes do início (422). `GET /api/books/{id}` zera os
  três para quem não é o dono. Exportação do livro só leva o estado quando quem exporta é o dono
  (`ExportOptions.include_reading_state`); o `.zip` da conta e a sincronização levam sempre (são do próprio dono).
- **Tela:** `components/books/BookReadingState.vue` na página do livro (radiogroup com setas, datas, grava com
  `expected_version`; durante a gravação usa `aria-busy` em vez de desabilitar, para não perder o foco); selo e
  filtro "Leitura" na biblioteca (`useLibraryFilter`, `caderno_library_reading_state` no `localStorage`).
- **Snapshot:** o script `migrar_com_backup.py` previsto na spec não foi criado — o `migrations/env.py` já faz o
  snapshot validado antes de qualquer migração e aborta se falhar.
- **Testes:** `test_book_reading_state.py` (10, inclusive migração subindo e descendo com dados fictícios e o snapshot
  antes da 0034) e `feature-103-estados-leitura.test.mjs` (5); vizinhos passando; build ok. Navegador (banco
  temporário migrado): estados, datas automáticas, recusa de fim < início, setas com foco, selo, filtro lembrado,
  contraste nos 10 temas (mínimo 4,76:1), 320 px sem rolagem lateral.
- **Implantação (banco ativo):** o `iniciar.py` recusa subir com migração pendente. Procedimento:
1. Parar o serviço (PowerShell como administrador): `Stop-Service -Name Leitorum`.
  2. Migrar, na pasta `caderno-leitura-0.1\backend` do checkout principal:
     `.\.venv\Scripts\python.exe -m alembic upgrade head`. Antes de mexer no banco, o Alembic cria e valida o
     snapshot `backups\caderno-pre-migracao-AAAAMMDD-HHMMSS.db` (com cópia na segunda pasta de backups, se configurada)
     e aborta a migração se o snapshot falhar.
  3. Conferir o snapshot: `.\.venv\Scripts\python.exe -m app.services.maintenance verificar-snapshot <caminho>`.
  4. Iniciar o serviço: `Start-Service -Name Leitorum` (ou `Restart-Service`).

## F0.11.02 — Bandeja de triagem por capítulo (2026-11-09)

- **Spec, plano e tarefas:** `specs/104-bandeja-triagem-capitulo/`. **Com migração** (`0035_inbox_capture_chapter`).
- **Banco:** `inbox_captures.chapter_id` (FK para `chapters`, `ON DELETE SET NULL`) e índice
  `ix_inbox_captures_user_chapter_status`. `ADD COLUMN` simples; `downgrade` com `DROP COLUMN`.
- **API:** criar/editar captura com `chapter_id` (capítulo de livro do próprio leitor e fora da lixeira, senão 404
  "Capítulo associado não encontrado."); o capítulo define o livro; trocar só o livro limpa o capítulo; `null`
  explícito limpa o capítulo. `GET /api/inbox?chapter_id=` e `GET /api/inbox/book-tray?book_id=` (contagens das
  pendentes por capítulo e sem capítulo).
- **Tela:** captura rápida com "Capítulo (Opcional)"; a página do livro informa livro e capítulo abertos
  (`useQuickCapture().setPageContext`), então o botão global "Capturar" já vem preenchido. `ChapterTray.vue` na
  área do capítulo (recolhível; "Virar estudo", "Arquivar", "Abrir na Mesa de Triagem", "Capturar neste capítulo";
  texto recortado em 3 linhas — uma regra global troca o `display` de `<p>`, por isso há `max-height` além do
  `line-clamp`); contagem nas pílulas dos capítulos; linha "N capturas do livro sem capítulo". Importar escolhe o
  capítulo da captura promovida; o cartão da Mesa mostra "Livro · Capítulo" e edita o capítulo; a Mesa aceita
  `?livro=ID`.
- **Testes:** `test_inbox_chapter_tray.py` (6, inclusive migração e snapshot antes da 0035) e
  `feature-104-bandeja-capitulo.test.mjs` (5); vizinhos passando; build ok. Navegador (banco temporário): contagens,
  arquivar, captura global preenchida com livro e capítulo, "Virar estudo" com capítulo na Importar, Mesa filtrada,
  contraste nos 10 temas (mínimo 5,35:1), 320 e 375 px sem rolagem lateral.
- **Implantação:** o banco ativo ainda está antes da 0034; o mesmo `alembic upgrade head` aplica 0034 e 0035 com um
  snapshot antes (procedimento no HANDOFF).

## F0.11.03 — Importar destaques do Kindle e do Kobo (2026-11-09)

- **Spec, plano e tarefas:** `specs/105-importar-kindle-kobo/`. **Sem migração.**
- **Parsers** (`services/ereader_import/`): `kindle.py` lê `My Clippings.txt` (BOM, CRLF, cabeçalho em inglês ou
  português, título com parênteses, fim de posição abreviado "100-02", marcadores ignorados, seleção ajustada vira um
  destaque só — o mais longo —, nota juntada ao destaque do mesmo lugar); `kobo.py` lê `KoboReader.sqlite` numa
  cópia temporária aberta `mode=ro`, com `quick_check`, só `SELECT` em `Bookmark`/`content`, até 50 mil marcações;
  a cópia é apagada no `finally`. `detect_format` reconhece pelo conteúdo.
- **API:** `POST /api/inbox/ereader/preview` (só lê: por livro, contagens, duplicatas e sugestão de livro do acervo
  — título normalizado, também sem os parênteses finais que o Kindle anexa, e sobrenome do primeiro autor) e
  `POST /api/inbox/ereader/import` (arquivo + escolhas `existing`/`create`/`skip`). Cada destaque vira captura
  `inbox` sem capítulo; `source_hint` como `Kindle · p. 32 · pos. 488–489 · 03/03/2025`; duplicata = mesmo livro +
  texto + origem. Limites: Kindle 20 MB, Kobo 200 MB (leitura em blocos de 1 MB).
- **Tela:** `views/EreaderImportView.vue` em `/inbox/importar-leitor` (nome `ereader-import`, registrado nos contratos de
  responsividade das specs 076 e 081), botão na Mesa de Triagem.
- **Testes:** `test_ereader_import.py` (11, com `My Clippings.txt` e `KoboReader.sqlite` sintéticos) e
  `feature-105-importar-kindle-kobo.test.mjs` (3); vizinhos e guardas de rotas passando; build ok. Navegador (banco
  temporário): Kindle e Kobo de ponta a ponta, reenvio sem duplicar, capturas na linha "sem capítulo" da bandeja,
  contraste nos 10 temas (mínimo 5,49:1), 320/375/768/1024/1440 px sem rolagem lateral.

## F0.11.04 — ISBN sob demanda (2026-11-09)

- **Spec, plano e tarefas:** `specs/106-isbn-sob-demanda/`. **Com migração** (`0036_book_isbn_publisher`) e **uma saída
  de rede nova**, só a pedido.
- **Banco:** `books.isbn` (ISBN-13 sem separadores), `publisher` e `publication_place`, índice `ix_books_user_isbn`.
- **Busca** (`services/isbn_service.py`): `normalize_isbn` (ISBN-10/13, dígito verificador, 10 → 13); `lookup_isbn`
  consulta do **servidor** a BrasilAPI e, se não achar, a Open Library (`httpx`, 5 s, sem seguir redirecionamentos,
  resposta até 512 KB, `User-Agent: Leitorum`, só o ISBN sai). `GET /api/books/isbn/{isbn}` → sugestão (com
  `existing_book` se o leitor já tem o ISBN), 422 inválido, 404 não encontrado ou desligado, 503 fora do ar.
  `LEITORUM_ISBN_LOOKUP=off` desliga; `/api/system/status` informa `isbn_lookup_enabled`. Transporte trocável
  (`set_transport`) para testes — nenhum teste vai à internet.
- **Tela:** `components/books/IsbnLookup.vue` no cadastro (gaveta) e na edição do livro: confere o ISBN antes de
  buscar, mostra a sugestão com a fonte, "Usar estes dados" preenche só o que está vazio (ou tudo, se marcado),
  avisa ISBN repetido. A página do livro mostra "Editora · Local · ISBN". A referência ABNT dos Destaques passa a
  sair com "Local: Editora, ano." (`[S. l.]`/`[s. n.]` para o que faltar); a biblioteca de destaques devolve
  `book_publisher` e `book_publication_place`. Exportações levam os três campos.
- **Landing:** "Conexões externas" inclui a busca pelo ISBN ("sempre a seu pedido"); o Desafio F12 explica que capa por
  endereço e ISBN saem do servidor, por isso não aparecem na lista do navegador. CSP inalterada.
- **Testes:** `test_isbn_lookup.py` (11, com `httpx.MockTransport`) e `feature-106-isbn.test.mjs` (4); vizinhos
  passando; build ok. Navegador (servidor de validação com transporte falso, sem rede): cadastro pelo ISBN-10,
  inválido recusado sem ir à rede, autor digitado preservado, aviso de ISBN repetido, "não encontrado", contraste nos
  10 temas (mínimo 5,49:1), 375 px sem rolagem lateral.
- **Implantação:** o mesmo `upgrade head` do HANDOFF agora aplica 0034, 0035 e 0036.

## F0.11.05 — Referências em 3 escopos (2026-11-09)

- **Spec, plano e tarefas:** `specs/107-referencias-tres-escopos/`. Só frontend; sem migração.
- **Formatos** (`utils/referenceFormats.ts`, puro): ABNT (NBR 6023, via `formatReferenceABNT`), APA 7ª ed. (iniciais,
  partículas ignoradas, hífen "J.-P.", `&` antes do último, reticências acima de 20 autores, `(s.d.)`), BibTeX `@book`
  (chave `sobrenome+ano+palavra`, escape numa passada só — escapar em etapas transformava `\` em
  `\textbackslash\{\}` —, nome único entre chaves, `chapter`/`pages`/`note` no trecho) e CSL-JSON `type: book`
  (`page` e `note` no trecho). Chamadas ABNT e APA (`p.`/`pp.`, `pos.`), `bibliography()` com ordem alfabética e chaves
  únicas (`a`, `b`, …), `missingReferenceFields`.
- **Tela:** `components/references/ReferencePanel.vue` (gaveta com abas ABNT/APA/BibTeX/CSL-JSON, Copiar com HTML para
  ABNT/APA, Baixar, aviso do que falta com atalho para Editar livro, chamada do trecho, obras citadas "como você
  escreveu", só em texto). As abas têm estilo próprio: a regra global de botões exclui `role="tab"`. Na página do
  livro (botão e menu "Referência"), na do estudo (menu "Mais opções do estudo") e "Baixar bibliografia" na Biblioteca
  sobre os livros filtrados.
- **Testes:** `feature-107-referencias.test.mjs` (8); vizinhos e guarda de tokens (075 recusou `--color-focus`, que não
  existe; usado `--ring-focus`) passando; build ok. Navegador (dados fictícios): quatro formatos com trecho, copiar
  (texto + HTML), baixar `.txt`/`.bib`, obras citadas, aviso de campos ausentes, bibliografia BibTeX dos 6 livros,
  contraste nos 10 temas (mínimo 5,11:1), 375 px sem rolagem lateral (conferido pela captura).

## Fecho do lote 1 do 0.11 (2026-11-09)

- **Features:** F0.11.01 (`88f8961`, migração 0034), F0.11.02 (`ce69ff0`, migração 0035), F0.11.03 (`a14abe8`),
  F0.11.04 (`f42ac67`, migração 0036), F0.11.05 (`a1d3782`).
- **Suítes:** `npm test` 774/774 (no checkout principal) e `pytest` completo 825 aprovados e 4 pulados (sozinho, banco
  descartável); build ok.
- **Falha de feature anterior, em commit próprio** (`d256593`): o `alembic check` (`test_migration_matches_models`)
  acusou a `0035`: a chave estrangeira de `inbox_captures.chapter_id` foi criada sem nome (`ADD COLUMN ... REFERENCES`),
  e o SQLite só guarda o nome de chave declarada na tabela. A migração passou a usar o modo batch (recria
  `inbox_captures`, que nenhuma tabela referencia) com `fk_inbox_captures_chapter_id_chapters`. Ela ainda não tinha sido
  aplicada no banco ativo; os testes de migração da F0.11.02 (subir com captura fictícia e descer) continuam passando.
- **Lição:** chave estrangeira em migração nova vai por `batch_alter_table` com nome da convenção; `ADD COLUMN` serve
  para colunas sem FK (como na 0034 e na 0036).

## F0.11.06 — Léxico de conceitos e `[[conceito:…]]` (2026-11-12)

- **Spec, plano e tarefas:** `specs/108-lexico-conceitos/`. Primeira feature do lote 2 do 0.11. **Sem migração.**
- **Léxico derivado** (`services/concept_lexicon.py`): `parse_concepts` lê a seção Conceitos (`- **Termo**: def`,
  `**Termo** — def`, `Termo: def`, `Termo – def`, `### Termo` + parágrafo; termo de até 80 caracteres e 8 palavras;
  o resto é ignorado); `concept_key` sem acento/caixa (`mimese`); plural simples fundido só se a forma singular existe;
  `extract_concept_mentions` com trecho legível (colchetes removidos). Só estudos do próprio leitor, fora da lixeira.
- **API** (`routers/concepts.py`): `GET /api/concepts?q=&page=&per_page=`, `/api/concepts/candidates`,
  `/api/concepts/{key}` (404 se não existir).
- **Tela:** `views/LexiconView.vue` (`/conceitos`, rota `lexicon`) e `views/ConceptView.vue` (`/conceitos/:key`, rota
  `concept`), com entradas "Léxico" na barra secundária, no menu "Mais" do celular e no menu do usuário; rotas nos
  contratos 076/081. Markdown: `[[conceito:Termo]]` → `<a class="study-concept-mention">` (antes das menções a estudo,
  fora de `code`); `MarkdownContent` navega para o conceito. Editor: `[[` sugere estudos e conceitos
  (`[[conceito:` filtra só conceitos) e insere `[[conceito:Termo]]`.
- **Testes:** `test_concept_lexicon.py` (4) e `feature-108-lexico.test.mjs` (4); vizinhos passando; build ok. Navegador
  (dados fictícios): léxico, link do estudo para o conceito, página com definições e menções, autocompletar no
  editor, contraste nos 10 temas (mínimo 5,35:1), 375 e 1024 px sem rolagem lateral.

## F0.11.07 — Validador de paráfrase (2026-11-12)

- **Spec, plano e tarefas:** `specs/109-validador-parafrase/`. Segunda feature do lote 2 do 0.11. **Sem migração.**
- **Cálculo no navegador** (`utils/paraphraseCheck.ts`): frases do Resumo, Explicação e Conceitos (6+ palavras, sem
  Markdown, sem trechos entre aspas, `>` ou marcados como citação literal) contra janelas de 1 a 3 frases da fonte;
  Jaccard de trigramas de palavras + maior sequência comum. **Cópia** (≥ 0,50 ou 12+ palavras seguidas), **Muito
  próxima** (0,25 a 0,49). Índice invertido de trigramas (200 mil palavras: verificação < 300 ms no teste).
  `markAsQuote` põe aspas e a chamada `(SOBRENOME, ano, p. )`.
- **Fontes** (`services/paraphrase_sources.py`, `routers/paraphrase.py`): `GET /api/studies/{id}/paraphrase-sources`
  e `GET /api/chapters/{id}/paraphrase-sources` — só **texto do livro**: capturas da Mesa do mesmo livro e citações
  literais (`quote`) de outros estudos do mesmo livro; as `quote` do próprio estudo voltam como `declared_quotes`.
  **O fichamento (`source_response`) não é fonte**: é o texto que vira as seções na importação ou a página manuscrita
  na digitalização (correção feita na execução; registrada na spec).
- **Tela:** `components/studies/ParaphrasePanel.vue` na edição do estudo e na importação (fechado por padrão;
  atualiza 400 ms depois de parar de digitar; "Marcar como citação").
- **Testes:** `test_paraphrase_sources.py` (3) e `feature-109-parafrase.test.mjs` (8); vizinhos passando; build ok.
  Navegador (dados fictícios): edição e importação, cópia e "muito próxima", paráfrase real não sinalizada, citação
  declarada fora, "Marcar como citação", contraste nos 10 temas (mínimo 5,19:1), 375 px sem rolagem lateral e botões
  de 46 px.

## F0.11.08 — Evolução da revisão (2026-11-12)

- **Spec, plano e tarefas:** `specs/110-evolucao-revisao/`. Terceira feature do lote 2 do 0.11. **Migração `0037`**
  (`study_highlights.difficulty_weight` preenchida pela última nota; tabela `concept_reviews`), **não aplicada ao
  banco ativo**.
- **Peso e fila** (`services/review_weights.py`): `peso = 0,5 × anterior + 0,5 × alvo` (difícil 1, médio 0,5, fácil 0);
  intervalo 1/3/7/14 dias pelo peso; fila nunca revisados → vencidos → demais, do mais pesado. Sem peso guardado vale
  o equivalente da última nota (`effective_weight`). Os baldes seguem pela última nota.
- **Cartões de conceito** (`services/concept_review_service.py`): `GET /api/review/items?kind=concept` (livro,
  capítulo, balde, `fragile=true`), `POST /api/review/concepts/{key}/record`; com `kind=concept`, `/review/stats`
  devolve baldes e totais dos cartões. **Conceitos frágeis**: peso ≥ 0,6 pelo cartão ou pela média das perguntas dos
  estudos que definem o conceito; `GET /api/review/fragile-concepts`; `fragile` no léxico.
- **Memória do Dia** (`services/daily_memory.py`, `GET /api/dashboard/memory?tz_offset=`): 30+ dias; aniversário →
  mesmo dia do mês → sorteio fixo do dia; `hidden` e lixeira fora.
- **Tela:** filtro "Conceitos" e verso com definições (`ReviewStatsHeader`, `ReviewCard`, `useReviewSession` grava no
  endpoint certo), `FragileConceptsPanel.vue` na Central, etiqueta "Frágil" no Léxico e no conceito,
  `DailyMemoryCard.vue` no Painel (`utils/timeAgo.ts`).
- **Testes:** `test_review_weights.py`, `test_concept_reviews.py`, `test_daily_memory.py`, `test_migration_0037.py`
  (13) e `feature-110-revisao.test.mjs` (3); vizinhos (104 no backend, 85 no frontend) e build ok. Navegador (dados
  fictícios): Memória do dia, prática de conceitos gravando em `/review/concepts/…`, bloco de frágeis, etiqueta;
  contraste ≥ 4,83:1 nos 10 temas; 375 px sem rolagem lateral; alvos de 44–46 px.

## F0.11.09 — Receptor KOReader/Readest (2026-11-12)

- **Spec, plano e tarefas:** `specs/111-receptor-koreader-readest/`. Quarta feature do lote 2 do 0.11. **Migração
  `0038`** (tabela `receiver_tokens`: um token por leitor, só o SHA-256 e o começo), **não aplicada ao banco ativo**.
- **Token** (`services/receiver_tokens.py`): `lt_` + 32 bytes; `GET/POST/DELETE /api/account/receiver-token`;
  autenticação por `Authorization: Token …` (ou `Bearer`), recusa conta inativa, grava o último uso.
- **Readest** (`routers/receiver.py`): API compatível com o Readwise v2 em `/api/receptor/readwise/v2`: `GET auth/`
  (204) e `POST highlights/` (com e sem barra). `ereader_import/readwise.py` agrupa por título/autor e pula marcadores
  de página; `service.receive_parsed` escolhe o livro pela regra da F0.11.03 (ou cria) e grava na Mesa sem duplicar.
  Limites: 1000 destaques, 20 mil caracteres, 25 MB. `origin_guard` isenta só `/api/receptor/` (só token vale ali).
  Log só com contagens.
- **KOReader** (`ereader_import/koreader.py`): JSON do exportador (`version: "json/…"`, um livro ou `documents`),
  reconhecido por `detect_format`; a tela virou "Importar de leitor digital" e aceita `.json`.
- **Tela:** `components/settings/ReceiverTokenCard.vue` em Ajustes → Leitura (URL, token mostrado uma vez, gerar
  outro, revogar, instruções do Readest e do KOReader).
- **Testes:** `test_receiver.py` (5), `test_ereader_koreader.py` (4), `test_migration_0038.py` (1),
  `feature-111-receptor.test.mjs` (2); o teste da F0.11.03 passou a esperar o rótulo novo do botão da Mesa. Vizinhos
  (170 no backend, 69 no frontend) e build ok. Navegador (dados fictícios): gerar token, envio no formato do Readest
  chegando à Mesa (livro existente e livro novo; marcador pulado), importação de JSON do KOReader; contraste ≥ 5,35:1
  nos 10 temas; 375 px sem rolagem lateral depois de encurtar o rótulo "Gerar outro".

## F0.11.10 — Recorte de foto na digitalização (2026-11-12) e fecho do lote 2 do 0.11

- **Spec, plano e tarefas:** `specs/112-recorte-foto-digitalizacao/`. Quinta feature do lote 2. **Sem migração** e
  sem mudança de API.
- **Geometria pura** (`utils/photoCrop.ts`): recorte em frações da imagem girada; alças, mover, limites (mínimo 10%),
  giro de 90° (o recorte acompanha), tamanho de saída com redução até 40 MP, transformação do `canvas`, descrição.
- **Composable** (`useDigitizeDraft`): fase `adjust`; `prepare(file)` abre a etapa, `read(file)` lê o recortado (ou o
  original), `discardAdjust()` volta; `choose(file)` continua lendo direto (testes da 086 intactos).
- **Tela** (`components/digitize/PhotoCropper.vue`): "Ajustar a foto" com máscara, 8 alças de 44 px (ponteiro e
  teclado; setas 1%, Shift 5%), giro, "Ler a página", "Usar a foto inteira", "Escolher outra foto"; EXIF por
  `createImageBitmap(..., { imageOrientation: 'from-image' })`; foto com menos de 300 px no lado menor é lida direto.
- **Testes:** `feature-112-recorte-foto.test.mjs` (5). Navegador (imagem fictícia gerada na página; servidor de
  validação com leitura falsa): arraste, teclado, giro, envio de 1230×1240 px conferido no servidor e com a orientação
  certa, "Usar a foto inteira" enviando a original; contraste ≥ 4,76:1 nos 10 temas; 375 px sem rolagem lateral.
  Achado e corrigido: a seta numa alça também movia o recorte inteiro (evento subindo); agora para na alça.
- **Fecho do lote 2 do 0.11 (F0.11.06 a .10):** `npm test` 796/796, `pytest` 854 aprovados e 4 pulados (banco
  descartável), build ok; nenhuma falha de feature anterior.

## F0.11.11 — Cadernos de síntese com transclusão (2026-11-14)

- **Spec, plano e tarefas:** `specs/113-cadernos-sintese/`. Primeira feature do lote 3 do 0.11 (último item do
  roadmap). **Migração `0039`** (tabela `synthesis_notebooks`, com `version` e `deleted_at`), **não aplicada ao banco
  ativo**.
- **Marcas** (cada uma sozinha na linha, fora de bloco de código): `![[Título|id]]` (estudo inteiro),
  `![[Título|id#resumo|explicacao|conceitos|referencias]]` (seção), `![[destaque:id]]`. Mesmo analisador no servidor
  (`services/synthesis_service.py`) e no navegador (`utils/synthesisEmbeds.ts`), com os mesmos casos nos testes.
- **API** (`routers/syntheses.py`): lista, lixeira própria (30 dias, limpeza ao listar), criar, ler, `PATCH` com
  versão (409), excluir/restaurar/excluir de vez, `GET /{id}/resolved` (resolve só conteúdo do próprio leitor e fora da
  lixeira; senão "Trecho indisponível", sem vazar nada; limite de 200 trechos), `GET /{id}/export` (Markdown com os
  trechos resolvidos em citação + origem, cercados de linhas em branco). O pacote da conta inclui `sinteses/`.
- **Tela:** `views/SynthesesView.vue` (`/sinteses`, com "Excluídos"), `views/SynthesisView.vue` (`/sinteses/:id`, ler e
  editar, aviso de alterações), `components/synthesis/EmbedBlock.vue` e `InsertEmbedDialog.vue` (`<dialog>`; o
  fechamento avisa o pai na hora). Menus "Sínteses" (barra, "Mais", usuário); rotas nos contratos 076/081 (linhas 30 e
  31).
- **Testes:** `test_synthesis.py` (3), `test_migration_0039.py` (1), `feature-113-sinteses.test.mjs` (3); vizinhos (78
  no backend, 112 no frontend) e build ok. Navegador (dados fictícios): criar, inserir 3 trechos pelo diálogo (na
  posição do cursor, em linha própria), marca no meio do parágrafo avisada, trecho atualizado depois de editar o
  estudo, origem na lixeira como indisponível, exportação, Excluídos; contraste ≥ 4,76:1 nos 10 temas; 375 e 1024 px sem
  rolagem lateral. Achados e corrigidos: diálogo que não reabria (dependia do evento nativo `close`) e exportação que
  colava a linha seguinte na citação.

## Fecho do Roadmap 0.11 (2026-11-14)

- Suítes completas depois da F0.11.11: `npm test` 799/799; `pytest` 857 aprovados, 4 pulados e **1 falha
  intermitente** de feature anterior (086, `test_client_disconnect_kills_engine_and_cleans`): a desconexão simulada
  pela contagem de chamadas chegava antes de o motor falso subir quando a máquina estava carregada (a suíte levou 20
  minutos, o dobro do normal). O produto estava certo; o teste passou a desconectar só depois que o motor gravou o
  rastro. Commit próprio `1de8d06`; conferido 8 vezes seguidas; arquivo de digitalização inteiro 37/37 duas vezes.
- Roadmap 0.11 concluído: F0.11.01 a F0.11.11. Em 2026-11-14 o usuário migrou o banco ativo até a 0039 (snapshot
  validado em `D:\Leitorum\backups\`, a raiz de armazenamento) e reiniciou o serviço, que funciona. (Antes: sem as
  migrações 0034 a 0039, procedimento do
  HANDOFF, pelo usuário).

## F0.12.01 — Versão no rodapé e "Evolução das versões" (2026-11-14)

- **Contexto:** o usuário renomeou o Roadmap 1.0 para **0.12** (`docs/contexto/ROADMAP-0.12.md`) e pediu a versão no
  rodapé (por norma estabelecida) e uma tela escondida com a evolução de cada roadmap. Spec, plano e tarefas em
  `specs/114-versao-evolucao/`. **Sem migração.** Os estudos publicados na web (antigo rascunho 114) viraram a spec
  **115**, ainda não aprovada.
- **Versão:** SemVer 2.0.0; fonte única `caderno-leitura-0.1/VERSION` = `0.12.0-alpha.1` (estava parada em
  `0.2.0-alpha.1`). Backend lê o arquivo (`app/__init__.py`); Vite embute `__APP_VERSION__`; `package.json` e
  `package-lock.json` acompanham. `utils/appVersion.ts` (`parseSemver` com a expressão oficial do semver.org,
  `fullVersion` com o commit como metadado de build).
- **Rodapé** (`App.vue`, o rodapé real; `AppFooter.vue` não é usado): `v0.12.0-alpha.1`, sem link, dica com
  `+<commit>`. Painel de Sistema mostra a versão da interface ao lado da do servidor.
- **Tela** `views/VersionsView.vue` em `/sobre/versoes` (rota `versions`, `public` e `noindex`; o servidor já manda
  `X-Robots-Tag: noindex`), só por um botão `.quiet` no fim do Sobre. Linha do tempo de `data/versionHistory.ts`
  (0.1 a 0.12, escrita à mão dos documentos do projeto, com fontes no cabeçalho do arquivo).
- **Testes:** `test_app_version.py` (2) e `feature-114-versoes.test.mjs` (4: SemVer, utilitário, histórico ordenado com
  `alpha.N` = entregas, rodapé sem link e nenhum menu apontando para a tela); vizinhos verdes; build ok. Navegador:
  rodapé com dica `0.12.0-alpha.1+e57d494`, botão de 46 px no Sobre, tela com 12 roadmaps, `noindex`, contraste ≥
  5,11:1 nos 10 temas, 375 e 1024 px sem rolagem lateral.

## F0.12.02 — Estudos publicados na web (2026-11-14)

- **Spec, plano e tarefas:** `specs/115-estudos-publicados/`. Segunda feature do 0.12. **Migração `0040`**
  (`studies.published_at` + índice), **não aplicada ao banco ativo**. Versão `0.12.0-alpha.2`.
- **Regra:** publicar é escolha explícita por estudo, à parte da visibilidade ("público" continua sendo da instalação).
  `POST/DELETE /api/studies/{id}/publication` (só o dono), `GET /api/studies/published` (registrado antes do router de
  estudos para não cair em `/studies/{id}`).
- **Página** `GET /compartilhado/{id}` (`routers/public_studies.py`, `services/public_study_service.py`): HTML do
  servidor, sem JavaScript, só título, 4 seções, referência ABNT simples e nome de exibição; `<title>`, description,
  canonical (`APP_BASE_URL`), Open Graph, JSON-LD `Article`; claro/escuro pelo sistema. 404 igual para não publicado,
  lixeira, livro na lixeira, conta inativa e id inexistente (`noindex`, `no-store`). `Cache-Control: public, no-cache`.
- **Markdown restrito** (`services/public_markdown.py`): escape antes de tudo; títulos (rebaixados), parágrafos,
  listas, citações, código, negrito, itálico, links só `http(s)` com `rel="nofollow ugc noopener noreferrer"`; imagens
  fora; `[[conceito:X]]` → termo; `[[Título|id]]` → link só se o estudo citado também estiver publicado e disponível.
- **SEO:** `PUBLIC_STUDY_PAGES_ENABLED = True`; `robots.txt` com `Allow: /compartilhado/`; sitemap só com publicados e
  disponíveis. Os testes da F0.10.10 (`test_seo_public_pages_flag.py`) e do sitemap foram ajustados à regra nova.
- **Tela:** `components/sharing/PublishToWebCard.vue` dentro do modal de compartilhar do estudo (o que sai e o que não
  sai, copiar/abrir/despublicar, aviso sobre exposição); `components/settings/PublishedStudiesCard.vue` em Ajustes →
  Perfil.
- **Testes:** `test_public_markdown.py` (5), `test_public_studies.py` (3), `test_migration_0040.py` (1),
  `feature-115-publicar.test.mjs` (2); vizinhos verdes; build ok. Navegador (dados fictícios): publicar pelo modal,
  página pública só com os campos permitidos, contraste 8,11:1 no claro e no escuro, 375 px sem rolagem lateral,
  despublicar pela lista de Ajustes. **Achados e corrigidos:** com `max-age=300` o navegador ainda mostrava a página
  despublicada por até 5 minutos (trocado por `no-cache`); a captura de erro da página pegava qualquer exceção como 404
  (estreitada para `HTTPException`).

## F0.12.03 — Importadores (2026-11-15)

- **Spec, plano e tarefas:** `specs/116-importadores/`. Terceira feature do 0.12. **Sem migração.** Versão
  `0.12.0-alpha.3`.
- **Formatos** conferidos no código aberto e nos arquivos de exemplo do BookWyrm (Goodreads, StoryGraph) e no código
  do BookWyrm e do Omnivore. **Readwise sem conferência** (exportação exige login; sem exemplo público): leitor por nome
  de coluna, tolerante; pedir ao usuário um teste com o arquivo real.
- **Biblioteca** (`services/library_import/`, `routers/library_import.py` antes do roteador de livros):
  `POST /api/books/import-library/preview|import`. Detecção pelo cabeçalho; ISBN sem `="…"`; datas `AAAA/MM/DD` e ISO;
  estantes → estados (`to-read`→Quero ler, `currently-reading`/`reading`→Lendo, `read`→Lido,
  `did-not-finish`/`stopped-reading`→Abandonado); autores juntados com "; "; CSV com BOM, `;` e CRLF; até 10 MB e 20
  mil linhas. Casamento com o acervo por ISBN ou título+sobrenome; criar/atualizar/pular (padrão: pular os já
  existentes); resenhas opcionais viram capturas ("Resenha do Goodreads · data"); estrelas não entram.
- **Destaques:** `ereader_import/readwise_csv.py` e `omnivore.py` (ZIP só na memória: 50 MB, 5 mil arquivos, 200 MB
  descompactados, 20 MB por arquivo; `highlights/<slug>.md` com `> trecho` + nota) na tela "Importar de leitor
  digital", que passou a aceitar `.csv` e `.zip`.
- **Tela:** `views/LibraryImportView.vue` (`/livros/importar`, rota `library-import`, contratos 076/081 linha 33) e
  link "Importar de outro serviço" na página Livros.
- **Testes:** `test_library_import.py` (5) e `test_ereader_readwise_omnivore.py` (4); `feature-116-importadores` (2);
  vizinhos verdes; build ok. Navegador (arquivos fictícios): Goodreads com prévia (livro já existente casado por
  título/autor, novo com ISBN), atualizar + criar + resenha; Readwise na tela de leitor digital; contraste ≥ 4,76:1 nos
  10 temas; 375 px sem rolagem lateral, seletores de 46 px.
- **Correção à parte** (`b40cf43`): a classe `visually-hidden` era usada sem definição em telas antigas
  (`EreaderImportView`, `CaptureItemCard`) e o texto para leitor de tela aparecia; agora é global em `style.css`.

## F0.12.04 — Feeds RSS, Atom e JSON (2026-11-15)

- **Spec, plano e tarefas:** `specs/117-feeds/`. Quarta feature do 0.12. **Sem migração.** Versão `0.12.0-alpha.4`.
- **Feeds da instalação** (`services/feed_service.py`, `routers/feeds.py`): `/feed.xml` (RSS 2.0, com
  `content:encoded`, `dc:creator`, `atom:link` self), `/feed.atom` (Atom 1.0) e `/feed.json` (JSON Feed 1.1), com os 50
  estudos publicados e disponíveis mais recentes (mesma regra e mesmos campos da página pública; nada de feed por
  usuário). XML pelo `ElementTree` (escape garantido); o Atom usa nomes simples com `xmlns` na raiz para não registrar
  espaço de nomes padrão no processo (isso quebraria o RSS). `Cache-Control: public, no-cache` + `ETag` → 304.
- **Página pública:** HTML das seções extraído para `render_sections` (página e feeds; links absolutos nos feeds) e
  `<link rel="alternate">` dos três feeds no `<head>`. `robots.txt` permite os feeds.
- **Ajustes → Publicados na web:** os três endereços com "Copiar".
- **Testes:** `test_feeds.py` (3: feed vazio válido; só publicados, ordem, escape de `<`, `&` e `]]>`, nada privado;
  ETag/304 e descoberta) e `feature-117-feeds` (1); vizinhos verdes; build ok. Navegador: feeds no servidor de
  validação; cartão em Ajustes em 375 px, botões de 46 px. Os links dos feeds usam `APP_BASE_URL`.

## F0.12.05 — Exportar o livro em JSON Canvas (2026-11-15)

- **Spec, plano e tarefas:** `specs/118-exportar-json-canvas/`. Quinta feature do 0.12. **Sem migração.** Versão
  `0.12.0-alpha.5`. **Decisão do usuário:** só a exportação; o quadro na tela saiu na 0.9 e não volta.
- **Exportação** (`services/json_canvas_export.py`, `GET /api/books/{id}/canvas/export`): arquivo `<título>.canvas` no
  formato aberto JSON Canvas 1.0 (Obsidian). Cada estudo fora da lixeira vira nó de texto (`## Título` + Resumo ou a
  primeira seção preenchida; nada de notas nem fichamento). Posições, tamanhos e cores salvos no quadro antigo são
  mantidos; molduras viram grupos; relações viram setas com rótulo. Estudos sem posição entram numa coluna (grupo) por
  capítulo, à direita do resto. Ids estáveis (`study-`, `frame-`, `chapter-`, `relation-`).
- **Modal "Exportar anotações":** formato "JSON Canvas (Obsidian)" só no escopo livro; esconde as opções de documento.
- **Testes:** `test_json_canvas_export.py` (3) e `feature-118-json-canvas` (2); build ok; navegador com dados fictícios.
- **Fecho do lote 1 do 0.12:** `npm test` 811/811; `pytest` completo 884 passou, 4 pulados, depois de corrigir em
  commit próprio o teste antigo de indexação de `/compartilhado/1` (desde a F0.12.02 o estudo não publicado é 404 com
  `noindex`).

## F0.12.06 — Oclusão de imagem (2026-11-15)

- **Spec, plano e tarefas:** `specs/119-oclusao-de-imagem/`. Sexta feature do 0.12 (abre o lote 2). Versão
  `0.12.0-alpha.6`. **Migração `0041`** (só cria `image_occlusion_cards`); no banco ativo, pelo procedimento dos 4
  comandos.
- **Cartões sobre imagens** (`models/image_occlusion_card.py`, `services/image_occlusion_service.py`): retângulos em
  coordenadas relativas (0–1) sobre uma foto do estudo (`notebook_page`, no cofre); cada um é um cartão com os mesmos
  campos de revisão dos conceitos. Salvar é em lote (`PUT /api/studies/{id}/media/{media_id}/occlusions`): com id
  atualiza e mantém o histórico, sem id cria, o que sumiu é apagado; recorte aos limites, lado mínimo de 1%, até 50.
  Foto com cartões passa a "manter para sempre" e não pode voltar a expirar (409); apagar a foto apaga os cartões
  (CASCADE). A lista de fotos traz `occlusion_count`.
- **Revisão:** tipo `image` em `/review/stats` e `/review/items` (filtro "Imagens"); em "Todos" os cartões de imagem
  entram na mesma fila (ordem de prioridade única) e nos totais e baldes; nota em `POST /review/images/{id}/record`.
  `ReviewCard` mostra `OcclusionImage.vue` (todas as áreas cobertas, a perguntada destacada; "Revelar" abre só ela).
  A sessão guarda as notas por `tipo:id`.
- **Editor** (`components/ImageOcclusionEditor.vue`): SVG sobre a imagem; arrastar desenha, arrastar a área move, o
  canto redimensiona; Delete apaga, setas movem, Ctrl+Z desfaz (um clique só seleciona, sem entrar no histórico);
  resposta opcional por área. Entrada pelo painel "Folha original" ("Criar cartões nesta imagem" / "Cartões nesta
  imagem (N)") e por "Adicionar imagem para cartões" no menu do estudo. Tela cheia no celular, `touch-action: none`.
- **Testes:** `test_image_occlusion.py` (5, com a migração subindo e descendo) e `feature-119-oclusao` (3); o teste da
  110 passou a conferir o rótulo no mapa por tipo; `npm test` 814/814; vizinhos do backend 205; build ok. Navegador
  (imagem sintética, chave de cofre fictícia): desenhar 3 áreas, Delete e desfazer, salvar, revisar e avaliar; 375 px
  por toque; área perguntada × cobertas ≥ 3,63:1 nos 10 temas.

## F0.12.07 — Círculos de leitura com trava anti-spoiler (2026-11-15)

- **Spec, plano e tarefas:** `specs/120-circulos-de-leitura/`. Sétima feature do 0.12. Versão `0.12.0-alpha.7`.
  **Migração `0042`** (só cria `reading_circles`, `reading_circle_parts`, `reading_circle_members` e
  `reading_circle_posts`); no banco ativo, pelo procedimento dos 4 comandos.
- **Regra central:** os capítulos de cada leitor não se comparam, então o círculo tem **partes próprias** (começam
  iguais aos capítulos do livro de quem criou). Progresso = parte atual (0 = não comecei) ou `finished`. A trava fica
  em `reading_circle_service._visible`: parte à frente responde só `{"locked": true, "count": N, "posts": []}`.
  Só escreve em partes até a sua; voltar o progresso tranca de novo.
- **Social:** só amigos são convidados (nunca com bloqueio), até 20 membros e 50 círculos por leitor; convidado não vê
  o círculo até aceitar; bloqueio entre membros esconde as mensagens de um para o outro; dono modera, renomeia,
  acrescenta partes no fim, apaga só a última sem mensagens, tira membros e apaga o círculo; membro sai (mensagens
  ficam). "Abrir meu exemplar" casa por ISBN ou título + sobrenome do autor (funções de `in_common_service`).
- **Rotas:** `/api/circles…` (`routers/reading_circles.py`, registrado depois de `friends`). Telas `/circulos`
  (`CirclesView.vue`: convites, meus círculos, novo círculo, `?livro=ID` já escolhe o livro) e `/circulos/:id`
  (`CircleView.vue`); contratos de rota (076 e 081, linhas 34 e 35). "Círculos" no menu "Mais" (desktop e celular) com
  contador de convites (`useCircleInvites`, atualizado com o Inbox no `App.vue`) e ponto na barra do celular; "Criar
  círculo" no livro. **Sem sininho:** os tipos de notificação estão travados por restrição no banco.
- **Testes:** `test_reading_circles.py` (5, incluindo "o texto à frente nunca aparece em nenhuma resposta" e a
  migração subindo e descendo) e `feature-120-circulos` (3); `npm test` 817/817; vizinhos do backend 186; build ok.
  Navegador com dois leitores fictícios (o segundo pela API com `X-User-Id`): convite, aceite, mensagens, trava dos dois
  lados, avanço que abre só a parte certa; 375 px sem rolagem lateral e alvos de 44 px; contraste nos 10 temas (a barra
  de progresso usa `--color-link`, ≥ 4,88:1; o acento ficava abaixo de 3:1 em grafite e noite-suave). Correção feita na
  conferência: `flex-basis` do campo virava altura numa coluna.

## F0.12.08 — Simplificação de nomes (2026-11-15)

- **Spec, plano e tarefas:** `specs/121-simplificacao-de-nomes/`. Oitava feature do 0.12. **Sem migração.** Versão
  `0.12.0-alpha.8`.
- **Uma tela, um nome** (menus do computador e do celular, barra do celular, menu do usuário, título, aba e avisos):
  Painel, Revisão, Caixa de entrada, Importar ("Importar fichamento"), Digitalizar caderno, Amigos, Destaques, Lixeira,
  Minhas imagens, Ajustes, Meu perfil, Conceitos, Sínteses, Administração, Sair. Subtítulos de uma frase da
  auditoria. Saíram "Dashboard", "Inbox", "Cockpit", "Bancada", "Active Recall" (→ "lembrar sem olhar"), "Mesa de
  Triagem", "Ateliê", "Salão", "Léxico" etc. Endereços e nomes internos não mudaram; a linha do tempo das versões
  mantém os nomes da época.
- **Backend** (textos que o leitor vê): nota da captura que vira estudo ("Nota capturada da caixa de entrada"; estudos
  antigos não mudam), aviso de cota ("Libere espaço em Minhas imagens") e título das perguntas no arquivo exportado
  ("Perguntas de retenção (para lembrar sem olhar)").
- **Barra de cima:** os nomes não cabiam entre 768 e 1259 px (já sobrepunha com "Inbox" em 800 px; piorou com "Caixa de
  entrada"); nessa faixa ficam só os ícones, com o nome escondido para o leitor de tela e como dica (`title`).
- **Testes:** guarda `feature-121-nomes` (procura os nomes antigos em todo o `src/` sem comentários, e confere os
  nomes novos, os subtítulos e a faixa só com ícones); 8 testes antigos que conferiam textos passaram a conferir os
  novos; `npm test` 820/820; backend (exportação, cota, caixa de entrada) 52; build ok. Navegador: as 14 telas
  (título, aba, menus) e a barra de cima em 768, 800, 1259 e 1260 px; menu do celular a 375 px.

## F0.12.09 — Seletor de idioma, só a fundação (2026-11-15)

- **Spec, plano e tarefas:** `specs/122-seletor-de-idioma/`. Nona feature do 0.12. Versão `0.12.0-alpha.9`.
  **Migração `0043`** (`user_preferences.locale`, padrão `'pt-BR'`); no banco ativo, pelo procedimento dos 4 comandos.
- **Biblioteca:** `vue-i18n` **11.4.16, versão exata** (a 11.4.20 tinha 1 dia; ficou a mais recente com mais de duas
  semanas). Composition API (`legacy: false`), JIT sem `eval` (flags no `vite.config.ts`); conferido no navegador com a
  CSP real: nenhuma violação, e o pacote não tem `new Function`/`eval`.
- **`src/i18n/`:** `index.ts` (instância, `setLocale` muda texto, `<html lang>` e `localStorage` `leitorum_locale`;
  idioma inicial: navegador salvo → idioma do navegador se inglês → português; `routeTitle` para a aba),
  `messages/pt-BR.ts` e `messages/en.ts` (mesmas chaves: `nav`, `header`, `sync`, `notifications`, `footer`, `common`,
  `settings`, `titles`), `format.ts` (`uiLocale`, `formatDate`…) e `content.ts` (`CONTENT_LOCALE = 'pt-BR'` para
  ordenar e pôr em maiúsculas o **conteúdo**: títulos, ABNT, citação).
- **Por chave:** menus (computador, celular, barra, usuário, "Mais"), cabeçalho, sincronização, painel de
  notificações, rodapé, títulos das abas (inglês em `titles`; sem tradução, o título da rota) e os três avisos
  gerais do `api.ts`. As 31 ocorrências de `'pt-BR'` viraram `uiLocale()` (datas/números) ou `CONTENT_LOCALE`.
- **Conta:** o seletor (Ajustes → Aparência, `LanguageSelector.vue`) salva em `/api/preferences` (`locale`); ao
  carregar as preferências, o idioma da conta é aplicado. O resto da interface e as mensagens do servidor seguem em
  português.
- **Testes:** `feature-122-idioma` (5: mesmas chaves e nada vazio; títulos em português = rotas; menus e avisos por
  chave; nenhum `'pt-BR'` fora de `src/i18n/`; instalação, seletor, preferências, versão exata) e `test_user_locale.py`
  (2, com a migração); 15 testes antigos que conferiam textos dos menus passaram a conferir a chave; a guarda da
  F0.12.08 ignora `messages/en.ts`. `npm test` 825/825; build ok. Navegador: troca ao vivo nos dois sentidos, recarga,
  conta e navegador salvos, datas em inglês, menu do celular em inglês a 375 px. Não existe diálogo global de
  atalhos (item da spec caiu).
- **Pendência à parte:** `npm audit` aponta dois avisos antigos (`markdown-it` e `source-map-js`), sem relação com o
  `vue-i18n`.

## F0.12.10 — Pequenas melhorias de usabilidade (2026-11-15)

- **Spec, plano e tarefas:** `specs/123-melhorias-de-usabilidade/`. Décima e última feature do 0.12; fecha o lote 2.
  **Sem migração**, só frontend. Versão `0.12.0-alpha.10`.
- **Defeitos reproduzidos antes (dados fictícios):** (1) as células do calendário são botões e herdavam a altura mínima
  global de 46 px (`:root :is(button, .button):not(…)`), desalinhando a coluna dos dias (14 px) e esticando a grade;
  (2) a regra global `.reader-heading > div { flex: 1 1 20rem }` virava altura no cabeçalho do estudo em coluna (bloco
  de ações com 320 px para botões de 46 px; cabeçalho 412 → 138 px no celular); (3) o menu de 3 pontos ficava atrás da
  barra de baixo do celular.
- **Calendário** (`HeatmapCalendar.vue`, `utils/heatmapPeriods.ts`): períodos 1, 3, 6, 12 meses e "Ano passado (2025)"
  (730 dias da API, filtrados na tela), lembrado em `leitorum_heatmap_period`; dias da semana como primeira coluna da
  própria grade; regra de maior especificidade para as células. Painel: título "Atividades em 14 de novembro de
  2026", contagem e "Ver todas"; no celular rola até a lista (a animação suave não anda no painel oculto do navegador
  de teste, mas a chamada acontece).
- **Barra de ações** (`StudyActionsBar.vue`, ex-`FloatingActionsToolbar.vue`): fixa acima das abas, `position: sticky`
  no alto ao rolar, desativada sem seleção ("Selecione um trecho do texto…"), `mousedown` preserva a seleção, mesmos
  eventos; só ícones no celular e quando a coluna do texto é estreita (consulta de contêiner ≤ 600 px, ex.: 768 px);
  saiu `computeToolbarPosition` e os manipuladores `handleAnnotate`/`handleAskQuestion`, que nunca eram chamados.
- **Menu** (`DropdownMenu.vue`, `utils/menuPlacement.ts`): mede depois de abrir e encaixa na tela (margem de 8 px,
  desconta a barra de baixo do celular, abre para cima ou rola por dentro); vale para os 3 menus que usam o componente.
- **Testes:** `feature-123-usabilidade` (6); testes antigos da barra flutuante passaram a ler a barra nova (saíram os
  de posição junto da seleção e um que conferia CSS sem uso); `npm test` 825/825; `pytest` completo 896 passou, 4 pulados, nenhuma falha; build
  ok. Navegador em 1366, 768 e 375 px: calendário alinhado, períodos, filtro por dia, barra presa no alto e destaque
  salvo pela barra (destaque de teste apagado depois), menu cabendo (inclusive abrindo para cima), dica da barra com
  contraste ≥ 5,23:1 nos 10 temas.

## Fecho do Roadmap 0.12 (2026-11-16)

- Por decisão do usuário: versão `0.12.0` em `VERSION`, `package.json` e `package-lock.json`; na linha do tempo, o 0.12
  passou a "Fechado" (`closed: '2026-11-16'`) e perdeu a lista de features, como os roadmaps anteriores. O teste 114
  passou a aceitar o roadmap atual fechado (versão sem `alpha`, igual à da entrada).
- Lotes: 1 (F0.12.01–05) com `npm test` 811/811 e `pytest` 884 passou; 2 (F0.12.06–10) com `npm test` 825/825 e
  `pytest` 896 passou, 4 pulados. Banco ativo ainda sem as migrações 0041 a 0043.

## F0.14.01 — Biblioteca pública (2026-12-23)

- **Spec, plano e tarefas:** `specs/130-biblioteca-publica/`. Abre o roadmap 0.14, "Biblioteca aberta" (o 0.13 foi pulado: o
  usuário não quer mais o número 13). Versão `0.14.0-alpha.1`. **Sem migração no `caderno.db`**: o catálogo tem banco próprio
  (`catalogo.db`) e migrações próprias (`backend/migrations_biblioteca/`), aplicadas na partida do app.
- **Desligada por padrão.** `LEITORUM_LIBRARY=on` liga; `LEITORUM_LIBRARY_DIR` escolhe a pasta; limite de 100 GB. Desligada:
  menu sem a entrada, API e páginas em 404 e "Página não encontrada" para o endereço direto.
- **Direitos** (`library/rights.py`): único caminho para publicar. Licença aberta, ou todas as pessoas mortas há mais de 70 anos;
  o resto pede justificativa do administrador, que fica registrada.
- **Classificação:** área → categoria, temas com sinônimos (`app/data/library_terms.json`) e filtros de época, lugar, gênero,
  língua e autor. Contagens numa consulta só, com `CROSS JOIN` para fixar a ordem no SQLite.
- **Leitor** (`PdfPages.vue`, `pdfjs-dist` 6, compilação "legacy"): páginas sob demanda e por intervalos, sem WebAssembly, sem
  `eval` e sem mudar a CSP. Progresso em `localStorage` (`leitorum_biblioteca`, 50 livros), nunca enviado.
- **Testes:** `test_library_*` (4 arquivos) e vizinhos: 213 passaram, 1 pulado; carga com 20 mil obras com p95 de 340 ms na
  primeira medição (meta 500); `npm test` 844/844; build ok. O `pytest` completo **não** rodou nesta feature. Navegador em 320, 375,
  768 e 1366 px. Os 401 de visitante no console (`/api/preferences`, `/api/auth/me`, `/api/sync/changes`) já existiam.
- **Ligada no serviço em 2026-12-23** (T018), com autorização do usuário: `pypdf` no `.venv`, `LEITORUM_LIBRARY=on` e livros em
  `D:\Leitorum\biblioteca`.

## F0.14.02 — Coletor do Project Gutenberg (2026-12-23)

- **Spec, plano, tarefas e medições:** `specs/131-coletor-gutenberg/` (`research.md` tem os números). Versão `0.14.0-alpha.2`.
  Migração `0002` só no `catalogo.db`; o coletor nunca abre o `caderno.db`.
- **Código** em `backend/app/library/collector/`, em processo separado: `python -m app.library.collector`. Etapas gravadas no
  banco, então uma interrupção continua de onde parou. Uma trava impede duas coletas juntas.
- **Fonte:** catálogo RDF uma vez por semana e pacotes HTML do espelho oficial, um pedido por vez com pausa de 5 s. 403 desliga a
  fonte até o administrador religar.
- **Direitos:** a mesma regra da spec 130. Alerta de prefácio, organização ou ilustração sem nome leva o livro à conferência.
  Conteúdo marcado como adulto é recusado.
- **PDF** feito pelo Edge do sistema, com `layout_alerts` conferindo letra encolhida e palavras cortadas.
- **Configuração inicial:** coleta e publicação automática desligadas; meta de 100 por semana (30 em português).
- **Testes:** `test_feature_131_*` 161, `test_library_*` 105 e `npm test` 849; build ok. O teste de carga da spec 130 passou
  de 500 ms em duas rodadas com a máquina ocupada; comparado ao `main` em rodadas alternadas, os tempos são equivalentes
  (306 e 376 ms contra 322 e 309 ms). O `pytest` completo **não** rodou nesta feature. Navegador em 375, 1024 e 1366 px.
- **Falta, com o usuário:** conferir os 20 livros do piloto (T013); agendar e ligar a meta semanal (T016).

## F0.14.03 — Capas clássicas (2026-12-23)

- **Spec, plano, tarefas e medições:** `specs/134-capas-classicas/` (`folha-das-capas.webp` tem a folha aprovada pelo usuário).
  Versão `0.14.0-alpha.3`. Sem migração e sem dependência nova.
- **Código** em `backend/app/library/covers/`: cores em OKLCH (`palette.py`), 13 ornamentos (`ornaments.py`), desenho com o
  Pillow (`draw.py`) e guarda em `LEITORUM_LIBRARY_DIR/capas/` (`store.py`). Mudou o desenho: suba `VERSION` no `store.py`.
- **PDF do coletor:** `render_pdf.add_cover` põe a imagem sobre a capa em texto, que continua pesquisável. Se a capa falhar, o
  livro segue com a capa em texto. PDFs enviados à mão não mudam.
- **Testes:** 293 do backend (134, 131 e vizinhos da biblioteca), `npm test` 849 e build ok. Teste de carga: um pico de 716 ms
  em seis rodadas alternadas com a máquina livre; as outras três com capas deram 362, 389 e 395 ms, contra 399, 405 e 445 ms
  do `main`. O `pytest` completo **não** rodou nesta feature. Navegador em 375 e 1366 px.
- **No ar em 2026-12-23** (T011), com autorização do usuário: serviço reiniciado e os 20 PDFs do piloto refeitos a partir dos
  arquivos da biblioteca, cada um trocado só depois de conferir páginas, sumário e texto. Continuam 17 publicados e 3 em
  conferência. Cópias em `D:\Leitorum\backups`: `catalogo-pre-capas-20261223-224837.db` e a pasta `pdfs-pre-capas-20261223-224837`.

## F0.14.04 — Leitor: margens, modos e avanço por tela (2026-12-23)

- **Spec, plano, tarefas e medições:** `specs/135-leitor-ajuste-de-pagina/`. Versão `0.14.0-alpha.4`. Só frontend, sem migração.
- **Código:** `frontend/src/utils/readerLayout.ts` (contas puras), `composables/useReaderSettings.ts` (`leitorum_leitor` no
  navegador), `components/public-library/PdfPages.vue` (linhas, recorte e medida) e `ReaderDisplay.vue` (painel "Exibição").
- **Como o corte funciona:** mede até 5 páginas depois que a primeira aparece, com `intent: 'print'` (sem isso o pdf.js espera
  os quadros da tela, e a medida levava até 11 s com o navegador ocupado). Página com conteúdo fora da área aparece inteira.
- **Testes:** `feature-135` 15, `npm test` completo e build ok. O `pytest` completo **não** rodou desde a spec 130: rodar no
  fecho das 5 features, junto com a 136.

## F0.14.05 — Modo leitura: texto que se ajusta à tela (2026-12-23)

- **Spec, plano, tarefas e medições:** `specs/136-modo-leitura/`. Versão `0.14.0-alpha.5`. Sem migração.
- **Servidor:** `backend/app/library/reading.py` divide o HTML guardado em partes, limpa e grava em `leitura/{id}-{chave}.zip` na
  pasta da biblioteca (dá para apagar: é refeito); `book_style.py` traduz o CSS do livro para classes `lt-*`. Rotas
  `/api/biblioteca/obras/{id}/texto`, `/texto/{parte}` e `/texto/imagens/{nome}`, com o mesmo limite por hora do PDF.
- **Tela:** `BookText.vue` (partes sob demanda), `utils/readingPosition.ts` e `utils/bookFinder.ts` (o mesmo trecho no PDF e no
  texto, comparando só letras e números), `utils/pdfSource.ts` (abertura do PDF, comum aos dois).
- **Fecho das 5 features (130, 131, 134, 135 e 136):** `npm test` 875 de 875; `pytest` completo em três partes
  simultâneas, 1.257 passaram, 8 pulados e 1 falhou: `test_search_with_20_thousand_works` deu p95 de 577 ms (limite 500) com a máquina
  dividida e passou rodando sozinho. Rodar esse teste sem outras suítes ao lado.
- **No ar em 2026-12-23**, com autorização do usuário: serviço reiniciado e texto dos 17 livros publicados já preparado.
- **Falta, com o usuário (T010):** conferir cinco livros.

## F0.14.06 — Levar um livro da biblioteca para os estudos (2026-12-23)

- **Spec curta:** `specs/137-levar-para-estudos/`. Versão `0.14.0-alpha.6`. Sem migração.
- **Código:** `backend/app/services/library_to_study.py` (tabela área → categoria, livro igual, cópia da capa para o cofre),
  `backend/app/routers/library_study.py` (`GET` e `POST /api/books/from-library/{id}`, com conta) e
  `frontend/src/components/public-library/StudyThisBook.vue`. As rotas públicas da biblioteca seguem sem abrir o acervo.
- **Conferência:** os 20 livros do piloto, num acervo fictício, chegaram com autor, capa e categoria; pedir de novo não duplica,
  também em grego, russo e chinês. Área nova no vocabulário exige uma decisão na tabela (há teste).
- **Suítes completas:** próximo fecho no fim de mais quatro features.
- **No ar:** serviço reiniciado em 2026-12-24 às 11:17, com autorização; `/api/health` responde `0.14.0-alpha.6`, e a rota nova
  responde 401 sem login. A primeira subida saiu com código 1 em menos de 1,5 s e o NSSM subiu de novo sozinho; a causa provável é
  a porta 8000 ainda ocupada pelo processo antigo (sem log que confirme).
- **Falta, com o usuário (T005):** levar um livro com a conta própria.

## Coleta semanal da biblioteca ligada (2026-12-24)

- **Autorização:** o usuário conferiu os cinco livros do modo leitura e mandou ligar (T013 e T016 da spec 131, T010 da 136).
- **Ligado:** `weekly_enabled` e `auto_publish` no `catalogo.db`, por comando; por isso a mudança não aparece na auditoria do
  site. Meta de 100 por semana, das 2h às 6h, pausa de 5 s, até 5 duvidosos por semana. Cópia de antes:
  `D:\Leitorum\backups\biblioteca-pre-coleta-20261224-142115.db`.
- **Tarefa do Windows:** "Leitorum - coletor da biblioteca", na conta do usuário, com a sessão aberta ou não. Testada nessa conta:
  gerou um PDF fictício pelo Edge, alcançou a fonte e, fora do horário, saiu sem baixar nada. O computador precisa estar ligado
  às 2h; uma noite perdida não é reposta, mas a meta continua na noite seguinte.
- **Correção antes de ligar:** tradução sem tradutor na ficha agora espera conferência (seção 9 do `research.md` da 131).
- **Simulação da semana:** 80 livros livres (os 17 do piloto contam na meta) e 5 para conferir.
- **Para parar:** Administrar biblioteca > Coletor, desmarcar "Coletar livros toda semana"; ou `scripts/agendar-coletor.ps1 -Remover`.
- **Primeira noite (25/12, 2h às 5h37):** 78 livros publicados (95 no total), 18 em conferência, 5 enormes sem PDF e 1 falha de rede.
  Direitos e arquivos dos 78 conferidos. A segunda noite não coletou nada: a meta da semana já estava completa.
- **Livros enormes (26/12):** tempo de conversão pelo tamanho, recusa do que não cabe na memória e vigia nos livros grandes
  (`specs/131-coletor-gutenberg/research.md`, seção 10). Ao medir, o serviço do site caiu às 02:05 e foi religado às 03:04; a causa
  provável é falta de memória, com o treino da IA rodando junto. Antes de medir algo pesado, ver se há treino em andamento.
- **Próximo passo:** o usuário decide os 21 em conferência. A spec 132, já aprovada, começa depois de duas semanas de coleta.

## F0.14.07 — Lembretes de anotação durante a leitura (2026-12-26)

- **Spec:** `specs/138-lembretes-de-anotacao/` (as duas fatias). Versão `0.14.0-alpha.7`. Migração `0044`.
- **Código:** capítulos em `backend/app/library/reading.py` (textos prontos na versão 2); destino em
  `backend/app/services/library_to_study.py` e `POST /api/books/from-library/{id}/chapters`; regra do convite em
  `frontend/src/utils/noteReminder.ts`, ligada ao leitor por `composables/useReadingNotes.ts`; cartão `NoteInvite.vue` e janela
  `ReadingNote.vue`.
- **Medição:** 107 de 110 livros com capítulos marcados têm a lista completa (97,3 %); detalhes no `research.md` da spec.
- **Conferência no navegador:** livros fictícios, 320, 375 e 1366 px, modos PDF e Texto, os 10 temas (menor contraste 4,76:1), queda de
  rede e sessão vencida no meio da anotação. A foto foi conferida com o motor de leitura simulado.
- **Suítes completas:** próximo fecho no fim de mais três features.
- **Armadilha:** no painel do navegador a rolagem suave junta várias telas num quadro só, e a regra trata isso como salto. Para testar o
  convite, rolar direto e disparar o evento `scroll`; o relógio pode ser adiantado trocando `Date.now` antes de abrir o leitor.
- **No ar desde 2026-12-26, às 15:39:** banco ativo na `0044`, com a cópia `caderno-pre-migracao-20261226-183947.db` conferida.
  `/api/health` responde `0.14.0-alpha.7`, a rota nova responde 401 sem login e os textos prontos dos livros publicados foram refeitos.
  Parar e ligar o serviço exige administrador: o usuário rodou um roteiro com os quatro passos do HANDOFF §3.
- **Falta, com o usuário (T016):** ler dois capítulos com a própria conta e aprovar o ritmo.

## F0.14.08 — Leitor novo de manuscritos na digitalização (2026-12-27)

- **Spec:** `specs/140-leitor-novo-no-motor/`. Versão `0.14.0-alpha.8`, sem migração.
- **O que mudou:** o motor lê com o B2 do EXP-066, com α, β e limiar próprios no `motor/config.json`. O ONNX fica fora do Git; sem ele, o
  motor usa o `reader_fallback` (o leitor anterior). O limiar de "Linhas para conferir" vem do resultado do motor.
- **Medição:** 3.980 linhas iguais às do experimento; 15 páginas fotografadas, erro de 16,9 % para 6,3 %; mesma memória; tempo sem
  diferença clara, com o computador em uso.
- **Armadilha:** o arquivo precisa ser copiado em cada checkout; o `check` do motor diz qual leitor está em uso.
- **Falta, com o usuário (T016):** reiniciar o serviço e ler uma foto própria.
