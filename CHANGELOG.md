# Histórico de mudanças

Todas as mudanças relevantes do Leitorum ficam registradas aqui.

O formato segue o [Keep a Changelog 1.1.0](https://keepachangelog.com/pt-BR/1.1.0/), e o projeto usa o
[Versionamento Semântico 2.0.0](https://semver.org/lang/pt-BR/) desde a F0.12.01 (spec 114). As versões
anteriores receberam o número `0.N.0` depois, na mesma feature, a partir dos roadmaps fechados.

Cada roadmap fechado é uma versão. O detalhe de cada entrega está na spec indicada em `specs/`, e a evolução dos
roadmaps em [docs/HISTORICO-ROADMAPS.md](docs/HISTORICO-ROADMAPS.md). Onde o fecho não foi registrado, a data é
a do último commit do roadmap, marcada com "(último commit)".

## [Não lançado]

### Corrigido

- Coletor da biblioteca: tradução sem tradutor na ficha da fonte deixa de passar por livre e espera conferência também quando a
  estante, a época do autor ou a língua dos outros livros dele mostram que o texto é traduzido.
- Coletor da biblioteca: livro grande ganha mais tempo de conversão, e o que não cabe na memória do computador é recusado com motivo.
  A conversão de livro grande para sozinha se a memória livre ficar curta, e falta de memória não gasta mais as tentativas do livro.

## [0.14.0-alpha.8] - 2026-12-27

Oitava entrega do roadmap 0.14 ([spec 140](specs/140-leitor-novo-no-motor/spec.md)). Sem migração.

### Adicionado

- "Sobre" ganha a seção "Leitura de manuscritos", com o crédito às bases BRESSAY, BFL e GNHK e ao PaddleOCR.

### Mudado

- Digitalizar caderno usa um leitor novo, ajustado com dados autorizados pelos autores: nas redações de teste, o erro por letra cai de
  21,1 % para 7,2 %; no inglês, de 12,5 % para 11,7 %. Em caderno pessoal o erro ainda é bem maior, e o texto continua um rascunho.
- O limiar de "Linhas para conferir" acompanha o leitor que leu a página.
- O arquivo do leitor (21 MB) não vem no repositório. Sem ele, a digitalização usa o leitor anterior; se estiver alterado, a leitura é
  recusada.

## [0.14.0-alpha.7] - 2026-12-26

Sétima entrega do roadmap 0.14 ([spec 138](specs/138-lembretes-de-anotacao/spec.md)). Migração `0044` no banco do acervo.

### Adicionado

- Lembretes de anotação no leitor da biblioteca, para quem está logado: um convite no fim de cada capítulo ou a cada 5, 10, 20 ou 30
  páginas. Vêm desligados. O convite não cobre o texto e aceita "Anotar", "Depois" e "Pular"; dá para desligar só naquele livro.
- A anotação vai para o livro e o capítulo certos dos estudos, criados na hora se faltarem: pensamento rápido, texto nas 4 seções
  ou foto do papel. "Anotar agora", em "Sumário e marcadores", vale também com os lembretes desligados.
- "Digitalizar caderno" recebe o capítulo aberto no leitor e tem um botão para voltar à leitura.
- Na página do livro dos estudos, "Ler na biblioteca" e "Ler este capítulo" abrem o leitor no ponto certo.

### Mudado

- Duas edições da biblioteca com o mesmo título e autor passam a ser livros separados nos estudos.
- "Seus dados" e "Sobre a biblioteca" dizem o que os lembretes guardam no navegador.

## [0.14.0-alpha.6] - 2026-12-23

Sexta entrega do roadmap 0.14 ([spec 137](specs/137-levar-para-estudos/spec.md)).

### Adicionado

- Quem está logado leva um livro da biblioteca para os estudos com um clique: título, subtítulo, autores, capa, categoria e, quando
  a biblioteca souber, o ano. Se o livro já estiver no acervo, o botão o abre. Ler e baixar continuam sem login.

## [0.14.0-alpha.5] - 2026-12-23

Quinta entrega do roadmap 0.14 ([spec 136](specs/136-modo-leitura/spec.md)).

### Adicionado

- Modo Texto no leitor da biblioteca: o livro se ajusta à largura da tela, sem rolar para o lado. Dá para escolher tamanho da
  letra (14 a 32), letra com ou sem serifa, espaço entre linhas, largura da coluna e fundo claro, sépia ou escuro.
- Troca entre Texto e PDF no mesmo trecho. Marcadores valem nos dois modos.
- Notas e remissões abrem no próprio livro, com um botão para voltar ao ponto de leitura.
- Na primeira vez, o livro abre em Texto no celular e em PDF no computador; depois vale a última escolha. Continua sem login,
  com tudo guardado só no navegador.
- O coletor já deixa pronto o texto de cada livro novo.

## [0.14.0-alpha.4] - 2026-12-23

Quarta entrega do roadmap 0.14 ([spec 135](specs/135-leitor-ajuste-de-pagina/spec.md)).

### Adicionado

- O leitor da biblioteca esconde as margens vazias, e o texto fica maior no celular. Página com figura ou nota na margem
  aparece inteira. Dá para desligar, e o PDF baixado não muda.
- Três modos de página: largura, página inteira e duas páginas (em telas de 900 px ou mais, com a capa sozinha e a ordem
  invertida nas línguas lidas da direita para a esquerda).
- Avanço por tela com espaço, Page Down ou um toque na parte de baixo da página; Shift+espaço, Page Up ou o alto voltam.
- Painel "Exibição", aberto pela porcentagem. As escolhas ficam só no navegador.

## [0.14.0-alpha.3] - 2026-12-23

Terceira entrega do roadmap 0.14 ([spec 134](specs/134-capas-classicas/spec.md)).

### Adicionado

- Cada livro da biblioteca ganha uma capa clássica desenhada com os dados dele: a área define o ornamento e a cor do tecido;
  o ano, o autor, a língua e o tamanho definem as variações. A capa aparece nas listas, na página do livro e na administração.
- Os PDFs montados pelo coletor passam a abrir com a mesma capa do site, com título e autor ainda pesquisáveis.
- Fonte EB Garamond (licença OFL) guardada no projeto.

### Corrigido

- A busca da biblioteca encontra livros em outras línguas pelo título em português: "Dom Quixote" acha *Don Quijote*. Vale
  para os 1.680 livros da lista `library_titles_pt.json`, feita com dados livres (CC0) do Wikidata.

## [0.14.0-alpha.2] - 2026-12-23

Segunda entrega do roadmap 0.14 ([spec 131](specs/131-coletor-gutenberg/spec.md)).

### Adicionado

- Coletor de livros do Project Gutenberg: escolhe pela meta semanal e pelo peso de cada língua, baixa do espelho oficial
  com pausa entre pedidos, confere os direitos e monta um PDF próprio com capa, sumário e página de crédito.
- Seção "Coletor" na administração da biblioteca: andamento, metas, simulação da semana, livros em conferência com o PDF à
  mão e fila de assuntos sem correspondência.
- `scripts/agendar-coletor.ps1` cria, mostra e remove a tarefa do Windows. Coleta e publicação automática vêm desligadas.

### Alterado

- `httpx` passa a constar nas dependências de produção: já era usado para capas e ISBN, mas só estava nas de
  desenvolvimento.
- A página "Sobre a biblioteca" explica o coletor.

## [0.14.0-alpha.1] - 2026-12-23

Abre o roadmap 0.14, "Biblioteca aberta". A numeração pula o 0.13, por decisão do usuário
([spec 130](specs/130-biblioteca-publica/spec.md)).

### Adicionado

- Biblioteca pública, desligada por padrão (`LEITORUM_LIBRARY=on` liga): catálogo de livros livres para ler online ou
  baixar em PDF, sem login. Busca com sinônimos, páginas de tema, categoria e livro, e filtros combináveis por área,
  tema, época, lugar, gênero, língua e autor.
- Leitor de PDF no site (`pdfjs-dist`), com sumário, zoom, tela cheia, marcadores e retomada da página. O progresso
  fica só no navegador.
- Regra de direitos: só é publicado livro com licença aberta ou com todas as pessoas mortas há mais de 70 anos; o resto
  vai para conferência do administrador.
- Administração da biblioteca: fichas, envio de PDF, vocabulário com sinônimos, pedidos de remoção e espaço em disco.
- Catálogo em banco próprio (`catalogo.db`), com migrações e cópia semanal separadas do acervo dos usuários.

## [0.12.1] - 2026-12-14

Atualizações depois do fecho do 0.12: o terceiro número sobe para entregas fora de um roadmap
([spec 129](specs/129-evolucao-da-leitura-nas-versoes/spec.md)).

### Adicionado

- Modelo de língua na digitalização: busca em feixe com modelos de caracteres em português e em inglês, feitos só
  com texto em domínio público. Os erros caem de 29,3 % para 21,1 % no BRESSAY
  ([spec 124](specs/124-modelo-de-lingua-no-motor/spec.md)).
- Na tela "Evolução das versões", as atualizações depois do fecho de cada roadmap e a linha do tempo da leitura de
  manuscritos, de Leitura 0.1 a 0.9, com o que foi feito e o que está planejado
  ([spec 129](specs/129-evolucao-da-leitura-nas-versoes/spec.md)).

### Alterado

- Documentação reorganizada: README, CHANGELOG e CONTRIBUTING na raiz, cópias duplicadas removidas, documentos
  históricos em `docs/arquivo/` e a pasta `.agents/` fora do Git
  ([spec 125](specs/125-organizacao-da-documentacao/spec.md)).
- Histórico do Git reescrito sem a linha `Co-Authored-By` de IA nos 248 commits que a tinham. Árvores, autores e
  datas não mudaram; os hashes de 303 commits mudaram e estão no
  [mapa](docs/contexto/MAPA-DE-HASHES-2026-12-11.md) ([spec 126](specs/126-reescrita-do-historico-sem-coautoria/spec.md)).
- Mensagens de commit padronizadas no formato atual (128 renomeadas) e 15 micro-commits unidos ao anterior, de 332
  para 317 commits, sem mudar nenhum arquivo; hook `.githooks/commit-msg` para os próximos commits
  ([spec 127](specs/127-padronizar-historico-de-commits/spec.md), [ADR-004](docs/adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)).
- *Tags* anotadas `v0.1.0` a `v0.12.0` no commit de fecho de cada versão (0.5 a 0.9 aproximadas) e notas em
  `docs/releases/`, para as *Releases* do GitHub ([spec 128](specs/128-tags-e-releases-das-versoes/spec.md)).

## [0.12.0] - 2026-11-16

Comunidade, ecossistema e versões (antigo "Roadmap 1.0"). Roadmap:
[ROADMAP-0.12](docs/contexto/ROADMAP-0.12.md).

### Adicionado

- Versão no rodapé e tela escondida "Evolução das versões" ([spec 114](specs/114-versao-evolucao/spec.md)).
- Estudos publicados na web, em `/compartilhado/:id`, indexáveis ([spec 115](specs/115-estudos-publicados/spec.md)).
- Importadores do Readwise, Goodreads, StoryGraph, Omnivore e BookWyrm ([spec 116](specs/116-importadores/spec.md)).
- Feeds RSS, Atom e JSON ([spec 117](specs/117-feeds/spec.md)).
- Exportação do livro em JSON Canvas ([spec 118](specs/118-exportar-json-canvas/spec.md)).
- Oclusão de imagem para revisão ([spec 119](specs/119-oclusao-de-imagem/spec.md)).
- Círculos de leitura com trava anti-spoiler ([spec 120](specs/120-circulos-de-leitura/spec.md)).
- Seletor de idioma, só a fundação ([spec 122](specs/122-seletor-de-idioma/spec.md)).

### Alterado

- Nomes mais simples nas telas ([spec 121](specs/121-simplificacao-de-nomes/spec.md)).
- Pequenas melhorias de usabilidade ([spec 123](specs/123-melhorias-de-usabilidade/spec.md)).

## [0.11.0] - 2026-11-14

Motores de estudo.

### Adicionado

- Estados de leitura do livro: Quero ler, Lendo, Lido e Abandonado, com datas
  ([spec 103](specs/103-estados-leitura-livro/spec.md)).
- Bandeja de triagem por capítulo ([spec 104](specs/104-bandeja-triagem-capitulo/spec.md)).
- Importação de destaques do Kindle e do Kobo ([spec 105](specs/105-importar-kindle-kobo/spec.md)).
- ISBN sob demanda, editora e local ([spec 106](specs/106-isbn-sob-demanda/spec.md)).
- Referências em ABNT, APA, BibTeX e CSL-JSON, em três escopos ([spec 107](specs/107-referencias-tres-escopos/spec.md)).
- Léxico de conceitos e menções a conceitos ([spec 108](specs/108-lexico-conceitos/spec.md)).
- Validador de paráfrase ([spec 109](specs/109-validador-parafrase/spec.md)).
- Revisão com peso de dificuldade, cartões de conceito e Memória do Dia ([spec 110](specs/110-evolucao-revisao/spec.md)).
- Receptor do Readest e do JSON do KOReader ([spec 111](specs/111-receptor-koreader-readest/spec.md)).
- Recorte e giro da foto na digitalização ([spec 112](specs/112-recorte-foto-digitalizacao/spec.md)).
- Cadernos de síntese com transclusão ([spec 113](specs/113-cadernos-sintese/spec.md)).

## [0.10.0] - 2026-11-07

Redesenho, segurança e ergonomia.

### Adicionado

- Painel de Sistema com commit, revisão do banco, integridade e backups
  ([spec 095](specs/095-painel-sistema-soberania/spec.md)).
- Revisão por baldes de dificuldade, sessões de 5, 10 ou 15 itens e gaveta de contexto
  ([spec 096](specs/096-revisao-baldes-sessao/spec.md)).
- Cópia de destaques em ABNT e citação literal separada do texto do leitor
  ([spec 098](specs/098-destaques-abnt-tipografia/spec.md)).
- Dados da obra na importação e prévia da referência ([spec 099](specs/099-importar-metadados-referencias/spec.md)).
- Leituras e estudos em comum no perfil de amigos ([spec 100](specs/100-amigos-em-comum/spec.md)).
- Página inicial com o Desafio F12 e o custo com fontes ([spec 101](specs/101-landing-confianca-f12/spec.md)).

### Alterado

- Cabeçalho mais leve e variante neutra de botão ([spec 092](specs/092-header-leve-botao-neutro/spec.md)).

### Corrigido

- Capa, contraste e gerenciamento de capítulos ([spec 094](specs/094-correcoes-capa-capitulos/spec.md)).
- Seis correções reservadas do lote ([spec 102](specs/102-correcoes-reservadas-010/spec.md)).
- Suíte do backend isolada do banco ativo ([spec 097](specs/097-isolamento-banco-testes/spec.md)).

### Segurança

- Política de conteúdo (CSP), conferência de origem, `noindex`, `security.txt` e `secure_delete`
  ([spec 093](specs/093-endurecimento-seguranca/spec.md)).

## [0.9.0] - 2026-10-24 (último commit)

Revisão geral de interface e estabilização. Roadmap: [ROADMAP-0.9](docs/contexto/ROADMAP-0.9.md). A F05
(acessibilidade e cores) consta como não iniciada no roadmap; se as correções de contraste de 2026-10-29 a
cumpriram está **a confirmar com o usuário**.

### Alterado

- Navegação global e estrutura que se adapta ao celular
  ([spec 082](specs/082-navegacao-global-shell-responsivo/spec.md)).
- Página do livro mais leve no celular ([spec 083](specs/083-ergonomia-mobile-pagina-livro/spec.md)).
- Leitor de estudos mais seguro e refinado ([spec 084](specs/084-seguranca-leitor-refinamento-estudos/spec.md)).

### Corrigido

- Correções estruturais nas visualizações do acervo
  ([spec 085](specs/085-correcoes-estruturais-visualizacoes-acervo/spec.md)).
- Contraste de todos os temas (2026-10-29, correções sem spec própria).

### Adicionado — features avulsas, fora do roadmap (2026-10-27 e 28)

- Digitalizar caderno como estudo, com o motor de leitura local ([spec 086](specs/086-digitalizar-caderno-estudo/spec.md)).
- Autorização antes de gerar backup ([spec 087](specs/087-backup-autorizacao-antes-da-geracao/spec.md)).
- Trava de memória da digitalização ([spec 088](specs/088-memoria-digitalizacao/spec.md)).
- Organizar o texto digitalizado nas 4 seções ([spec 089](specs/089-organizar-quatro-secoes/spec.md)).
- Armazenamento no HD, cofre de imagens criptografadas e cotas
  ([spec 090](specs/090-armazenamento-hd-cofre-cotas/spec.md)).
- Organizador v2 e registro do feedback ([spec 091](specs/091-organizer-v2-feedback/spec.md)).

## [0.8.0] - 2026-10-12 (último commit)

Curadoria editorial de cada área. Specs 065 a 081 (o mapeamento exato das specs às features está a confirmar).
Roadmap: [ROADMAP-0.8](docs/contexto/ROADMAP-0.8.md).

### Adicionado

- Biblioteca ativa e novo cabeçalho global.
- Destaques como margens vivas e Central de Revisão redesenhada.
- Mesa de Triagem, Ateliê de Fichamento e Lixeira com salvaguardas.
- Página inicial pública para quem ainda não tem conta.
- Estratégia responsiva, navegação móvel e visualizações no celular.

## [0.7.0] - 2026-10-09 (último commit)

A experiência de estudos. Specs 050 a 064. Roadmap: [ROADMAP-0.7](docs/contexto/ROADMAP-0.7.md).

### Adicionado

- Visões em grade, lista, árvore, mapa e quadro livre redesenhadas.
- Central de revisão com perguntas e lacunas.
- Biblioteca de destaques e menções entre estudos.
- Caixa de entrada de capturas e sessões de estudo.
- Modelos de estudo prontos.

## [0.6.0] - 2026-10-03 (último commit)

Leitura ativa e presença pública. Specs 040 a 049. Roadmap: [ROADMAP-0.6](docs/contexto/ROADMAP-0.6.md).

### Adicionado

- Importação inteligente de fichamentos.
- Seleção de texto com ações e leitura ativa.
- Histórico automático das versões de cada estudo.
- Página de apoio e presença pública com SEO.

### Segurança

- Segurança da aplicação, dos dados e da autenticação.

## [0.5.0] - 2026-09-26 (último commit)

Multiusuário e social. Specs 028 a 039. Roadmap: [ROADMAP-0.5](docs/contexto/ROADMAP-0.5.md). Primeiro roadmap
com 1 commit por feature.

### Adicionado

- Várias contas na mesma instalação, com login próprio ou pelo Google.
- Sincronização entre aparelhos.
- Perfil, amizades e compartilhamento com permissões.
- Administração, notificações e ciclo de vida da conta.

### Alterado

- Identidade visual e nome: Caderno de Leitura passa a ser Leitorum.

## [0.4.0] - 2026-09-19

Navegação espacial e relações. Specs 017 a 026 (a 027 está a confirmar). Roadmap: [ROADMAP-0.4](docs/contexto/ROADMAP-0.4.md).

### Adicionado

- Várias formas de ver o acervo e quadro de estudos.
- Relações entre estudos e agrupamento visual.
- Painel 2.0 e busca global.
- Sistema visual profissional e movimento.

## [0.3.0] - 2026-09-19

Gestão, visualização e produtividade. Specs 001 a 016. Roadmap: [ROADMAP-0.3](docs/contexto/ROADMAP-0.3.md).

### Adicionado

- Edição completa, lixeira e capas.
- Busca, ordenação e categorias.
- Painel com calendário e linha do tempo.
- Exportação em Markdown e backups confiáveis.

## [0.2.0] - 2026-09-15

Acesso em rede e aparência.

### Adicionado

- Uso pelo celular na rede de casa, com QR Code.
- Personalização da aparência.

## [0.1.0] - 2026-09-10

Base inicial ([LEIA-ME-0.1](caderno-leitura-0.1/LEIA-ME-0.1.md)).

### Adicionado

- Livros, capítulos e estudos no próprio computador.
- Leitura em quatro partes: resumo, explicação, conceitos e referências.
