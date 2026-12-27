# Histórico de Roadmaps e Convenção de Versionamento Git

**Projeto:** Leitorum (antigo Caderno de Leitura, CDL)  
**Repositório Oficial:** [https://github.com/AntonioBudal/CDL](https://github.com/AntonioBudal/CDL)  
**Remote:** `https://github.com/AntonioBudal/CDL.git`  
**Data:** 19 de setembro de 2026; atualizado em 2026-12-11 (§0, versões 0.5 em diante e §2, [spec 125](../specs/125-organizacao-da-documentacao/spec.md))  

---

## 0. Visão geral (atualizado em 2026-12-11)

Levantado pelo `git log` (mensagens `versão …`, `feature — …`, `docs — fecho …`), pelas pastas `specs/`, pelo
`caderno-leitura-0.1/VERSION`, pela linha do tempo `frontend/src/data/versionHistory.ts` (F0.12.01) e pelo
[HANDOFF](contexto/HANDOFF.md). O que não pôde ser confirmado fica marcado **a confirmar com o usuário**.

| Roadmap | Tema | Emitido | Fechado | Features | Specs | Situação |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| 0.1 | Base inicial | 2026-09-10 | 2026-09-10 (`485b29a`) | 8 tarefas | — | Fechado |
| 0.2 | Acesso em rede e aparência | 2026-09-15 | 2026-09-15 (`bad8099`) | — | — | Fechado |
| [0.3](contexto/ROADMAP-0.3.md) | Gestão, visualização e produtividade | 2026-09-15 | 2026-09-19 (`3d7fb06`) | 10 | 001–016 | Fechado |
| [0.4](contexto/ROADMAP-0.4.md) | Navegação espacial e relações | 2026-09-19 | 2026-09-19 (`89dc0cd`) | 10 | 017–026 (027 **a confirmar**) | Fechado |
| [0.5](contexto/ROADMAP-0.5.md) | Multiusuário e social | 2026-09-20 | **a confirmar** (último commit 2026-09-26, `b460d5c`) | 10 | 028–039 | Fechado |
| [0.6](contexto/ROADMAP-0.6.md) | Leitura ativa e presença pública | 2026-09-27 | **a confirmar** (último commit 2026-10-03, `ce87e88`) | 10 | 040–049 | Fechado |
| [0.7](contexto/ROADMAP-0.7.md) | A experiência de estudos | 2026-10-03 | **a confirmar** (último commit 2026-10-09, `fd74459`) | 15 | 050–064 | Fechado |
| [0.8](contexto/ROADMAP-0.8.md) | Curadoria editorial de cada área | 2026-10-10 | **a confirmar** (último commit 2026-10-12, `32b8201`) | 10 | 065–081 (mapeamento **a confirmar**) | Fechado |
| [0.9](contexto/ROADMAP-0.9.md) | Revisão de interface e estabilização | 2026-10-18 | **a confirmar** | 5 | 082–085 | Fechado na linha do tempo; F05 "não iniciada" no documento, **a confirmar** |
| avulsas | Digitalização, armazenamento e cofre | 2026-10-27 | 2026-10-28 | 6 | 086–091 | Entregues fora do Roadmap 0.9 |
| 0.10 | Redesenho, segurança e ergonomia | 2026-11-01 | 2026-11-07 | 10 | 092–102 | Fechado (`0.10.0`) |
| 0.11 | Motores de estudo | 2026-11-09 | 2026-11-14 | 11 | 103–113 | Fechado (`0.11.0`) |
| [0.12](contexto/ROADMAP-0.12.md) | Comunidade, ecossistema e versões (antigo "1.0") | 2026-11-14 | 2026-11-16 | 10 | 114–123 | Fechado (`0.12.0`) |
| pós-0.12 | Modelo de língua na digitalização | 2026-12-10 | 2026-12-10 (`70f46e5`) | 1 | 124 | Entregue; versão **a confirmar** (`VERSION` segue `0.12.0`) |
| 0.14 | Biblioteca aberta | 2026-12-23 | — | a definir | 130, 131, 134, 135, 136, 137, 138, 140 | Em andamento (`0.14.0-alpha.8`); o 0.13 foi pulado |
| 0.13–0.16 (numeração antiga) | Leitor geral de manuscritos | 2026-11-16 (v2) e 2026-11-20 (v3) | — | — | — | Planejados no [document-intelligence](../document-intelligence/docs/replanejamento-0.13/08-roadmaps-v3-leitor-geral.md); por ora só experimentos `EXP-0xx` |

O 0.10 e o 0.11 não têm documento `ROADMAP-0.x.md` próprio: o plano mestre de 2026-11-01 e as tabelas de
entrega estão no [HANDOFF](contexto/HANDOFF.md) §1.

---

## 1. Auditoria e Análise Histórica dos Roadmaps

Esta seção documenta com rigor e transparência as evidências materiais encontradas no workspace local e em backups do ambiente Windows para a reconstituição da evolução histórica do projeto Caderno de Leitura.

### Versão 0.1 — Base Inicial
- **Evidências encontradas:**
  - Pacote original arquivado e preservado em `C:\Users\User\Downloads\caderno-leitura-tarefa8-completo.zip` e diretório extraído `caderno-leitura-tarefa8-completo/caderno-leitura-0.1` (carimbo: 10/09/2026 06:41).
  - Documentos de entrega da versão: `LEIA-ME-0.1.md`, `ACEITE-0.1.md`, `VALIDACAO-0.1.md`, `PROMPT-PADRAO.md` e `MANIFESTO-SHA256.txt`.
  - Hashes criptográficos SHA-256 de cada arquivo individual registrados no manifesto oficial.
  - Declaração explícita de escopo: Tarefas 1 a 8 consolidadas; suporte exclusivo a PC local (`127.0.0.1`); sem rede móvel, sem QR Code, sem backup API, sem lixeira, sem customização visual.
- **Componentes identificados:**
  - `iniciar.py` e `instalar.py` originais de processo único local em porta 8000.
  - Backend FastAPI com models iniciais (`Book`, `Chapter`, `Study`) e migração única `0001_initial_schema.py`.
  - Frontend Vue 3 com leitura em 4 abas (Resumo, Explicação, Conceitos, Referências) e versão declarada `0.1.0-alpha.1`.
- **Grau de confiança:** **100% (Verificação Criptográfica Absoluta)**. O snapshot da 0.1 existe intacto no disco.

---

### Versão 0.2 — Acesso em Rede e Aparência
- **Evidências encontradas:**
  - Relatório de auditoria inicial de 15/09/2026 em `docs/arquivo/AUDITORIA-INICIAL.md`.
  - Registro de retomada em `docs/contexto/RETOMADA.md` (sessão de 15/09/2026).
  - Cabeçalho `a/` do patch de transição `infra-0.3.patch` (criado em 13/09/2026) que atesta a versão `0.2.0-alpha.1`.
  - Documento de transição `docs/arquivo/LEIA-ME-TRANSICAO.md` confirmando a base estável pré-0.3.
- **Componentes identificados:**
  - Inicializador `iniciar.py` ampliado com flags `--host`, `--port`, `--ip` e impressão de QR Code ASCII no terminal para pareamento de celulares e tablets na rede local/Tailscale.
  - Script executável `INICIAR-REDE.cmd`.
  - Endpoint `GET /api/backup` com implementação da SQLite Online Backup API (`original.backup(snapshot)`).
  - Primeira camada do motor de aparência (`appearance-bootstrap.js`, `window.cadernoAppearance`, seletores de densidade, tamanho tipográfico e temas claro/escuro/sépia/e-ink).
- **Grau de confiança:** **Alto com Inferência Estrutural Documentada**. Não havia um zip congelado com o rótulo "0.2", mas o estado base 0.2 está documentado com precisão nos relatórios de auditoria e no cabeçalho pré-patch de 13–15/09/2026.

---

### Versão 0.3 — Gestão, Visualização e Produtividade
- **Evidências encontradas:**
  - `ROADMAP-0.3.md` (10 tarefas: T01 a T10).
  - Especificações Spec Kit completas: `specs/001` a `specs/016` (tarefas atômicas e planos).
  - Migrações Alembic incrementais correspondentes:
    - `0002_add_book_metadata_and_concurrency.py` (T01: Edição de livros, capítulos e concorrência HTTP 409)
    - `0003_add_trash_soft_delete.py` (T02: Lixeira transacional, `deleted_at` e purga de 30 dias)
    - `0004_add_book_cover_image.py` (T03: Capas persistentes por upload e URL via Pillow)
    - `0005_add_categories_and_taxonomy.py` (T05: Taxonomia de categorias hierárquicas)
  - Módulos de infraestrutura e produto:
    - `backend/app/services/maintenance.py` (T09: Snapshots atômicos pré-upgrade e rotação de 5 cópias)
    - `backend/app/services/backup_bundle.py` (T10: Backup universal ZIP com restauração e rollback)
    - `backend/app/services/dashboard_service.py` (T06: Dashboard com mapa de calor e timeline)
    - `frontend/src/styles/superclasses/` (T07: 5 Superclasses de interface — Zero-G, Mecânica, Invisível, Dimensional, Monolítica)
    - `frontend/src/views/SettingsView.vue` (T08: Central de ajustes unificada com preview)
  - Emissão do `ROADMAP-0.4.md` em 19/09/2026 marcando a conclusão formal da 0.3.
- **Componentes identificados:**
  - Todas as funcionalidades das tarefas T01 a T10 implementadas, com 102 testes de backend e 74 testes de frontend homologados.
- **Grau de confiança:** **Alto**. A fronteira exata entre 0.3 e 0.4 é demarcada de forma inequívoca pelas migrações do Alembic (0002–0005 pertencem a 0.3; 0006–0010 pertencem a 0.4) e pelas especificações Spec Kit.

---

### Versão 0.4 — Navegação Espacial, Relações e Movimento
- **Evidências encontradas:**
  - `ROADMAP-0.4.md` (10 features: F01 a F10).
  - Especificações Spec Kit completas: `specs/017` a `specs/026`.
  - Migrações Alembic incrementais da 0.4:
    - `0006_add_study_hierarchy_and_position.py` (F02: Hierarquia interativa e ordenação de estudos)
    - `0007_add_study_canvas_nodes.py` (F03: Coordenadas 2D e dimensões de cards no Canvas)
    - `0008_add_study_relations.py` (F04: Grafo semântico transversal com 6 tipos de relação)
    - `0009_add_reading_status_and_canvas_frames.py` (F05: Status de leitura e molduras manuais do Canvas)
    - `0010_add_search_history.py` (F08: Histórico recente de busca global)
  - Módulos e visualizações de produto:
    - `StudyCanvasView.vue`, `CanvasToolbar.vue`, `CanvasMinimap.vue`, `CanvasFrameNode.vue` (F03)
    - `CanvasAcceleratedLayer.vue` (F10: Camada acelerada Canvas 2D a 60fps para ≥ 60 nós)
    - `StudyTreeView.vue`, `StudyTreeNodeItem.vue` (F02)
    - `StudyMapView.vue` (F01 / F04)
    - `DashboardView.vue` 2.0 (F07)
    - `GlobalSearchModal.vue` (F08: Busca global multi-termo com snippets destacados)
    - `SplitPanes.vue` (F06: Painéis redimensionáveis)
    - `useSuperclassPhysics.ts`, `physics.css` (F10: Cinemática, inércia, micro-respostas táteis de 80ms)
    - Iconografia vetorial Lucide integrada e erradicação de emojis / alusões a IA (F09)
  - Cobertura de testes: 223 testes de frontend aprovados (`npm test`), 199 testes de backend aprovados (`pytest`), compilação de produção Vite limpa em 3.26s.
- **Grau de confiança:** **100% (Código Atual Íntegro e Validado)**.

---

### Versões 0.5 a 0.9 — 1 commit por feature

A partir da 0.5, cada feature entrou com seu próprio commit `feature — …` (§2). Os documentos `ROADMAP-0.5` a
`ROADMAP-0.9` guardam o planejamento original, com as linhas "NÃO INICIADA" da emissão; um aviso no topo de cada
um aponta para esta tabela. A linha do tempo da F0.12.01 dá os cinco roadmaps como fechados, mas sem data de
fecho registrada.

- **0.5 — Multiusuário e social** (emitido em 2026-09-20; specs 028–039; commits `cc48f16` a `b460d5c`): contas
  locais e Google, sincronização, perfil, amizades, compartilhamento, administração, notificações e segurança da
  conta. A troca de nome para Leitorum (`9424214`) aconteceu neste período.
- **0.6 — Leitura ativa e presença pública** (2026-09-27; specs 040–049; `8d4d4e3` a `ce87e88`).
- **0.7 — A experiência de estudos** (2026-10-03; specs 050–064; `9d9b5d9` a `fd74459`).
- **0.8 — Curadoria editorial de cada área** (2026-10-10; specs 065–081; `3a80b80` a `32b8201`). O roadmap teve
  subitens (0.8.10, 0.8.13.5, 0.8.14, 0.8.15); o mapeamento exato das specs às features está **a confirmar**.
- **0.9 — Revisão de interface e estabilização** (2026-10-18; specs 082–085; F01 a F04 em `81e7e87`,
  `45eba17`, `07930a6`, `898d604`). A F05 (acessibilidade e cores) consta como "NÃO INICIADA" no documento; as
  correções de contraste de todos os temas (2026-10-29) podem tê-la cumprido, **a confirmar com o usuário**.

### Entregas avulsas (2026-10-27 e 28)

Pedidas pelo usuário fora do Roadmap 0.9 (registro na [RETOMADA](contexto/RETOMADA.md)): digitalizar caderno
(086), autorização antes do backup (087), trava de memória da digitalização (088), organizar nas 4 seções (089),
armazenamento no HD, cofre e cotas (090) e organizador v2 (091).

### Versões 0.10 a 0.12 — plano mestre de 2026-11-01

O plano mestre de 2026-11-01 foi numerado 0.10, 0.11 e 1.0, com prazo de 15/11/2026. Em 2026-11-14 o usuário
renomeou o "1.0" para **0.12**, porque a 1.0 ainda está longe. Entregas, commits e resultados das suítes de cada
lote: [HANDOFF](contexto/HANDOFF.md) §1.

- **0.10 — Redesenho, segurança e ergonomia:** 2026-11-01 a 2026-11-07, specs 092–102.
- **0.11 — Motores de estudo:** 2026-11-09 a 2026-11-14, specs 103–113.
- **0.12 — Comunidade, ecossistema e versões:** 2026-11-14 a 2026-11-16, specs 114–123. A F0.12.01 adotou o
  SemVer 2.0.0, com fonte única em `caderno-leitura-0.1/VERSION`, e deu número às versões anteriores.

### Depois do 0.12

- **Modelo de língua na digitalização** (spec 124, `70f46e5`, 2026-12-10): veio do EXP-059 do
  `document-intelligence/`. Não subiu a versão; se ela vira `0.12.1` ou entra no próximo roadmap está **a
  confirmar**.

### Versão 0.14 — Biblioteca aberta (em andamento)

- Aberto em 2026-12-23 com a spec 130 (biblioteca pública); a 131 (coletor do Projeto Gutenberg) vem em seguida.
- **O número 13 não é mais usado** em versões, alphas nem roadmaps, por decisão do usuário em 2026-12-23: do 0.12 passa-se
  ao 0.14. Os roadmaps "0.13 a 0.16" abaixo são a numeração antiga do plano do leitor de manuscritos e precisam de números
  novos se virarem versões do produto.

### Planejados: 0.13 a 0.16 (numeração antiga)

Planejados no subprojeto (`document-intelligence/docs/replanejamento-0.13/`; versão v3, "leitor geral", de
2026-11-20): 0.13 régua e coleta multi-pessoa, 0.14 leitor geral v1, 0.14.5 coleta pelo próprio Leitorum, 0.15
leitor geral v2, léxico e ordem, 0.16 fórmulas, zonas e LDF 2.1. Até 2026-12-11 o trabalho seguiu só como
experimentos (`EXP-0xx`); nenhuma feature de produto desses roadmaps foi aberta.

---

## 2. Regra e Convenção de Versionamento Git

Para garantir que o histórico do Git represente com clareza a evolução arquitetural do projeto, adota-se a seguinte convenção oficial:

### Histórico Retrospectivo (0.1 a 0.4)
Nos Roadmaps 0.1 a 0.4, o versionamento é consolidado no padrão **1 commit por Roadmap**:

```
0.1 └── versão 0.1 — base inicial do acervo e estudos
0.2 └── versão 0.2 — acesso em rede local e personalização
0.3 └── versão 0.3 — gestão, visualização e produtividade
0.4 └── versão 0.4 — navegação espacial, relações e movimento
```

Cada commit representa o marco final acumulado daquele Roadmap.

---

### Novo Padrão a partir da Versão 0.5: 1 Commit por Feature
A partir do **Roadmap 0.5**, abandona-se o modelo de commits acumulados por Roadmap. Adota-se estritamente:

> **1 Commit = 1 Feature Implementada e Validada**

```
Roadmap 0.5
  ├── Feature — Base multiusuário       (1 commit)
  ├── Feature — Autenticação            (1 commit)
  ├── Feature — Conta Google            (1 commit)
  ├── Feature — Sincronização           (1 commit)
  ├── Feature — Perfil                  (1 commit)
  └── ...
```

#### Ciclo Obrigatório de Cada Feature (Spec Kit):
Nenhuma feature é commitada diretamente. O fluxo segue o ciclo completo:
1. `speckit-specify` → Especificar a necessidade em linguagem natural
2. `speckit-clarify` → Clarificar dúvidas e regras de negócio com o usuário
3. `speckit-plan` → Elaborar plano técnico e verificar a constituição
4. `speckit-checklist` → Gerar critérios de aceite
5. `speckit-tasks` → Decompor em tarefas atômicas e ordenadas
6. `speckit-analyze` → Análise de consistência entre spec, plano e tarefas
7. `speckit-implement` → Executar tarefas faseadas
8. `speckit-converge` → Verificar conformidade
9. **Validação**: Executar suítes de testes (`npm test`, `pytest`, `npm run build`)
10. **Commit da Feature**: Realizar o commit unitário da feature concluída

#### Padrão de Mensagens de Commit:
- Idioma: Português.
- Formato: Curto, simples e descritivo.
- Sem nomes artificiais, sem jargões de marketing, sem mensagens vagas.
- Exemplos:
  - `feature — base multiusuário`
  - `feature — autenticação local`
  - `feature — sincronização em nuvem`
  - `feature — perfil do leitor`

### Prática em vigor (atualizado em 2026-12-11)

O ciclo de 10 passos acima é o da emissão da 0.5. Por decisões posteriores do usuário (registradas no
[HANDOFF](contexto/HANDOFF.md) §2 e no [CONTRIBUTING](../CONTRIBUTING.md)):

- spec, plano e tarefas são escritos **juntos** e aprovados numa vez só; a execução segue até o aceite;
- o commit sai logo depois do build; as suítes completas (`pytest` e `npm test`) rodam **a cada 5 features**, e
  falha de feature anterior vai em commit próprio;
- além de `feature — …`, valem `correção — …`, `docs — …` e `teste — …`; no subprojeto,
  `EXP-0NN(document-inteligence) …`;
- desde 2026-12-11, commits e PRs **não levam `Co-Authored-By` de IA** nem a linha "Generated with …"
  ([ADR-001](adr/ADR-001-commits-sem-coautoria-de-ia.md)); o histórico anterior não é reescrito;
- desde a F0.12.01, a versão segue o SemVer 2.0.0 ([CHANGELOG](../CHANGELOG.md)).
