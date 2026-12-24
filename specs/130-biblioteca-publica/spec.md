# Feature Specification: Biblioteca Pública — catálogo, leitura online e filtros por tema

**Feature Branch**: `130-biblioteca-publica`

**Created**: 2026-12-23

**Status**: Aprovada pelo usuário em 2026-12-23, com o acréscimo da leitura sem login (FR-018). Entregue em
2026-12-23 na `0.14.0-alpha.1` e ligada no serviço no mesmo dia, com autorização do usuário (T018).

**Input**: pedidos do usuário em 2026-12-23:
- "transformar o nosso site em um repositório de downloads de pdfs de livros [...] com domínio aberto, onde as
  pessoas poderão baixar ou visualizar os pdfs online";
- catálogo grande, "não apenas livros brasileiros mas de outras línguas também", em até 100 GB do HD;
- "não quero exigir que o usuário faça login para instalar ou ler o livro, podemos salvar o possível em cookies do
  progresso da leitura" (na aprovação);
- categorias que ajudem a achar livros de nicho. Modelo aprovado: **árvore curta + temas + filtros**.

É a etapa 1 de 7. A etapa 2 (coletor automático) está na [spec 131](../131-coletor-gutenberg/spec.md).

---

## 1. Contexto (auditoria de 2026-12-23, só código e documentos)

| Ponto | Situação hoje | Consequência |
|---|---|---|
| Livros | Cada livro pertence a um usuário (`books.user_id`) | A biblioteca precisa de catálogo próprio, separado dos acervos |
| Acesso | Quase todas as telas exigem login; `/compartilhado/{id}` é a exceção para conteúdo | As telas da biblioteca serão públicas |
| Categorias | Há uma árvore de 111 itens em 3 níveis (`canonical_categories.json`) e um catálogo curto de 24. Nenhum tem Genealogia | A árvore serve de ponto de partida, mas não chega aos nichos |
| PDF | Nada no site trata PDF | Falta leitor, envio, validação e entrega |
| Armazenamento | A raiz no HD já existe, com marcador que impede gravar no disco errado (spec 090) | Os livros entram numa pasta nova dessa raiz |
| Backups | O pacote leva banco, capas e cofre | 100 GB de livros não podem entrar nele |
| Buscadores | Tudo recebe `noindex`, salvo uma lista fechada | As páginas da biblioteca entram na lista |

**Decisão central:** a biblioteca tem **banco próprio** (`catalogo.db`), separado do `caderno.db`. O acervo pessoal não
recebe migração, não cresce com milhares de livros e nunca é aberto pelo coletor.

## 2. Direitos autorais: a regra que vale para todo livro

Um livro só é publicado se uma das duas bases estiver registrada e conferida:

