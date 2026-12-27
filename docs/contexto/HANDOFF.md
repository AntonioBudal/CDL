# HANDOFF — Leitorum (leia primeiro)

**Atualizado em:** 2026-12-27, na versão 0.14.0-alpha.8 (specs 130, 131, 134, 135, 136, 137, 138 e 140). Antes: 2026-12-14 (spec 129), 2026-12-11 (spec 125) e 2026-11-16 (fecho do 0.12).
**Para quem:** cada conversa nova de lote. Leia este arquivo, `AGENTS.md` e o roadmap do lote antes
de mexer em código. Ao encerrar, atualize este arquivo, `docs/contexto/RETOMADA.md` e o `CHANGELOG.md` da raiz.
Visão geral de todos os roadmaps: `docs/HISTORICO-ROADMAPS.md`.

---

## 1. Onde estamos

- **Em 2026-12-27:** a [spec 140](../../specs/140-leitor-novo-no-motor/spec.md) troca o leitor da digitalização pelo B2 do EXP-066
  (versão `0.14.0-alpha.8`, sem migração). O ONNX fica **fora do Git**, em `motor/models/`, e cada checkout precisa da própria
  cópia (`document-intelligence/experiments/EXP-066-…/harness/instalar_leitor.py <pasta do motor>`). Sem o arquivo, o motor volta
  ao leitor antigo sem erro: conferir com `motor\.venv\Scripts\python -I -m leitorum_motor check`. **Falta, com o usuário (T016):**
  reiniciar o serviço e ler uma foto própria. Os autores das bases só são avisados depois da meta de 5 %.
- **Em 2026-12-26:** versão **`0.14.0-alpha.7`**, roadmap **0.14 "Biblioteca aberta"**, com a
  [spec 130](../../specs/130-biblioteca-publica/spec.md) entregue. **O número 13 não é mais usado** (nem versão, nem alpha,
  nem roadmap). Código em `backend/app/library/`, banco próprio `catalogo.db` com migrações em
  `backend/migrations_biblioteca/`, telas em `frontend/src/views/library/`. Desligada por padrão no código;
  **ligada no serviço desde 2026-12-23**, com os livros em `D:\Leitorum\biblioteca`. A
  [spec 131](../../specs/131-coletor-gutenberg/spec.md) (coletor do Projeto Gutenberg, `backend/app/library/collector/`)
  está **ligada desde 2026-12-24**: a tarefa do Windows "Leitorum - coletor da biblioteca" roda todo dia das 2h às 6h, com
  meta de 100 livros por semana e publicação automática do que não tem dúvida. Os duvidosos (até 5 por semana) esperam o usuário. O catálogo do serviço vai à revisão `0002`
  na primeira execução do coletor: não voltar a um código anterior à spec 131 depois disso.
  A [spec 134](../../specs/134-capas-classicas/spec.md) (capas clássicas, `backend/app/library/covers/`) está concluída e no ar
  desde 2026-12-23, sem migração, com os 20 PDFs do piloto já com a capa.
  A [spec 135](../../specs/135-leitor-ajuste-de-pagina/spec.md) (leitor com corte de margens e modos de página) está
  implementada, só no frontend. A [spec 136](../../specs/136-modo-leitura/spec.md) (modo leitura,
  `backend/app/library/reading.py` e `book_style.py`) está no ar desde 2026-12-23, sem migração. Os cinco livros foram
  conferidos pelo usuário em 2026-12-24.
  A [spec 137](../../specs/137-levar-para-estudos/spec.md) (levar um livro para os estudos) está implementada, sem migração.
  No ar desde 2026-12-24. **Falta, com o usuário (T005):** levar um livro com a conta própria.
  A [spec 138](../../specs/138-lembretes-de-anotacao/spec.md) (lembretes de anotação no leitor) está implementada, com a
  migração **`0044`** (`books.library_work_id` e `chapters.library_anchor`) e os textos prontos na versão 2.
  No ar desde 2026-12-26, com o banco ativo na `0044`. **Falta, com o
  usuário (T016):** ler dois capítulos com a conta própria e aprovar o ritmo dos convites.
  A **139** está reservada para anotação por voz: modelo aberto primeiro; um modelo próprio só depois do leitor de manuscritos.
