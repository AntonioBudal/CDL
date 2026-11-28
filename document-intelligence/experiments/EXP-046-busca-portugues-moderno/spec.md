# EXP-046 — Busca de manuscrito moderno em português com licença aberta

* **Criado em:** 2026-11-28
* **Status:** `DONE` (aprovado pelo usuário em 2026-11-28: "Aprovo, executar"; [relatório](./report.md))
* **Etapa:** E3.2b da [estratégia de dados v3](../../docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)
  (busca dirigida ao domínio)
* **Tipo:** experimento de levantamento, como o EXP-043. Não treina modelo.
* **Depende de:** EXP-045 (receita BFL 75 % + GNHK 25 %), EXP-044 (alinhamento forçado de página), EXP-043
  (acesso educado e CER do leitor em amostras) · **Decide:** se existe fonte para trocar a BFL na receita, a
  testar num experimento seguinte (EXP-047) com a régua de sempre

---

## 1. Pergunta

O EXP-045 achou a receita do leitor geral: 75 % de português moderno à mão + 25 % de inglês em foto. A parte em
português hoje é só a BFL, que já está inteira no catálogo, é `EXPERIMENT_ONLY` e repete uma única carta.

**Existe na internet, de graça e sem contornar nada, manuscrito em português do século XX em diante, com
transcrição e licença que permita o produto, em volume suficiente para ocupar o lugar da BFL?**

A busca de 2026-11-23 (estratégia v3, §2) olhou os repositórios de conjuntos de HTR e não achou. Esta busca é mais
larga: olha também onde o manuscrito moderno costuma estar transcrito sem ser um "conjunto de HTR".

## 2. Onde buscar

| Canal | Exemplos | Por que |
| :--- | :--- | :--- |
| **Repositórios de dados** | Zenodo, Figshare, Mendeley Data, OSF, Harvard Dataverse, Hugging Face, GitHub, repositórios de universidades brasileiras e portuguesas | a busca de 11-23 olhou HTR; agora também "cartas", "redações", "formulários", "anotações" |
| **Artigos de HTR em português** (2010–2026) | SIBGRAPI, BRACIS, ICDAR/ICFHR, SciELO, teses | conjuntos citados e não divulgados em catálogo |
| **Corpora de linguística histórica** | projetos de cartas pessoais brasileiras e portuguesas dos séculos XIX–XX, com fac-símile e transcrição (pistas a conferir: PHPB, CE-DOHS, Post Scriptum) | é onde a letra de gente comum do século XX aparece transcrita |
| **Edições digitais de manuscritos** | espólios de autores em domínio público, com fac-símile e transcrição (pista a conferir: edições digitais de Fernando Pessoa) | domínio público na obra; licença das imagens a conferir |
| **Plataformas de transcrição colaborativa** | Wikisource em português (páginas com fac-símile), Zooniverse, FromThePage, coleções públicas do Transkribus | transcrição feita por voluntários, às vezes com licença aberta |
| **Arquivos públicos** | arquivos nacionais e estaduais, bibliotecas nacionais | só se houver transcrição publicada junto |

Ficam de fora: páginas que pedem conta, login ou CAPTCHA, acervo pago e o IEEE DataPort.

## 3. Critérios

Cada fonte achada vai para uma tabela de procedência, só com metadados. Para entrar na **lista curta**, ela
precisa de tudo isto:

1. **Língua:** português, do Brasil ou de Portugal.
2. **Época:** escrita a partir de 1900. Fontes de 1850–1899 ficam marcadas como "próximas", porque o EXP-044
   mostrou que o histórico atrapalha.
3. **Manuscrito:** à mão, não impresso nem datilografado.
4. **Transcrição publicada:** por linha, ou por página com quebras que permitam alinhamento forçado (EXP-044).
5. **Licença:** `APPROVED` pela §3 da estratégia v2 (permite um modelo gratuito e não comercial) ou, na falta,
   `EXPERIMENT_ONLY`, marcada como tal.
6. **Acesso:** download público, sem conta e sem contornar bloqueio.
7. **Volume:** estimativa de ≥ 2.000 linhas aproveitáveis, sozinha ou somada a fontes do mesmo tipo. É um quarto
   da lista de 8 mil.

Para cada fonte da lista curta, a busca mede numa **amostra** (até 20 páginas ou 200 linhas):

* linhas por página;
* para transcrição por página, o **rendimento do alinhamento forçado**: linhas aceitas ÷ linhas detectadas (BFL:
  65 %);
* o CER do leitor atual nas linhas aceitas, como no EXP-043. Ele mostra a distância até o domínio, não se a fonte
  ajuda a treinar.

## 4. Hipóteses

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | existe fonte `APPROVED` que serve | ≥ 1 fonte na lista curta com licença `APPROVED` e ≥ 2.000 linhas estimadas |
| **H2** | o manuscrito moderno está nos corpora de linguística, não nos conjuntos de HTR | a maior parte das linhas estimadas da lista curta vem de corpora de cartas ou edições, não de repositórios de HTR |
| **H3** | o alinhamento da BFL serve para transcrição por página de texto livre | rendimento ≥ 50 % na amostra de ao menos uma fonte por página |

**Regra de decisão:**

* **H1 confirmada:** propor o EXP-047, com a receita do G1 trocando a BFL pela fonte nova, ou somando as duas.
* **Só `EXPERIMENT_ONLY` ou volume menor:** listar e propor a pergunta de licença aos autores, nos moldes do
  Apêndice A da estratégia v3. Quem envia é o usuário.
* **Nada:** registrar a busca e devolver ao usuário os caminhos que dependem dele: resposta dos autores do
  BRESSAY e da BFL, ou coleta com pessoas conhecidas (Dados-13.G do roadmap v3).

## 5. Regras

* Só endereços públicos, sem conta, sem login, sem CAPTCHA e sem contornar bloqueio. User-Agent próprio, sem dado
  pessoal, com pausa entre requisições (o `common.py` do EXP-043).
* **Wikimedia (Wikisource, Commons):** a política pede contato no User-Agent, e isso continua com o usuário.
  Sem o contato, ler páginas avulsas para descobrir e estimar é permitido. A amostra automática fica para quando
  o contato estiver decidido.
* Fonte que pede conta (Kaggle, Europeana etc.) é registrada como "precisa de conta" e não é baixada. Criar a
  conta é decisão do usuário.
* Amostras em `D:\Leitorum-DI\amostras\exp-046\`, com teto de **2 GB**, fora do Git. As de fonte não aprovada são
  apagadas no fim.
* Nenhuma imagem, recorte ou transcrição das fontes vai para o Git, para relatórios ou para o chat. A tabela de
  procedência no Git só tem nome, endereço, licença, evidência e contagens.
* Fontes da lista curta entram no catálogo com a situação proposta e a evidência de licença. As linhas só entram
  no experimento seguinte.
* Nenhum treino. Nenhum dado do usuário.

## 6. Entregas

* `fontes.json`: tabela de procedência de tudo o que foi olhado, com o motivo de cada exclusão.
* `report.md`: lista curta, medidas das amostras, hipóteses e proposta para o EXP-047.
* `resultados.json`: só números.