1. **Domínio público no Brasil** ([Lei 9.610/1998](https://www.planalto.gov.br/ccivil_03/LEIS/L9610.htm), art. 41): 70
   anos contados de 1º de janeiro do ano seguinte à morte. Na prática, **ano da morte ≤ ano atual − 71** (em 2026,
   até 1955; em 2027, até 1956).
   - Vale para **todas** as pessoas com participação: autor, tradutor, organizador, ilustrador, autor de prefácio ou notas.
   - Falta o ano da morte de alguém, ou a autoria é anônima ou desconhecida: o livro **não** é publicado sozinho; vai
     para conferência.
2. **Licença aberta** que permite redistribuir (por exemplo, CC BY, CC BY-SA, CC0), com o endereço da licença.

"Domínio público nos EUA" não basta. A página informa que a conferência segue a lei brasileira e que quem acessa de
outro país deve conferir a regra local. Isto é uma regra de prudência do projeto, não um parecer jurídico.

---

## 3. User Scenarios & Testing

### US1 — Encontrar um livro sem ter conta (P1)

Como visitante, quero buscar e filtrar o catálogo para achar também livros de nicho.

**Teste independente**: catálogo fictício com 60 livros; a busca "árvore genealógica" chega ao tema Genealogia.

**Acceptance**:
1. **Given** um visitante sem conta, **When** abre `/biblioteca`, **Then** vê a busca, as áreas, os livros recentes e
   alguns temas, sem pedido de login.
2. **Given** o tema Genealogia com o sinônimo "árvore genealógica" e o rótulo inglês "genealogy", **When** alguém busca
   qualquer um deles, com ou sem acento, **Then** o tema aparece no topo ("Tema: Genealogia") e os livros vêm abaixo.
3. **Given** um resultado, **When** a pessoa combina filtros (tema, época, lugar, língua, gênero, autor, categoria),
   **Then** cada opção mostra quantos livros restam, e opções sem resultado não aparecem.
4. **Given** filtros aplicados, **When** a pessoa copia o endereço ou volta no navegador, **Then** a mesma seleção é
   reaberta.
5. **Given** uma busca sem resultado, **Then** a tela sugere tirar filtros e mostra temas próximos, sem beco sem saída.
6. **Given** um celular de 375 px, **Then** os filtros abrem num painel, com contagem no botão e alvos de 44 px.

### US2 — Ver, ler e baixar um livro (P1)

**Acceptance**:
1. **Given** um livro publicado, **When** abro `/biblioteca/obra/<id>-<nome>`, **Then** vejo título, pessoas e seus
   papéis, ano, língua, páginas, tamanho, classificação clicável, fonte com link e **por que o livro é livre**.
2. **When** toco em **"Ler online"**, **Then** o livro abre no leitor do site, com página atual, ir para página, zoom,
   sumário (se o PDF tiver) e tela cheia, no PC e no celular.
3. **When** volto ao mesmo livro no mesmo aparelho, **Then** a leitura reabre na última página, com o mesmo zoom e os
   meus marcadores, e `/biblioteca` mostra **"Continuar lendo"**. Nada disso exige conta nem vai ao servidor, e posso
   apagar tudo num botão.
4. **When** toco em **"Baixar PDF"**, **Then** recebo o arquivo com nome legível (`autor-titulo.pdf`).
5. **Given** outras edições ou traduções da mesma obra, **Then** a página as lista por língua.
6. **Given** livros com temas em comum, **Then** aparecem até 6 em "Livros parecidos".

### US3 — Publicar e corrigir livros (P1, só administrador)

**Acceptance**:
1. **When** envio um PDF e preencho a ficha, **Then** o sistema confere o arquivo e a regra de direitos (§2) e mostra o
   resultado antes de publicar.
2. **Given** a regra não satisfeita, **Then** o livro fica **em conferência**. Só publico registrando por escrito a
   justificativa, que aparece na ficha administrativa com data e responsável.
3. **When** retiro um livro, **Then** página e arquivo respondem 404 na hora, ele sai da busca e do sitemap, e a
   retirada impede que o coletor o traga de volta.
4. **Given** o mesmo arquivo enviado duas vezes, **Then** o sistema avisa e não guarda cópia.

### US4 — Cuidar dos temas (P1, só administrador)

**Acceptance**:
1. Posso criar, renomear, relacionar e desativar temas, e editar sinônimos por língua.
2. Ao **juntar** dois temas, os livros passam para o que fica, o nome antigo vira sinônimo e o endereço antigo
   redireciona.
3. O sistema recusa tema duplicado, comparando sem acento e sem diferença de maiúsculas, inclusive com sinônimos.

### US5 — Pedir a remoção de um livro (P1)

**Acceptance**:
1. Toda página de obra tem "Pedir remoção", sem exigir conta: motivo, explicação e contato opcional.
2. O pedido aparece na administração. Posso retirar o livro ou encerrar o pedido, registrando o motivo.
3. O contato só é visível ao administrador e é apagado 90 dias depois do encerramento.

### US6 — Buscadores (P2)

**Acceptance**: páginas de obra, tema e categoria têm título, descrição, endereço canônico e dados estruturados
(`Book`) **no HTML do servidor**, e entram no `sitemap.xml`. Combinações de filtros, o leitor e os arquivos ficam com
`noindex`.

### Edge Cases

- HD desconectado: o catálogo mostra "Biblioteca indisponível no momento"; o resto do Leitorum funciona normalmente.
- Banco no lugar, mas arquivo ausente: a obra aparece sem os botões de leitura e o problema vai para a administração.
- PDF com senha, corrompido, sem páginas ou que não é PDF: recusado com o motivo.
- Limite de 100 GB ou margem mínima do disco: o envio é recusado antes de gravar.
- Limite de downloads do visitante ou do dia: mensagem com o horário em que volta; a leitura já aberta não é cortada.
- Um tema sem livros publicados não aparece ao público.
- Obra sem capa: usa a capa tipográfica do site.

---

## 4. Classificação

### 4.1 Os três blocos

| Bloco | Exemplo | Regras |
|---|---|---|
| **Árvore curta** | História → Genealogia e História da Família | Só área e categoria. Um livro pode estar em várias. Toda obra publicada tem ao menos uma |
| **Temas** | Genealogia, Heráldica, Imigração | Vocabulário controlado, com rótulos e sinônimos por língua e temas relacionados. Quantidade livre |
| **Filtros** | Época, lugar, língua, gênero, autor | Listas independentes entre si. Época e lugar são hierárquicos (Século XIX dentro de Idade Contemporânea; Lisboa dentro de Portugal) |

"História Medieval" não é categoria: é um **atalho** salvo para História + Idade Média, e aparece na navegação.

### 4.2 Como os filtros combinam

- Filtros diferentes se somam: tema Genealogia **e** lugar Portugal.
- Dentro de época, lugar, língua, gênero, autor e categoria, marcar dois amplia: português **ou** inglês.
- Dentro de temas, marcar dois restringe: Genealogia **e** Heráldica.
- Escolher um item pai inclui os filhos: Portugal inclui Lisboa.

### 4.3 Vocabulário inicial

Sai de um arquivo versionado no projeto: 10 a 12 áreas, cerca de 80 categorias (a partir da árvore atual, movendo
épocas e lugares para os filtros), cerca de 150 temas, 25 épocas, 60 lugares e 25 gêneros, com rótulos em português
e inglês. Depois disso, o administrador manda: uma atualização do arquivo nunca desfaz edições feitas na tela.

As categorias dos acervos pessoais **não mudam**.

---

## 5. Requirements

- **FR-001 Banco próprio**: `<raiz>/biblioteca/catalogo.db`, com migrações próprias (`backend/migrations_biblioteca/`),
  WAL e chaves estrangeiras. Nenhuma migração no `caderno.db`. Sem raiz configurada, usa a pasta do banco.
- **FR-002 Arquivos**: `<raiz>/biblioteca/arquivos/aa/bb/<sha256>.pdf`, com gravação atômica e sem duplicatas. O nome no
  disco nunca vem do usuário nem da fonte.
- **FR-003 Limites**: `LEITORUM_LIBRARY_MAX_BYTES` (padrão 100.000.000.000) para a pasta toda e margem mínima livre já
  usada pelo cofre. Um valor inválido impede a partida, como nas cotas da spec 090.
- **FR-004 Direitos**: função pura `avaliar_direitos(pessoas, licença, hoje)` que devolve `livre`, `conferir` ou
  `recusado` com o motivo. É o único caminho para publicar, inclusive para o coletor.
- **FR-005 Estados**: `rascunho`, `conferencia`, `publicada`, `retirada`. Só `publicada` é visível ao público.
- **FR-006 Validação de PDF**: assinatura, abertura, número de páginas, sem senha, até 200 MB. Arquivos com JavaScript
  ou anexos embutidos vão para conferência.
- **FR-007 Busca**: FTS5 sem acento em título, subtítulo, pessoas (com nomes alternativos), rótulos e sinônimos dos
  termos em todas as línguas, com peso maior para título, tema e autor.
- **FR-008 API pública** (sem login, só leitura): `GET /api/biblioteca/estado`, `/inicio`, `/obras`,
  `/obras/{id}`, `/termos/{tipo}/{slug}`, `/sugestoes`; `POST /api/biblioteca/pedidos-de-remocao` com limite por visitante.
- **FR-009 API administrativa** (`AdminUser`): obras, arquivos, termos, conferência e pedidos, em
  `/api/admin/biblioteca/*`, com registro na auditoria existente.
- **FR-010 Entrega**: `GET /biblioteca/arquivo/{id}/{nome}.pdf` com suporte a intervalos, `nosniff` e
  `Cache-Control: private, max-age=3600`, para que a Cloudflare não guarde cópias de arquivos grandes nem de livros
  retirados. O armazenamento fica atrás de uma interface única, para trocar o HD pelo R2 sem mexer nas telas.
- **FR-011 Proteção da internet de casa**: por visitante, 30 livros diferentes por hora; no total, 20 GB por dia. Ambos
  configuráveis. O endereço IP fica só na memória, nunca no banco. Guarda-se apenas o total de downloads por livro.
- **FR-012 Telas**: `/biblioteca`, `/biblioteca/tema/:slug`, `/biblioteca/categoria/:slug`, `/biblioteca/obra/:slug`,
  `/biblioteca/obra/:slug/ler`, `/biblioteca/sobre` e `/admin/biblioteca`. Seguem os 10 temas visuais, contraste
  ≥ 4,5:1, alvos de 44 px e teclado.
- **FR-013 HTML do servidor**: as rotas de obra, tema e categoria devolvem o `index.html` com metadados, dados
  estruturados e um resumo legível sem JavaScript dentro de `#app`, tudo com escape.
- **FR-014 Leitor**: `pdfjs-dist` (Apache-2.0) empacotado no build, carregado só na tela do leitor, sem afrouxar a CSP
  e com execução de scripts do PDF desligada.
- **FR-015 Textos do site**: "Seus dados", Desafio F12, Sobre e robots passam a descrever a biblioteca, os limites e o
  que é guardado.
- **FR-016 Chave geral**: `LEITORUM_LIBRARY=on|off`, padrão `off`. Desligada, menu, rotas e API não aparecem.
- **FR-017 Backup**: cópia semanal do `catalogo.db`, mantendo 8, na pasta de backups e na segunda pasta, se houver. Os
  arquivos de livro **não** entram; a administração exporta uma lista com fonte e SHA-256 para baixá-los de novo.

- **FR-018 Sem login**: buscar, ler, baixar e pedir remoção **nunca** exigem conta, nem mostram convite que bloqueie a
  tela. O progresso (página, zoom, marcadores, livros recentes) fica no armazenamento local do navegador, e não em
  cookies, que seriam enviados ao servidor a cada pedido. Se o navegador bloquear o armazenamento, a leitura funciona sem
  guardar o progresso.

### Entidades (no `catalogo.db`)

- **obra**: uma edição numa língua. Título, subtítulo, título original, ano, língua, descrição, estado, base de
  direitos, licença, fonte, endereço e código na fonte, datas; `grupo_id` une edições da mesma obra.
- **pessoa** e **participação**: nome, nomes alternativos, nascimento, morte; papel na obra.
- **termo**: tipo (área, categoria, tema, época, lugar, gênero, atalho), pai, estado, destino se foi juntado.
- **rótulo do termo**: língua, texto, texto normalizado, preferido ou sinônimo.
- **relação entre termos** e **obra–termo** (com origem: manual ou automática).
- **assunto original**: o que a fonte informou, guardado sem alteração, para reclassificar depois.
- **arquivo**: formato, SHA-256, tamanho, páginas, se foi gerado por nós.
- **pedido de remoção**.

## 6. Success Criteria

- **SC-001**: com 20 mil obras fictícias, busca com 3 filtros e contagens responde em até 500 ms (percentil 95) nesta
  máquina.
- **SC-002**: "árvore genealógica", "arvore genealogica" e "genealogy" levam ao mesmo tema.
- **SC-003**: nenhum livro com pessoa sem ano de morte, morta há menos de 71 anos-calendário ou com licença que proíbe
  redistribuir é publicado sem justificativa registrada (testes nas viradas de ano 1955/1956 e 2026/2027).
- **SC-004**: um visitante abre, lê, muda de página e baixa um livro em 375 e 1366 px, sem conta e sem erro no console.
- **SC-005**: livro retirado responde 404 em página, API, arquivo e sitemap no pedido seguinte.
- **SC-006**: com a biblioteca ligada, os testes existentes de acervo, privacidade e segurança continuam passando, e o
  `caderno.db` de teste não muda de esquema.
- **SC-007**: teste automático confirma que nenhuma rota da biblioteca consulta o `caderno.db`, salvo a verificação de
  administrador e a auditoria.

- **SC-008**: com `REQUIRE_AUTH` ligado e sem sessão, um teste percorre todas as rotas públicas da biblioteca, inclusive
  leitura e download, sem receber 401, 403 ou redirecionamento para o login, e nenhuma resposta grava cookie.

## 7. Fora do escopo

- Coleta automática (spec 131) e outras fontes (etapa 3).
- Botão "Estudar este livro" e posição de leitura na conta (etapa 4); página rica (5); avaliações (6); voz (7).
- Envio de livros por usuários; OCR de livros escaneados; EPUB para baixar.
- Mover arquivos para o R2: só se a internet de casa ou a Cloudflare limitarem.

## 8. Clarifications (recomendações já adotadas no texto; a aprovação da spec as confirma)

- **Q1 — Que número de versão usar?** **Decisão do usuário (2026-12-23):** a biblioteca é a versão e o roadmap de produto
  **0.14**. O **0.13 foi pulado, e o número 13 não é mais usado** em versões nem em roadmaps. O leitor de manuscritos
  continua na linha própria que a tela de versões já usa ("Leitura 0.x"). Os documentos antigos do
  `document-intelligence/` que citam 0.13 a 0.16 ficam como registro; o `HISTORICO-ROADMAPS.md` ganha uma nota.
- **Q2 — Os 100 GB são os mesmos dos manuscritos?** **Recomendação:** não; são 100 GB a mais, só para livros. O D: tinha
  850 GB livres em 2026-12-23.
- **Q3 — Quem publica?** **Recomendação:** só o administrador e o coletor, pelo risco de pirataria no envio aberto.