- **Em 2026-12-14:** versão **`0.12.1`** ([spec 129](../../specs/129-evolucao-da-leitura-nas-versoes/spec.md)): as
  entregas depois do fecho de um roadmap sobem o terceiro número. A tela "Evolução das versões" mostra essas
  atualizações e a linha do tempo da leitura de manuscritos (`frontend/src/data/readingHistory.ts`, Leitura 0.1 a
  0.9), que deve ser atualizada a cada fase do `document-intelligence/`.
- **Em 2026-12-11:** versão `0.12.0`. O Roadmap 0.12 fechou em 2026-11-16 (abaixo). Depois dele entrou a spec **124**
  (modelo de língua na digitalização, `70f46e5`, 2026-12-10), que passou a contar na `0.12.1`.
  A spec **125** organizou a documentação, a **126** reescreveu o histórico sem a coautoria de IA e a **127**
  padronizou as mensagens de commit e ligou o hook `.githooks/commit-msg` (hashes antigos no mapa
  `docs/contexto/MAPA-DE-HASHES-2026-12-11.md`). A **128** (2026-12-12) marcou as versões com *tags* anotadas
  `v0.1.0`…`v0.12.0` e notas em `docs/releases/`. Próximo roadmap de produto: a definir pelo usuário. Os roadmaps 0.13 a
  0.16 estão só planejados, em `document-intelligence/docs/replanejamento-0.13/`.

- **Plano mestre** de 2026-11-01, renumerado para **0.10, 0.11 e 1.0** (os números 0.8 e 0.9 já eram roadmaps
  entregues), com prazo de 15/11/2026. O 0.10 e o 0.11 foram entregues até 2026-11-14; nesse dia o usuário renomeou o
  "1.0" para **0.12** (a 1.0 está longe). Prazo do 0.12: não definido.
- **`main`** está em dia com o trabalho até 2026-11-07: o lote 2 do 0.10 foi levado ao `main` por fast-forward a
  cada feature. **Push pendente** (o usuário faz) e, depois dele, `Restart-Service -Name Leitorum`.
- **Roadmap 0.10 concluído.** **Roadmap 0.11:** lote 1 (F0.11.01 a .05) concluído e fechado em 2026-11-09 com as
  suítes completas. O banco ativo foi migrado pelo usuário até a **0039** em 2026-11-14 (snapshot validado
  `D:\Leitorum\backups\caderno-pre-migracao-20261115-004129.db`) e o serviço voltou a funcionar com o 0.11.
  **Pendente no banco ativo: migração `0040`** (F0.12.02), pelo procedimento do §3.

### Roadmap 0.10 (redesenho, segurança e ergonomia)

| Feature | Situação | Commit | Spec |
|---|---|---|---|
| F0.10.01 Header leve e variante neutra de botão (`.quiet`) | Concluída | `d2acbc0` | `specs/092-header-leve-botao-neutro/` |
| F0.10.02 Endurecimento de segurança (CSP, origem, noindex, security.txt, `secure_delete`) | Concluída | `cbdb228` | `specs/093-endurecimento-seguranca/` |
| F0.10.02.5 Capa, contraste e gerenciamento de capítulos (emergência) | Concluída | `a770e20`, `c673f95` | `specs/094-correcoes-capa-capitulos/` |
| F0.10.03 Painel de Sistema (commit, revisão do banco, integridade, backups) | Concluída | `1c1ddac` | `specs/095-painel-sistema-soberania/` |
| F0.10.04 Revisão: baldes, sessões 5/10/15, gaveta de contexto | Concluída | `0f47ad3` | `specs/096-revisao-baldes-sessao/` |
| F0.10.05 Destaques: cópia ABNT (NBR 10520:2023 e 6023), citação literal × texto do leitor | Concluída | `0a131bd` | `specs/098-destaques-abnt-tipografia/` |
| F0.10.06 Importar: dados da obra na faixa, prévia da referência em 3 escopos (`referenceScopes.ts`) | Concluída | `00512e6` | `specs/099-importar-metadados-referencias/` |
| F0.10.07 Amigos: leituras e estudos em comum no perfil (`/api/users/{username}/in-common`) | Concluída | `5297907` | `specs/100-amigos-em-comum/` |
| F0.10.08 Landing: Desafio F12 (endereços contatados e CSP ao vivo) e custo com fontes e datas | Concluída | `c6a8fd0` | `specs/101-landing-confianca-f12/` |
| F0.10.10 Correções reservadas (6 itens aprovados em 2026-11-07) | Concluída | `45e1589` | `specs/102-correcoes-reservadas-010/` |

