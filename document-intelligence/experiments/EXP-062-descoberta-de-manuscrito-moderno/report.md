# EXP-062 — Relatório: descoberta de manuscrito moderno sem transcrição

* **Concluído em:** 2026-12-11.
* **Decisão:** `coleta_encerrada`. G1 e G2 refutadas, G3 confirmada.
* **Números:** [`resultados.json`](./resultados.json) (só números, licenças e nomes de fontes).
* **Nenhuma imagem, recorte ou texto** das fontes está aqui; as 60 páginas sorteadas ficam no catálogo
  (`D:\Leitorum-DI\`), todas `APPROVED`.

## 1. Resposta

**Não há, nos canais abertos sem cadastro, manuscrito moderno em português com licença no item em quantidade
para a receita.** O limite de baixo do intervalo de 90 % soma **208 linhas úteis** (o portão pedia 6.000), de
**39 pessoas** (pedia 50), em 0,29 GB. E as 208 ainda são um teto: parte das páginas "úteis" do Commons são
brasões, placas e chaves com inscrição, não escrita à mão (a triagem não lê o conteúdo).

Pela regra de decisão, a coleta na internet acaba. O EXP-063 fica proposto só com LdoD, TraPrInq e eventuais
respostas de licença (BFL, BRESSAY, FLY), para medir o rotulador.

## 2. Primeiro passo: validações congeladas

`splits/validacao-v1.json` guarda id e SHA-256 de 1.000 linhas (BRESSAY val 500, sorteio `exp-057`; GNHK
val 500, EXP-059), sem sobreposição com as 3.980 imagens dos testes. `tests/splits/test_validacao_congelada.py`
confere o hash do manifesto (`40d99fa9…24dd02a0`, com quebras normalizadas para LF).

## 3. Levantamento por canal

| Canal | Itens 1900+ no escopo | Licença no item que conta | Situação |
| :--- | ---: | :--- | :--- |
| Internet Archive (português, termo de manuscrito no assunto ou título) | 296 | 182 `APPROVED` (146 domínio público, 19 BY-NC-SA, 7 CC0, 7 BY, 2 BY-NC, 1 BY-SA); 73 deles com páginas, 12.204 páginas | amostrado |
| Wikimedia Commons (12 árvores pt/br de manuscritos, cartas, autógrafos e diários, profundidade 3) | 259 arquivos | 250 `APPROVED` (103 domínio público, 127 BY-SA, 10 CC0, 10 BY); 9 sem licença que conte | amostrado |
| Zenodo | — | só artigos; o ESTER-Pt (CC BY 4.0) é texto impresso | fora |
| Brasiliana USP (BBM) | — | sem declaração de direitos por item; os manuscritos achados são do séc. XIX | fora |
| CE-DOHS (UEFS) | — | servidor fora do ar de novo (redireciona para um endereço que não responde) | fora |
| Europeana | — | pede chave de API | fora (regra) |

Notas:
* no Commons, as árvores portuguesas puxam muito material fora do domínio (selos e diplomas medievais de
  outras casas reais, ambigramas); o recorte por ano tira a maior parte, não tudo;
* a varredura ampla do Commons (árvores de caligrafia em geral) tem 1.966 arquivos 1900+ `APPROVED`, quase
  todos de alfabetos de exemplo (Sütterlin, Kurrent, cirílico) e outras línguas; não entra;
* no Internet Archive, 109 dos 182 itens `APPROVED` não têm páginas de imagem (só PDF ou texto).

## 4. Triagem

**Desvio 1 — regra de impresso por página.** O limite por linha da spec (percentil 99 da confiança manuscrita:
0,9991) separa só **38 %** de 300 linhas impressas sintéticas (fontes do Windows, texto do PTPD), porque o
leitor do site também fica confiante em manuscrito limpo (o percentil 99 da GNHK val é 0,9995). A regra passou
a ser por página: **página impressa quando a mediana da confiança das linhas ≥ 0,9838** (o percentil 5 das
linhas impressas). Nas validações, nenhuma das 25 páginas do BRESSAY e 4 das 60 do GNHK cairiam como impressas.
As linhas de páginas impressas não contam; nas outras, valem altura 20–200 px, proporção ≥ 3:1 e ≥ 3 letras.

**Amostra:** 30 páginas por fonte (semente `exp-062`), 58 MB no total; uma página sorteada de cada item no IA,
miniatura de 2.000 px no Commons. Lidas pelo motor (detector e leitor do site, sem modelo de língua).

| Fonte | Páginas no escopo | Impressas na amostra | Linhas detectadas por página | Úteis por página | Páginas com alguma útil | Aproveitamento | Estimativa (90 %) | Pessoas | Volume |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: | ---: |
| ia-pt-1900 | 12.204 | 27 de 30 | 49,1 | 1,4 | 2 de 30 | 2,8 % | 0 – 41.494 (média 17.086) | 2 | 9,5 GB |
| commons-pt-1900 | 250 | 5 de 30 | 20,5 | 3,0 | 10 de 30 | 14,5 % | 208 – 1.367 (média 742) | 39 | 0,29 GB |

* **Internet Archive:** quase tudo é livro e revista impressos com "manuscrito" no assunto. Só duas páginas
  têm linhas úteis; o limite de baixo é zero e a fonte não conta para o portão.
* **Commons:** 25 páginas não impressas, mas só 10 com linha útil, várias delas inscrições em objetos.
* **Pessoas:** as dos metadados (37 no IA, 119 no Commons) vezes a fração de páginas com alguma linha útil.
* **Aproveitamento**, contra a referência do EXP-046/047: BFL 65 %, FLY 40 %, LdoD 28 %; aqui, 2,8 % e 14,5 %.

## 5. Portão

| # | Critério | Medido | Resultado |
| :--- | :--- | ---: | :--- |
| G1 | Σ do limite de baixo ≥ 6.000 linhas | 208 | refutada |
| G2 | ≥ 50 pessoas nas fontes de G1 | 39 | refutada |
| G3 | ≤ 30 GB | 0,29 GB | confirmada |

**Descritivo:**
* **`PENDING_REVIEW`:** 114 itens do IA (108 BY-NC-ND, 6 BY-ND), 925 páginas; 9 arquivos do Commons. Nada
  baixado; o FLY (EXP-046) segue à parte, com ~3.200 linhas estimadas e o pedido de licença com o CLUL;
* **inglês:** não levantado, porque a pergunta era o português e o GNHK já cobre o inglês na receita.

## 6. O que fica

* `splits/validacao-v1.json` e o teste que o protege valem para os próximos experimentos.
* `harness/`: `congelar.py`, `regras.py` (licença, pessoas, linha útil, página impressa, *bootstrap*, portão),
  `limite.py`, `impresso.py`, `amostrar.py`, `triar.py`, `decide.py`; `tests/test_exp062.py` (7 testes).
* As 60 páginas `APPROVED` ficam no catálogo (fontes `exp062-ia-pt-1900` e `exp062-commons-pt-1900`); nenhuma
  amostra era `PENDING_REVIEW`, então nada foi apagado.
* As licenças com conflito (BFL), "só pesquisa" (BRESSAY) e ND (FLY) seguem sendo o único caminho para
  português moderno com volume; os três pedidos foram enviados pelo usuário em 2026-12-11.

## 7. Ressalvas

* A triagem não lê o conteúdo: conta linhas que parecem escrita à mão pela forma e pela confiança. As 208
  linhas do limite de baixo incluem inscrições que não são manuscrito; o número real é menor.
* Uma página por item no IA: livros com cartas manuscritas encartadas podem ter ficado de fora, mas a fonte
  precisaria de ~30 vezes mais páginas úteis para mudar o portão.
* Acervos de arquivos públicos brasileiros e portugueses (Arquivo Nacional, Torre do Tombo, BNP, Hemeroteca)
  não declaram licença aberta por item até onde o EXP-046 e este viram; não foram varridos um a um.
