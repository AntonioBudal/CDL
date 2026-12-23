# Implementation Plan: Biblioteca Pública

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-23 | **Status**: Aprovado em 2026-12-23

## Technical Context

FastAPI, SQLAlchemy 2, Alembic e SQLite (FTS5 conferido no `.venv`: SQLite 3.50.4); Vue 3 e TypeScript.
Dependências novas: `pypdf` (BSD) no backend, para validar e contar páginas, e `pdfjs-dist` (Apache-2.0) no frontend.
As versões e licenças exatas são conferidas na T001. Testes com dados fictícios em `tmp_path` e `node:test`.

O trabalho é feito num worktree com branch própria, para não misturar com o `document-intelligence/`.

## Constitution Check

| Regra | Situação |
|---|---|
| Dados do usuário nunca lidos | OK: a biblioteca não consulta o acervo pessoal (SC-007) |
| Banco ativo | Não é tocado e não recebe migração; o catálogo é outro arquivo |
| Testes isolados | `conftest.py` passa a apontar também `LEITORUM_LIBRARY_DIR` para pasta temporária |
| Privacidade | IP só em memória; contato de remoção apagado após 90 dias |
| Stack | Mantida; duas bibliotecas novas |

## Abordagens consideradas

| Abordagem | Prós | Contras | Decisão |
|---|---|---|---|
| Só árvore de categorias | Simples | Esconde nichos; mistura assunto, época e lugar | Recusada |
| Tags livres | Flexível | Sinônimos separados, bagunça | Recusada |
| **Árvore curta + temas + filtros** | Serve a quem explora e a quem busca algo exato | Exige vocabulário e manutenção | **Aprovada pelo usuário em 2026-12-23** |
| Tabelas da biblioteca no `caderno.db` | Um banco só | Migração no banco ativo; backups maiores; coletor gravando junto do acervo | Recusada |
| **Banco `catalogo.db` separado** | Isola o acervo | Segunda cadeia de migrações | Adotada (decisão do agente) |
| Páginas só no servidor, como `/compartilhado` | Indexação fácil | Visual e navegação separados do site | Recusada |
| **Telas Vue + metadados no servidor** | Mesmo visual e boa indexação | Exige montar o `index.html` | Adotada (decisão do agente) |

## Estrutura

```text
backend/
  migrations_biblioteca/            cadeia própria do Alembic (0001_catalogo)
  app/data/library_terms.json       vocabulário inicial
  app/library/
    config.py  db.py  models.py     pasta, limites, engine e sessão do catálogo
    rights.py                       avaliar_direitos (puro)
    storage.py                      interface de arquivos; implementação em disco
    pdf_check.py                    validação do PDF
    terms.py  catalog.py  search.py termos, obras, FTS5, filtros e contagens
    delivery.py                     limites de download
    pages.py                        metadados no index.html
    backup.py                       cópia semanal e lista de arquivos
  app/routers/library_public.py, library_admin.py
  app/schemas/library.py
frontend/src/
  views/library/                    LibraryView, LibraryTermView, LibraryWorkView, LibraryReaderView, LibraryAboutView
  views/AdminLibraryView.vue
  components/library/               FilterPanel, FilterChips, WorkCard, WorkRights, ReportDialog, PdfReader
  composables/useLibraryFilters.ts  filtros <-> endereço
```

## Arquivos existentes alterados

| Arquivo | Mudança |
|---|---|
| `backend/app/main.py` | roteadores (os de `/biblioteca/*` antes do frontend), partida do catálogo, cópia semanal |
| `backend/app/core/security_headers.py` | prefixos indexáveis de obra, tema e categoria; exceções do leitor e arquivos |
| `backend/app/services/seo_service.py` | robots e sitemap |
| `backend/tests/conftest.py` | pasta temporária da biblioteca |
| `backend/app/library/db.py` | aplica as migrações do catálogo na partida do app (`lifespan`), com cópia antes; o `iniciar.py` não mudou |
| `frontend/src/router/index.ts`, `NavigationTabs.vue`, `MobileMoreMenu.vue`, landing | rotas públicas e entrada "Biblioteca" |
| Contratos das specs 076 e 081 | registro das rotas novas (guardas existentes) |
| "Seus dados", Desafio F12, Sobre | textos |

## Decisões

1. **Migração automática só no `catalogo.db`**: é um banco novo, sem dados pessoais. O `caderno.db` continua com o
   procedimento manual do HANDOFF §3.
2. **Contagens dos filtros**: cada filtro é contado com os outros aplicados, numa consulta por filtro, sobre a tabela
   obra–termo. Índices cobrem `(termo_id, obra_id)` e `(obra_id, termo_id)`. Os ancestrais são gravados junto, para que
   Portugal inclua Lisboa sem consulta recursiva.
3. **FTS5** mantido pelo serviço dentro da mesma transação, com comando para reconstruir. Fica fora da comparação
   automática do Alembic.
4. **Sem raiz ou sem HD**: o catálogo fica indisponível e **nunca** cria um banco vazio, reaproveitando o marcador da
   spec 090.
5. **Endereço da obra** usa id + nome; se o título mudar, o antigo redireciona.
6. **Administrador identificado no banco atual**; as ações entram na auditoria existente.
7. **Progresso de leitura** num único módulo (`useReadingProgress.ts`) sobre `localStorage`, com formato versionado e
   limite de 50 livros recentes. Na etapa 4, quem tiver conta poderá sincronizar; sem conta, nada muda.
8. **Atualização do vocabulário** só acrescenta termos com id novo.

## Riscos

| Risco | Mitigação |
|---|---|
| Publicar obra protegida | Função única de direitos, conferência humana, pedido de remoção e retirada imediata |
| Internet de casa saturada | Limites por visitante e por dia; armazenamento trocável pelo R2 |
| Cloudflare restringir arquivos grandes | Sem cache na borda, limite diário e saída pronta para o R2 |
| PDF malicioso | Validação, scripts desligados no leitor, `nosniff`, envio só por administrador |
| pdf.js depender de WebAssembly bloqueado pela CSP | Provar o leitor com a CSP real na T001; usar os decodificadores sem WebAssembly |
| Filtros lentos com 20 mil obras | Teste de carga na T006, antes das telas |
| Pouca memória (7,9 GB, com treino da IA) | Suítes fora do horário de treino; o leitor carrega só as páginas próximas |