Inbox e Lixeira do plano já estavam atendidas pelo código (auditoria de 2026-11-01); só conferir se surgir dúvida.
O **lote 1** (F0.10.01 a .04) fechou com as suítes completas em 2026-11-03. O **lote 2** (F0.10.05 a .10; não há
F0.10.09) fechou em 2026-11-07: `npm test` 749/749, `pytest` completo 788 aprovados e 4 pulados, build ok; a
única falha antiga (testes sensíveis a CRLF) foi corrigida em commit próprio (`b13db1c`).

### Roadmap 0.11 (motores)

| Feature | Situação | Spec |
|---|---|---|
| F0.11.01 Estados de leitura do livro (Quero ler, Lendo, Lido, Abandonado, datas) | Concluída (migração `0034`) | `specs/103-estados-leitura-livro/` |
| F0.11.02 Bandeja de triagem por capítulo (captura com capítulo, bandeja na página do livro) | Concluída (migração `0035`) | `specs/104-bandeja-triagem-capitulo/` |
| F0.11.03 Importar destaques do Kindle (`My Clippings.txt`) e do Kobo (`KoboReader.sqlite`) para a Mesa | Concluída (sem migração) | `specs/105-importar-kindle-kobo/` |
| F0.11.04 ISBN sob demanda (BrasilAPI → Open Library, pelo servidor), editora e local; referência ABNT completa | Concluída (migração `0036`) | `specs/106-isbn-sob-demanda/` |
| F0.11.05 Referências em 3 escopos: ABNT, APA, BibTeX e CSL-JSON (obra, trecho, obras citadas; bibliografia do acervo) | Concluída (sem migração) | `specs/107-referencias-tres-escopos/` |
| F0.11.06 Léxico de conceitos derivado das seções Conceitos; `[[conceito:Termo]]` no editor e na leitura | Concluída (sem migração) | `specs/108-lexico-conceitos/` |
| F0.11.07 Validador de paráfrase (Jaccard de trigramas no navegador, contra capturas e citações literais do livro) | Concluída (sem migração) | `specs/109-validador-parafrase/` |
| F0.11.08 Evolução da revisão: `difficulty_weight` e fila, cartões de conceito, conceitos frágeis, Memória do Dia | Concluída (migração `0037`) | `specs/110-evolucao-revisao/` |
| F0.11.09 Receptor: Readest pela API compatível com o Readwise (token de recepção); KOReader pelo JSON do exportador | Concluída (migração `0038`) | `specs/111-receptor-koreader-readest/` |
| F0.11.10 Recorte e giro da foto antes da leitura na digitalização | Concluída (sem migração) | `specs/112-recorte-foto-digitalizacao/` |
| F0.11.11 Cadernos de síntese com transclusão (`![[…]]` de estudo, seção e destaque; exportação; pacote da conta) | Concluída (migração `0039`) | `specs/113-cadernos-sintese/` |

Lote 1 do 0.11 fechado em 2026-11-09: `npm test` 774/774, `pytest` 825 aprovados e 4 pulados, build ok; correção da
chave estrangeira da 0035 em commit próprio (`d256593`).

Lote 2 do 0.11 (F0.11.06 a .10) fechado em 2026-11-12: `npm test` 796/796, `pytest` 854 aprovados e 4 pulados,
build ok; nenhuma falha de feature anterior.

Lote 3 do 0.11 (F0.11.11) fechado em 2026-11-14: `npm test` 799/799, `pytest` 858 aprovados e 4 pulados (depois
da correção abaixo), build ok. A suíte completa acusou 1 falha intermitente de feature anterior (086):
`test_client_disconnect_kills_engine_and_cleans` simulava a desconexão pela contagem de chamadas e, com a máquina
carregada, ela chegava antes de o motor falso subir; corrigido só no teste, em commit próprio (`1de8d06`), e conferido
8 vezes seguidas sem falha.

**Roadmap 0.11 concluído** (F0.11.01 a .11). Próximo: **Roadmap 0.12** (abaixo), a começar pela spec 114.

### Roadmap 0.12 (antigo "1.0": comunidade, ecossistema e versões) — fechado em 2026-11-16

Em 2026-11-14 o usuário renomeou o Roadmap 1.0 para **0.12** (a 1.0 ainda está longe) e acrescentou, como primeira
feature, a versão no rodapé e a tela escondida "Evolução das versões". Detalhes, ordem e convenção de versão
(SemVer 2.0.0, `0.12.0-alpha.N`): **`docs/contexto/ROADMAP-0.12.md`**.

