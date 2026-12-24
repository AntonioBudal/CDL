# Tasks — Biblioteca Pública

**Input**: [spec.md](spec.md) e [plan.md](plan.md). Dados fictícios; o `caderno.db` ativo não é tocado nem migrado.
Cada tarefa de código começa pelos testes que falham.

## Fase 1 — Base

- [x] T001 Worktree e branch. Conferir versões e licenças de `pypdf` e `pdfjs-dist`. Provar o leitor num build com a CSP
  real, no PC e em 375 px (PDF fictício com imagem JPEG 2000). Se falhar, parar e trazer a alternativa.
- [x] T002 `library/config.py` e `db.py`: chave geral, pasta, limites, marcador do HD, indisponibilidade sem banco vazio;
  `conftest.py` isolado.
- [x] T003 `migrations_biblioteca/0001`, modelos e índices; upgrade, downgrade e comparação com os modelos; partida pelo
  `lifespan` do app; teste de que o esquema do `caderno.db` não muda.

## Fase 2 — Regras

- [x] T004 `rights.py`: domínio público por pessoa e papel, viradas de ano, dados ausentes, anônimos, licenças.
- [x] T005 `storage.py` e `pdf_check.py`: gravação atômica, SHA-256, duplicata, limite e margem, recusas.
- [x] T006 `terms.py`, `catalog.py`, `search.py` e `library_terms.json`: hierarquia, sinônimos, relações, junção com
  redirecionamento, FTS5, filtros e contagens; carga com 20 mil obras fictícias (SC-001).

## Fase 3 — API e entrega

- [x] T007 Rotas públicas e administrativas, auditoria, pedidos de remoção e expurgo do contato em 90 dias.
- [x] T008 `delivery.py`: intervalos, nomes, cabeçalhos, limites, contagem sem IP; livro retirado responde 404;
  varredura das rotas públicas sem sessão e sem cookies (SC-008).
- [x] T009 `pages.py`, robots, sitemap e `security_headers.py`; testes de escape e de `noindex`.
- [x] T010 `backup.py`: cópia semanal, retenção de 8 e lista de arquivos com fonte e SHA-256.

## Fase 4 — Telas

- [x] T011 Catálogo, tema e categoria: busca com sugestões, filtros no endereço, contagens, painel móvel, estado vazio.
- [x] T012 Página da obra: pessoas, direitos, classificação, edições, parecidos, pedido de remoção.
- [x] T013 Leitor: páginas sob demanda, ir para página, zoom, sumário, tela cheia, teclado; progresso, zoom, marcadores e
  "Continuar lendo" no aparelho, com botão de apagar (FR-018).
- [x] T014 Administração: envio e ficha, conferência, termos, pedidos, uso de espaço.
- [x] T015 Menu, landing, Sobre, "Seus dados", Desafio F12; contratos das specs 076 e 081.

## Fase 5 — Aceite

- [x] T016 Testes novos e vizinhos; `npm run build`; navegador em 320, 375, 768 e 1366 px, com os 10 temas visuais,
  teclado e console sem erros (SC-004).
- [x] T017 Versão `0.14.0-alpha.1` (nunca 0.13): `VERSION`, `package.json`, linha do tempo, `CHANGELOG`, `HISTORICO-ROADMAPS`, HANDOFF e RETOMADA; um commit
  (`feature — biblioteca pública com leitura online e filtros por tema`); levar ao `main`; build no checkout principal.
  Sem push.
- [x] T018 Com o usuário: ligar `LEITORUM_LIBRARY=on`, reiniciar o serviço e publicar o primeiro livro real.