F0.12.01 versão no rodapé e "Evolução das versões" (spec 114, **concluída**; versão `0.12.0-alpha.1`) · F0.12.02 estudos publicados na web,
`/compartilhado/:id` (spec 115, **concluída**; versão `0.12.0-alpha.2`; migração `0040`) · F0.12.03 importadores (spec 116, **concluída**;
versão `0.12.0-alpha.3`; Readwise sem conferência com arquivo real) · F0.12.04 feeds RSS/Atom/JSON (spec 117, **concluída**; versão `0.12.0-alpha.4`) · F0.12.05 exportar o livro em JSON Canvas (spec 118, **concluída**; versão `0.12.0-alpha.5`) · F0.12.06 oclusão de imagem
(spec 119, **concluída**; versão `0.12.0-alpha.6`; migração `0041`, falta rodar no banco ativo) · F0.12.07 círculos de leitura com trava
anti-spoiler (spec 120, **concluída**; versão `0.12.0-alpha.7`; migração `0042`, falta rodar no banco ativo; sem aviso no sininho) · F0.12.08 simplificação de nomes (spec 121, **concluída**; versão
`0.12.0-alpha.8`) · F0.12.09 seletor de idioma, só a fundação (spec 122, **concluída**; versão `0.12.0-alpha.9`;
migração `0043`, falta rodar no banco ativo) · F0.12.10 pequenas melhorias de
usabilidade (spec 123, **concluída**; versão `0.12.0-alpha.10`). **As 10 features do 0.12 estão entregues**; fechar o
roadmap foi decidido pelo usuário em 2026-11-16.

**Lote 1 do 0.12 fechado (F0.12.01–05):** `npm test` 811/811 e `pytest` completo 884 passou, 4 pulados (teste antigo de
indexação de `/compartilhado/1` corrigido em commit próprio). Próximo lote: F0.12.06–10.

**Lote 2 do 0.12 fechado (F0.12.06–10):** `npm test` 825/825 e `pytest` completo 896 passou, 4 pulados, nenhuma falha.

**Roadmap 0.12 concluído e fechado em 2026-11-16** (versão `0.12.0`, "Fechado" na linha do tempo). Banco ativo
ainda sem as migrações `0041` a `0043` (procedimento do §3). Próximo roadmap: a definir pelo usuário.

---

## 2. Como trabalhamos (decisões do usuário em vigor)

- **Spec Kit:** spec, plano e tarefas **juntos** em `specs/NNN-*/`, uma aprovação por feature; depois, executar até o
  fim sem parar em checkpoints. Próximo número livre de spec: **140** (132 aprovada e à espera; 133 e 139 reservadas).
- **Testes:** suítes completas (`npm test` e `pytest` inteiro) **a cada 5 features**; entre elas, `npm run build` e os
  testes novos da feature. Falha de feature anterior vai em **commit próprio**.
- **Commit** logo depois do build (vale mesmo contra o AGENTS.md §6, por decisão do usuário). Mensagem em português,
  curta: `feature — …`, `correção — …`, `docs — …`. **Sem `Co-Authored-By` de IA** nem linha "Generated with …"
  em commits e PRs, desde 2026-12-11 (`docs/adr/ADR-001-commits-sem-coautoria-de-ia.md`). O histórico foi limpo em
  2026-12-11 com push forçado (`docs/adr/ADR-003-reescrita-do-historico-sem-coautoria.md`); hash antigo → novo em
  `docs/contexto/MAPA-DE-HASHES-2026-12-11.md`.
- **Push** só quando o usuário pedir. Nunca commitar `query`, `stop`, `.claude/` nem `.agents/` (fora do Git desde a
  spec 125).
- **Versão (desde a F0.12.01):** SemVer 2.0.0, fonte única em `caderno-leitura-0.1/VERSION`. Ao concluir cada feature
  do roadmap em andamento, no mesmo commit: subir o `alpha.N` em `VERSION`, `frontend/package.json` e
  `frontend/package-lock.json` (as duas entradas) e marcar `done: true` em `frontend/src/data/versionHistory.ts` (o
  teste `feature-114-versoes` cobra). Ao fechar o roadmap: `0.MINOR.0` e a entrada `closed`. Detalhes em
  `docs/contexto/ROADMAP-0.12.md`.
- **Migração de banco:** só com pedido explícito e backup verificado (AGENTS.md §2).
- **Dados reais:** nunca ler, nem para contar (AGENTS.md §1). Validação sempre com dados fictícios.

## 3. Armadilhas conhecidas

- **Build depois do commit.** O painel de Sistema compara o commit da interface (gravado no build) com o do servidor;
  build antes do commit gera falso aviso de divergência.
- **Depois do push, o serviço precisa reiniciar** para valer: `Restart-Service -Name Leitorum` (o usuário roda). Sem
  isso, a interface nova chama rotas que o backend antigo não tem (foi o 405 de 2026-11-02).
- **Migração no banco ativo:** o `iniciar.py` recusa subir quando a revisão do banco não é a última do código.
  Pelo AGENTS.md §2, só com pedido explícito. Procedimento:
  1. Parar o serviço (PowerShell como administrador): `Stop-Service -Name Leitorum`.
  2. Migrar, na pasta `caderno-leitura-0.1\backend` do checkout principal:
     `.\.venv\Scripts\python.exe -m alembic upgrade head`. Antes de mexer no banco, o Alembic cria e valida o
     snapshot `backups\caderno-pre-migracao-AAAAMMDD-HHMMSS.db` (hora em UTC) na pasta de backups da raiz de
     armazenamento — nesta máquina, **`D:\Leitorum\backups\`**, não `backend\backups` (com cópia na segunda pasta de
     backups, se configurada)
     e aborta a migração se o snapshot falhar.
  3. Conferir o snapshot: `.\.venv\Scripts\python.exe -m app.services.maintenance verificar-snapshot <caminho>`.
  4. Iniciar o serviço: `Start-Service -Name Leitorum` (ou `Restart-Service`).
- **Rota nova no frontend:** registrar o nome em `specs/076-estrategia-responsiva/contracts/responsive-decisions.contract.md`,
  `specs/081-regressao-responsiva/contracts/regression-coverage.contract.md` e `.../data-model.md` (guardas 076/081).
- **Saídas de rede do servidor:** login com Google, capa por endereço e busca por ISBN (desligável com
  `LEITORUM_ISBN_LOOKUP=off`). Qualquer saída nova precisa atualizar "Seus dados" e o Desafio F12 da landing.
- **Migração com chave estrangeira:** usar `batch_alter_table` com o nome da convenção (`fk_<tabela>_<coluna>_<alvo>`);
  `ALTER TABLE ... ADD COLUMN ... REFERENCES` cria a chave sem nome e o `alembic check` falha.
- **Nunca rodar `npm run build` junto com o `pytest`.**
- **Quebras de linha (CRLF × LF):** com `core.autocrlf`, o checkout principal e os worktrees ficam com arquivos
  mistos (só os tocados viram CRLF). Testes que procuram trechos de código com `\n` devem importar
  `tests/helpers/normalize-eol.mjs` (ou normalizar ao ler). Edições por script: preservar o CRLF do arquivo.
- **Conversa em worktree:** depois de cada commit, `git -C C:/Users/User/caderno merge --ff-only <branch>` e
  `npm run build` no checkout principal (o serviço serve o `dist` de lá). O worktree não tem `node_modules`: uma
  junção para o do checkout principal resolve (`New-Item -ItemType Junction`).
- **Landing no servidor de validação:** com `REQUIRE_AUTH` desligado o dono é redirecionado para `/livros`; criar
  o arquivo `auth-on` ao lado do `serve.py` para ver a landing como visitante. Banco novo pede a senha mestra
  (`POST /api/auth/setup-owner` com senha de teste gerada); POST/PUT pela API exigem o cabeçalho `Origin`.
- **`pytest`:** desde 2026-11-07 o `conftest.py` aponta para um banco temporário e recusa o banco ativo (spec 097).
  Mesmo assim, rodar com `CADERNO_DATABASE_PATH` para um arquivo descartável, `LEITORUM_SECONDARY_BACKUP_DIR=""` e
  `LEITORUM_STORAGE_ROOT=""`. Suíte completa: ~7 min; em 2026-11-09, 825 aprovados e 4 pulados.
- **Regra global de botões** (`appearance-advanced.css`, especificidade 0,4,0) pinta todo `<button>` com o destaque e
  vence o CSS dos componentes. Controles secundários usam a variante **`.quiet`** (ganchos `--quiet-bg`,
  `--quiet-border`, `--quiet-fg`, `--quiet-fg-disabled`). Elementos com cara de link dentro de texto: usar `<a>`.
- **Classes globais com nomes genéricos** já existentes (`.source-text`, `.study-tabs` etc.) colidem com classes
  novas; procurar no CSS global antes de nomear.
- **Edição de arquivos pelo Bash:** o shell converte `\\` em `\` nos heredocs e se confunde com crases. Para edições
  com barras ou template strings, escrever um script Python num arquivo e rodá-lo, ou usar a ferramenta de edição.
- **Painel do navegador oculto:** congela transições, animações e `requestAnimationFrame` (trocas de página do Vue e
  revelações ficam paradas). Para medir layout, injetar CSS que zera `transition`/`animation` e navegar direto para a
  URL em vez de trocar de rota por clique.
- **Servidor de validação:** `serve.py` sobe o backend na porta 8010 com banco temporário e dados fictícios (Alembic
  `upgrade head`, `REQUIRE_AUTH` só se existir um arquivo `auth-on` ao lado). A última cópia está no scratchpad da
  conversa antiga (`C:\Users\User\AppData\Local\Temp\claude\C--Users-User-caderno\e06556a9-7f74-4683-a750-476ded401d76\scratchpad\visual\serve.py`);
  numa conversa nova, recriar no próprio scratchpad. Reiniciar o servidor depois de mudar o backend.

## 4. Integrado ao `main` em 2026-11-07 (vindo de conversas laterais)

- **087, autorização antes de gerar backup** (`a35faf4`): `/api/backup` e `/api/backup/bundle` geravam a cópia do
  banco antes de checar o administrador. Corrigido; testes em `test_security_privileged_access.py`.
- **097, isolamento do banco nos testes** (`specs/097-isolamento-banco-testes/`, renumerada de 086): `conftest.py`
  com banco temporário e guarda em `sqlite3.connect` e `sqlite3.dbapi2.connect`; 11 testes-guarda.
- Handoffs das conversas laterais, mantidos para consulta: `docs/arquivo/handoffs/` (antes em `docs/contexto/handoffs/`).

## 5. Pendências e pontos a conferir

- **Digitalização (086):** falta validação manual (temas, celular, 320 px, rede desligada) e o resultado de uma foto
  real depois da correção de memória (088). Desde a F0.10.10, `busy` e `low_memory` guardam a foto e oferecem
  "Tentar de novo" (conferido só por testes: o servidor de validação não tem o motor de leitura).
- **Preços da landing** (`components/landing/costSources.ts`, consultados em 07/11/2026): conferir nas fontes e
  trocar valores e `checkedAt` quando forem revistos.
- **Lote 2, conferências só por teste ou script:** cópia ABNT colada de fato no Word/Docs; conflito de versão (409)
  ao completar os dados do livro na Importar; cópia da barra flutuante do estudo.
- **Responsividade:** validação em aparelho real nunca foi registrada.
- **Login com Google** com `Referrer-Policy: same-origin`: conferido só até o botão carregar; falta um login real.
- **Celular via Tailscale:** se salvar der "Origem do pedido não autorizada", acrescentar a origem em
  `LEITORUM_TRUSTED_ORIGINS` (o log do serviço mostra qual foi recusada).
- **Imagens externas** em estudos deixaram de carregar (CSP); caminho: enviar pela área de imagens.
- **`/compartilhado/{id}`:** existe desde a F0.12.02 (HTML do servidor). Só é alcançável fora da rede se o
  Leitorum estiver exposto (domínio ou Tailscale Funnel); o endereço canônico e o do sitemap vêm de `APP_BASE_URL`
  (padrão `https://leitorum.com`): configurar quando expor.
- **Licença:** o repositório não tem arquivo de licença. Desde a F0.10.10 nenhum texto diz "software livre"; o
  rodapé diz "Código-fonte público". Escolher uma licença é decisão do dono.
- **`ROADMAP-0.10.md`, `ROADMAP-0.11.md`:** ainda não escritos; este arquivo faz as vezes deles. O `ROADMAP-0.12.md`
  existe desde 2026-11-14.
- **`components/layout/AppFooter.vue`** não é usado (o rodapé real está no `App.vue`); remover ou adotar quando for
  conveniente.
- **Tags git** `v0.1.0` … `v0.11.0`: sugeridas na spec 114, só com pedido do usuário (o push das tags é público).
