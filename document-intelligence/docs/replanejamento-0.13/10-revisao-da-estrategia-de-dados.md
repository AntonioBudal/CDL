# Revisão da estratégia de dados — v3 (depois do EXP-031P)

**Data:** 2026-11-23 · **Status:** `APROVADO v3` pelo usuário em 2026-11-23 · **Revisa:** a
[estratégia de dados v2](./09-estrategia-de-aquisicao-de-dados.md), §8 (plano E1–E6) · **Motivo:** o
[EXP-031P](../../experiments/EXP-031P-quais-fontes-ajudam/report.md) suspendeu a E4.

> **EXP-044 (2026-11-24):** a BFL é a primeira fonte da internet que ensina o domínio (BRESSAY 29,9 % → 23,0 %,
> acentos 76 % → 32 %), mas piora o GNHK em 5,4 pontos; a E4' não é disparada. Próximo passo proposto: misturar a
> BFL com inglês e foto para proteger o GNHK ([report](../../experiments/EXP-044-portugues-perto-do-dominio/report.md), §6).
>
> **EXP-045 (2026-11-25):** BFL 6 mil + GNHK de treino 2 mil (75/25) passa na regra: BRESSAY 23,3 %, GNHK 15,0 %
> (= leitor sem treino). Vira a receita de dados do leitor geral, ainda `EXPERIMENT_ONLY` por causa da BFL. Taxa
> menor sem inglês não basta (GNHK 18,3 %). Escalar pede outra fonte de português moderno à mão ([report](../../experiments/EXP-045-bfl-sem-perder-o-ingles/report.md)).
>
> **EXP-046 (2026-11-28):** busca larga, em 12 fontes, não acha substituta para a BFL. FLY (cartas 1900–1974, 572
> pessoas no projeto) rende ~3.200 linhas, mas a licença CC BY-NC-ND a deixa em `PENDING_REVIEW`; a pergunta ao
> CLUL fica com o usuário. LdoD (Pessoa, CC BY-NC → `APPROVED`) rende ~3.200 linhas, mas é uma pessoa só.
> PorTEXTO entra como régua nova. O manuscrito moderno está em corpora de linguística, não em conjuntos de HTR
> ([report](../../experiments/EXP-046-busca-portugues-moderno/report.md)).
>
> **EXP-047 (2026-11-29):** o LdoD não entra na receita. Rende só 1.165 linhas; trocar parte da BFL por ele custa
> 2,8 pontos no BRESSAY (L1 26,1 %, média de duas sementes) e a receita só `APPROVED` (LdoD + GNHK) piora o leitor
> (33,7 %, contra 29,9 % sem treino). Uma mão só não substitui muitas; a decisão de dados volta ao usuário
> ([report](../../experiments/EXP-047-ldod-na-receita/report.md)).
>
> **EXP-048 (2026-11-29):** a lista do G1 com metade da taxa (2,5e-5) melhora tudo na média de duas sementes:
> BRESSAY 24,2 → 23,2 %, acentos 37,3 → 32,6 %, GNHK 15,2 → 14,5 %; o autor quase não muda. A receita do leitor
> geral passa a usar a taxa 2,5e-5 ([report](../../experiments/EXP-048-g1-taxa-menor/report.md)).
>
> **EXP-049 (2026-11-30):** treinar 2, 3 ou 4 vezes mais com a receita não ajuda: BRESSAY 23,2 % (392 passos)
> → 23,3 / 24,2 / 23,9 %, acentos pioram depois de 784 passos; GNHK se mantém (14,1 %). A receita fica com 392
> passos; o gargalo é a lista, não o treino ([report](../../experiments/EXP-049-treino-longo-taxa-nova/report.md)).
>
> **EXP-050 (2026-12-02):** reduzir as páginas do BRESSAY e as fotos do GNHK a 512 px piora a receita só 4,4 e
> 2,0 pontos, com linhas menores que as do autor; a distância de 34,6 pontos do autor não vem do tamanho. A medida
> do autor segue valendo como medida da letra ([report](../../experiments/EXP-050-medida-em-512-px/report.md)).
>
> **EXP-051 (2026-12-02):** nenhum tipo de palavra explica o autor (palavras curtas 4,1 pontos, números e
> símbolos 2,1); o erro está na palavra comum (62,0 % contra 26,3 % no BRESSAY) e mais da metade é texto omitido,
> concentrado em 20 linhas densas ([report](../../experiments/EXP-051-erro-por-tipo-de-palavra/report.md)).
>
> **EXP-052 (2026-12-05):** recortar as linhas do autor pelo polígono endireitado, em vez do retângulo reto,
> baixa a receita de 57,8 % para 51,3 % (densas 72,1 → 61,1 %); a medida do autor passa a usar esse recorte e a
> distância ao BRESSAY cai para 28,1 pontos ([report](../../experiments/EXP-052-recorte-das-linhas-do-autor/report.md)).
>
> **EXP-053 (2026-12-05):** folga acima e abaixo do polígono não ajuda (melhor caso −0,9 ponto; linhas densas
> pioram); a medida do autor fica no recorte A2 e a distância restante é da letra
> ([report](../../experiments/EXP-053-folga-no-poligono/report.md)).
>
> **EXP-055 (2026-12-05):** os caminhos que dependem de terceiros se esgotaram (e-mails sem resposta, coleta
> descartada). O gerador Emuru (MIT) desenha português legível quando para sozinho (CER mediano do C0 15,0 %),
> mas 27,5 % das linhas do piloto saem ilegíveis (limite 20 %): encerrado no piloto, sem treino
> ([report](../../experiments/EXP-055-linhas-geradas-pelo-emuru/report.md)).
>
> **EXP-056 (2026-12-07):** com estilos longos, teto pelo texto e nova tentativa, o Emuru passa no piloto (16,3 %
> de linhas ilegíveis) e só 2,3 % das 6.000 frases ficam sem parada. Na receita R1, as linhas do Emuru dão 28,7 %
> no BRESSAY (fontes: 32,6 %; sem treino: 29,9 %; português real: 23,2 %): H2 refutada, **o caminho gerador
> fecha** ([report](../../experiments/EXP-056-emuru-com-parada/report.md)).
>
> **EXP-054 (2026-12-08):** rotular imagens de manuscrito da internet com um professor local também não serve: o
> Qwen3-VL-4B erra 87,6 % na letra do autor (R1: 51,3 %), escrevendo texto a mais, e leva 23,7 s por linha
> (limite 15 s). Ele lê melhor que a receita o BRESSAY (19,7 % contra 22,7 %), mas rótulos dele seriam ruins
> justamente na letra difícil ([report](../../experiments/EXP-054-vlm-local-nas-linhas/report.md)).
>
> **EXP-057 (2026-12-08):** texto puro também é dado. Um modelo de língua de caracteres treinado com 5 milhões
> de caracteres da Wikipédia leva o R1 de 23,2 % a 15,4 % no BRESSAY e de 51,3 % a 46,5 % no autor, só na
> decodificação ([report](../../experiments/EXP-057-modelo-de-lingua-na-decodificacao/report.md)).
>
> **EXP-058 (2026-12-09):** o mesmo vale para o inglês: 5 milhões de caracteres da Wikipédia em inglês e a
> escolha por linha entre os dois modelos levam o GNHK de 14,6 % a 12,3 % sem perder o português
> ([report](../../experiments/EXP-058-modelo-de-lingua-bilingue/report.md)).
>
> **EXP-059 (2026-12-10):** o texto pode ser só de domínio público. No Wikisource, a licença está nas
> predefinições (291 das 614 páginas do L1; 517 páginas em inglês), e com esse texto o leitor do site, sem
> treino, vai de 29,3 % a 21,1 % no BRESSAY e de 15,1 % a 12,5 % no GNHK
> ([report](../../experiments/EXP-059-modelo-de-lingua-no-leitor-do-site/report.md)).
>
> **Licenças (2026-12-12):** os autores da BFL e do BRESSAY responderam sim à pergunta do §3. As duas fontes
> passaram a `APPROVED` no catálogo, com os e-mails como evidência no D: (fora do Git); o FLY segue sem
> resposta ([respostas](./mensagens-de-licenca.md)).

> **Aviso.** Análise técnica com fontes, não parecer jurídico. Onde a licença é incerta, o texto diz.

---

## 0. Por que revisar

O EXP-031P treinou o leitor com 8 mil linhas de cada grupo de fontes abertas e mediu em pessoas que ele nunca viu.

| Treino (mesmo orçamento) | BRESSAY teste |
| :--- | ---: |
| nenhum | 29,9 % |
| latino moderno (francês, norueguês) | 28,9–30,3 % |
| histórico (latim, francês antigo) | 46,9 % |
| sintético em português | 38,1 % |
| **redações em português (BRESSAY treino, EXP-014)** | **13,6 %** |

**O domínio pesa mais que o volume.** Coletar em escala fontes de outra língua e outra época não ajuda; o que
ajuda é manuscrito moderno em português. A v2 previa isso como risco (§11: "fonte histórica/inglesa não ajudar")
e a regra da spec mandou rever.

## 1. O que fica e o que muda

**Fica, sem mudança:** as decisões do usuário de 2026-11-20 (não comercial, só internet, custo zero, 100 GB no
D:, nunca contornar bloqueio), as cinco situações do catálogo, a rastreabilidade por ciclo, o catálogo de
procedência (F-DI-13.03) e a régua do EXP-031P.

**Muda:**

1. **Sai a E4 como estava** (conectores completos para Teklia e HTR-United). As 16 mil linhas já coletadas ficam
   no catálogo (0,8 GB) como dado de mistura, para proteger o inglês e a foto (§4.3).
2. **Entra uma busca dirigida ao domínio:** português, manuscrito, de preferência moderno. Cada fonte nova passa
   pela mesma régua antes de qualquer escala.
3. **Volta a pergunta aos autores, só onde a licença conflita** (§3). A decisão 6 da v2 dispensa autorização
   individual quando a licença pública **já permite**; quando os sinais da própria fonte se contradizem, perguntar
   é o caminho limpo e gratuito.

## 2. Fontes em português encontradas (2026-11-23)

| Fonte | O que é | Transcrição | Licença (evidência) | Situação proposta |
| :--- | :--- | :--- | :--- | :--- |
| **BRESSAY** | redações de estudantes brasileiros; 1.000 páginas, 1.000 pessoas, ~30 mil linhas | por linha | **três sinais**: CC BY 4.0 no Zenodo; README do arquivo: "non-commercial research and teaching purposes only"; página do TC-11 citada como CC BY-NC-SA 3.0 (fora do ar nesta consulta) | `EXPERIMENT_ONLY` (como hoje) + **pergunta aos autores** |
| **BFL** (Brazilian Forensic Letter, UFPR, 2008) | 315 pessoas × 3 cópias de **uma mesma carta de 131 palavras**; 945 páginas A4, cinza, 300 dpi | **nenhuma**, mas o texto da carta é fixo e conhecido | página da UFPR: selo CC BY 4.0 **e** a frase "may be used for non-commercial research" | `EXPERIMENT_ONLY` + **pergunta aos autores** |
| LHTR.br (UFF, 2023) | a BFL segmentada em linhas (16.744), com ~200 linhas anotadas por símbolo | ~200 linhas | não encontrada no artigo (OSF) | `PENDING_REVIEW`; pouco útil (a BFL de origem rende mais) |
| **TraPrInq** (Inquisição portuguesa) | 6.417 páginas manuscritas em português, séc. XVI–XIX, 6,7 GB | por linha (PAGE, Transkribus) | **CC BY 4.0** no Zenodo, acesso aberto | `APPROVED` |
| Modelo TraPrInq (Kraken) | leitor treinado nessas páginas (93 % de acerto de caractere no domínio dele) | — | CC BY 4.0 | `APPROVED`, como possível professor ou ponto de partida (a medir) |

**Não achado:** um conjunto de manuscrito moderno em português **ou espanhol** com licença aberta e sem
restrição de pesquisa. O espanhol moderno aberto só aparece em caracteres e palavras soltas (CC BY-NC) ou em
acervos históricos.

**Sobre a BFL.** Ela não tem transcrição por linha, mas todos copiaram o mesmo texto. Transcrevemos a carta uma
vez, a partir da imagem de exemplo pública. Depois, o detector de linhas do produto separa as linhas e um
alinhamento forçado pelo leitor distribui o texto conhecido entre elas, descartando as de baixa confiança.
Isso rende até ~12–16 mil linhas de 315 pessoas modernas. **Limite:** o vocabulário é de 131 palavras. Por isso
ela entra como parte da mistura, nunca sozinha, e nunca é usada para medir.

## 3. Pergunta aos autores (decisão do usuário)

Duas mensagens curtas, uma para o grupo do BRESSAY e uma para o da BFL, pedindo **uma frase de esclarecimento**:
"o uso para treinar um modelo distribuído de graça, num aplicativo local, aberto e sem nenhum fim comercial, é
permitido?". O rascunho está no Apêndice A.

* **Quem envia:** o usuário, do próprio e-mail. O agente não envia mensagens.
* **Custo:** zero. **Risco:** nenhum para o projeto; sem resposta, nada muda.
* **Se a resposta for sim:** a fonte passa a `APPROVED` com a resposta guardada como evidência no catálogo. O
  BRESSAY sozinho já mostrou 16 pontos de ganho (EXP-014).
* **Se for não ou não houver resposta:** fica `EXPERIMENT_ONLY`. Serve como régua e para descobrir o que
  funciona, nunca para um modelo do produto.
* **Resultado (2026-12-12): sim, dos dois grupos.** BFL e BRESSAY passaram a `APPROVED` no catálogo (fonte
  `upe-bressay` criada, ainda sem itens), com os e-mails como evidência no D: (fora do Git). Condições: uso não
  comercial no Leitorum, sem redistribuir imagens e transcrições, citação na documentação e na tela "Sobre";
  o grupo do BRESSAY pediu para saber quando o aplicativo e os pesos saírem, com as taxas obtidas no BRESSAY.

## 4. Plano revisado (substitui E3–E5 da v2)

| Etapa | O quê | Entrega | Situação dos dados |
| :---: | :--- | :--- | :--- |
| **E3** ✅ | EXP-031P: quais fontes abertas ajudam | nenhuma; E4 suspensa | — |
| **E3.1** ✅ | **EXP-044 — português perto do domínio**, mesma régua e mesmo orçamento do EXP-031P (§4.1) ([report](../../experiments/EXP-044-portugues-perto-do-dominio/report.md): a BFL leva o BRESSAY de 29,9 % a 23,0 %, mas piora o GNHK em 5,4; TraPrInq e treino longo não ajudam) | relatório; decisão de escala | TraPrInq `APPROVED`; BFL `EXPERIMENT_ONLY` |
| **E3.1b** ✅ | **EXP-045 — BFL sem perder o inglês** ([report](../../experiments/EXP-045-bfl-sem-perder-o-ingles/report.md): BFL 75 % + GNHK treino 25 % dá BRESSAY 23,3 % e GNHK 15,0 %; passa na regra) | receita de dados do leitor geral | BFL `EXPERIMENT_ONLY`; GNHK `APPROVED` |
| **E3.2b** ✅ | **EXP-046 — busca de manuscrito moderno** ([report](../../experiments/EXP-046-busca-portugues-moderno/report.md): FLY `PENDING_REVIEW` por ND, LdoD `APPROVED` mas uma pessoa só; nenhuma substituta da BFL) | fontes no catálogo; pergunta ao CLUL | — |
| **E3.2c** ✅ | **EXP-047 — LdoD na receita** ([report](../../experiments/EXP-047-ldod-na-receita/report.md): 1.165 linhas; BFL + LdoD 26,1 %, LdoD + GNHK 33,7 %; H1–H3 refutadas) | LdoD fora da receita; decisão de dados com o usuário | LdoD `APPROVED`, fora do treino |
| **E3.1c** ✅ | **EXP-048 — G1 com taxa menor** ([report](../../experiments/EXP-048-g1-taxa-menor/report.md): taxa 2,5e-5 dá BRESSAY 23,2 %, acentos 32,6 %, GNHK 14,5 %, média de duas sementes) | receita: lista G1, taxa 2,5e-5 | BFL `EXPERIMENT_ONLY`; GNHK `APPROVED` |
| **E3.1d** ✅ | **EXP-049 — treino mais longo com a taxa nova** ([report](../../experiments/EXP-049-treino-longo-taxa-nova/report.md): 784, 1.176 e 1.568 passos dão BRESSAY 23,3 / 24,2 / 23,9 % contra 23,2 %; GNHK 14,1 %; H1 e H3 refutadas) | receita mantida com 392 passos | BFL `EXPERIMENT_ONLY`; GNHK `APPROVED` |
| **E3.1e** ✅ | **EXP-050 — medida em 512 px** ([report](../../experiments/EXP-050-medida-em-512-px/report.md): BRESSAY +4,4 e GNHK +2,0 pontos a 512 px com a receita; H1–H3 refutadas) | medida do autor mantida, lida como medida da letra | — |
| **E3.1f** ✅ | **EXP-051 — erro do autor por tipo de palavra** ([report](../../experiments/EXP-051-erro-por-tipo-de-palavra/report.md): curtas 4,1 e números/símbolos 2,1 pontos; palavra comum 62,0 % contra 26,3 %; H4 confirmada, H1–H3 refutadas) | nenhum atalho por tipo de palavra; caixas densas a conferir | — |
| **E3.1g** ✅ | **EXP-052 — recorte das linhas do autor** ([report](../../experiments/EXP-052-recorte-das-linhas-do-autor/report.md): polígono endireitado dá R1 51,3 % contra 57,8 % no retângulo reto; densas −11,0 pontos; H1 e H2 confirmadas, H3 refutada) | medida do autor passa ao recorte A2 | — |
| **E3.1h** ✅ | **EXP-053 — folga no polígono** ([report](../../experiments/EXP-053-folga-no-poligono/report.md): 15 % dá −0,9 ponto, 30 e 50 % pioram; densas não melhoram; H1–H3 refutadas) | medida do autor fica no A2 sem folga | — |
| **E3.1i** ✅ | **EXP-055 — linhas geradas pelo Emuru** ([report](../../experiments/EXP-055-linhas-geradas-pelo-emuru/report.md): piloto com 27,5 % de linhas ilegíveis, limite 20 %; quando para, CER 15,0 %; sem treino) | gerador como fonte `APPROVED`: parada a corrigir (feito no E3.1j) | — |
| **E3.1j** ✅ | **EXP-056 — Emuru com a parada corrigida** ([report](../../experiments/EXP-056-emuru-com-parada/report.md): piloto passa, 2,3 % sem parada; E1 28,7 % contra F1 32,6 % no BRESSAY, média de duas sementes) | H1 confirmada, H2 e H3 refutadas: o sintético não substitui o português real; caminho gerador fechado | — |
| **E3.1k** ✅ | **EXP-054 — VLM local nas linhas** ([report](../../experiments/EXP-054-vlm-local-nas-linhas/report.md): Qwen3-VL-4B 87,6 % no autor contra 51,3 % do R1; BRESSAY 19,7 % contra 22,7 %; 23,7 s por linha, pico 4,08 GB) | H1 e H3 refutadas, H2 confirmada: sem professor local para rotular imagens sem transcrição | — |
| **E3.1l** ✅ | **EXP-057 — modelo de língua na decodificação** ([report](../../experiments/EXP-057-modelo-de-lingua-na-decodificacao/report.md): R1 + feixe + n-gramas de caracteres da Wikipédia; BRESSAY 23,2 % → 15,4 %, autor 51,3 % → 46,5 %, GNHK 14,6 % → 15,9 %) | H1 e H2 confirmadas, H3 refutada: entra na receita só para português | — |
| **E3.1m** ✅ | **EXP-058 — modelo de língua que não estraga o inglês** ([report](../../experiments/EXP-058-modelo-de-lingua-bilingue/report.md): escolha por linha entre o modelo português e um inglês; BRESSAY 15,4 %, GNHK 14,6 % → 12,3 %, autor 46,7 %; o misto passa, mas dilui os acentos) | H1–H3 confirmadas para os dois candidatos: receita única com a escolha por linha | — |
| **E3.1n** ✅ | **EXP-059 — modelo de língua em domínio público sobre o leitor do site** ([report](../../experiments/EXP-059-modelo-de-lingua-no-leitor-do-site/report.md): PTPD + ENPD do Wikisource, sem poda; BRESSAY 29,3 % → 21,1 %, GNHK 15,1 % → 12,5 %, autor 57,3 % → 53,4 %; 289 MB, 1,64 s por página) | H1–H3 confirmadas: vai ao site por spec própria do Leitorum | — |
| **E3.1o** ✅ | **EXP-060 — mais português em domínio público para o modelo de língua do site** ([report](../../experiments/EXP-060-mais-portugues-em-dominio-publico/report.md): PTPD2 com 7,1 M de caracteres e β até 5; o candidato em 300 MB dá BRESSAY 21,3 % contra 21,1 % do motor, GNHK 11,6 %, autor 52,0 %, com 97 MB a menos) | H1 refutada: o motor fica com a feature 124 | — |
| **E3.1p** ✅ | **EXP-061 — leitor só `APPROVED` (E1 do EXP-056) com o modelo de língua do site** ([report](../../experiments/EXP-061-leitor-approved-com-modelo-de-lingua/report.md): BRESSAY 20,6 % contra 21,1 % do motor, GNHK 11,5 %, autor 51,2 %; os ganhos se sobrepõem) | H1 refutada (−0,49 de −1,0): o motor fica com a feature 124 | — |
| **E3.1q** ✅ | **EXP-062 — descoberta de manuscrito moderno sem transcrição** ([report](../../experiments/EXP-062-descoberta-de-manuscrito-moderno/report.md): Internet Archive e Commons com licença no item; 60 páginas triadas pelo motor; limite de baixo de 208 linhas úteis, 39 pessoas, 0,29 GB) | G1 e G2 refutadas: coleta na internet encerrada; EXP-063 só com LdoD, TraPrInq e respostas de licença | — |
| **E3.1r** ✅ | **EXP-063 — pré-rotulagem local e protótipo do rotulador** ([report](../../experiments/EXP-063-pre-rotulagem-e-rotulador/report.md): ritmo pelo modelo de tempo na 1ª metade da fila do LdoD: P0 152, P1 186, P2 182 linhas por hora; modelo de língua +22 % no LdoD e +35 % no BRESSAY val) | H1 refutada (portão 300), H2 confirmada, H3 não medida: o rotulador fica no protótipo | LdoD e TraPrInq `APPROVED` |
| **E3.1s** ✅ | **EXP-064 — leitor do produto com a BFL e o BRESSAY** ([report](../../experiments/EXP-064-leitor-do-produto-com-bfl-e-bressay/report.md): ciclos `produto` run-0026 a run-0029; com o modelo de língua do site, R1p 16,1 % e B1 9,2 % no BRESSAY, contra 21,1 % do site; autor 47,1 % e 38,7 % contra 53,4 %) | H1–H4 confirmadas: o B1 (semente 1234) é candidato ao site por uma feature do Leitorum | BFL, BRESSAY treino e GNHK `APPROVED` |
| **E3.1t** ✅ | **EXP-065 — onde o B1 erra e o texto do BRESSAY no modelo de língua** ([report](../../experiments/EXP-065-onde-erra-o-b1-e-texto-do-bressay/report.md): com o texto do BRESSAY treino no modelo de língua, BRESSAY 9,2 % → 6,9 %, mas GNHK +1,0, autor +1,2 e LdoD +0,7 pontos; o erro que resta é do leitor, dois terços trocas de letra) | H2 refutada: o modelo de língua fica o PTPD; o A2 (EXP-066) segue | BRESSAY treino `APPROVED` |
| **E3.1u** ✅ | **EXP-066 — leitor com todos os dados aprovados** ([report](../../experiments/EXP-066-leitor-com-todos-os-dados-aprovados/report.md): BFL, BRESSAY treino e GNHK, 35.986 linhas, 2 passadas; BRESSAY 9,2 % → 7,2 %, GNHK 11,7 %, autor 36,4 %, LdoD 29,7 %; o texto do BRESSAY só no português daria 5,6 %, mas piora o autor e o LdoD) | H1–H3 confirmadas, H4 refutada: o candidato ao site passa a ser o B2; o portão dos 5 % não passa | **só `APPROVED`** |
| **E3.2** ✅ | pergunta aos autores (§3), em paralelo, sem bloquear nada (2026-12-12: BFL e BRESSAY responderam sim; FLY sem resposta) | BFL e BRESSAY `APPROVED`, e-mails como evidência no D: | — |
| **E4'** ⏸ | escala **só** do que passar na régua: TraPrInq inteira (6,7 GB) e/ou BFL alinhada inteira. *Não disparada pelo EXP-044:* nenhuma condição passa na regra completa (GNHK); a BFL já está inteira no catálogo e a TraPrInq não ajuda. *EXP-045:* a receita BFL 75 % + GNHK 25 % passa, mas não há mais BFL a escalar; falta outra fonte de português moderno à mão | ingestão pelo catálogo | conforme a situação |
| **E5** | leitor geral v1 (EXP-033G) | 0.14 | **só `APPROVED`** no modelo promovido |

### 4.1 EXP-044 — condições propostas

Mesma receita (392 passos de 16, taxa 5e-5, margem 640, semente fixa), mesmas medidas (BRESSAY teste, GNHK
teste, 62 linhas do autor em 512 px), mesma regra: ganhar ≥ 3 pontos no BRESSAY sem piorar > 2 no GNHK.

| Condição | Dados | Pergunta |
| :--- | :--- | :--- |
| D1 | TraPrInq, preferindo os documentos mais recentes (séc. XVIII–XIX) | o português histórico ajuda onde o histórico latino atrapalhou? |
| D2 | BFL alinhada (`EXPERIMENT_ONLY`) | letra moderna brasileira com texto fixo ensina o domínio? |
| D3 | D1 + D2 + sintético em pequena parte | a mistura soma? |
| D4 | latino moderno + sintético com **4× o orçamento** (~6 h de CPU) | o EXP-031P falhou por treino curto? |

A D4 só confirma ou descarta o efeito do orçamento; se ela também não ganhar, as fontes latinas modernas saem de
vez. Antes de treinar, uma amostra de 200 linhas de cada fonte mede o erro do leitor atual, como no EXP-043.

### 4.2 O sintético

Fica só como **ensino de acentos**, em parte pequena da mistura (≤ 25 %), nunca como volume (EXP-031P: −15 a −17
pontos de erro nos acentos, mas piora geral sozinho).

### 4.3 Proteger o inglês e a foto

Todo treino do EXP-031P piorou o GNHK de 2 a 17 pontos. O leitor geral precisa ler mais que português: as linhas
do grupo A já coletadas (`APPROVED`) ficam como reserva para misturar, e o EXP-044 continua medindo o GNHK.

## 5. Espaço e custo

| Item | Espaço no D: |
| :--- | ---: |
| Hoje (catálogo + modelos + trabalho do EXP-031P) | ~1,3 GB |
| TraPrInq inteira (zip) e linhas extraídas | ~6,7 GB + ~2 GB |
| BFL (945 páginas, 300 dpi) e linhas alinhadas | a medir no download (estimado < 2 GB) |
| **Total previsto** | **~12 GB de 100 GB** |

CPU local, bibliotecas abertas, nenhum serviço pago.

## 6. Riscos

| Risco | Mitigação |
| :--- | :--- |
| BFL decorada (mesmo texto em todas as páginas) | nunca medir na BFL; limitar a fatia dela na mistura; medir só em BRESSAY, GNHK e autor |
| Alinhamento forçado erra a linha | descartar por confiança; conferir uma amostra de 50 linhas a olho (dado público, não do usuário) |
| TraPrInq com abreviações e grafias antigas (como o grupo B) | preferir os séculos mais recentes; a condição D1 mede isso |
| Respostas dos autores demoram ou não vêm | nada depende delas para seguir os experimentos |
| Achar nada que ajude além do BRESSAY | a decisão volta ao usuário: o BRESSAY é o único caminho medido, e a licença dele é a pergunta |

## 7. Decisões que ficam com o usuário

1. **Aprovar esta revisão** (E3.1 com o EXP-044 e E4' condicionada).
2. **Enviar as duas mensagens** do Apêndice A, quando e se quiser.
3. Continuam em aberto, sem pressa: contato no User-Agent para o Wikimedia em escala; cadastro na Europeana.

## Fontes consultadas (2026-11-23)

* BRESSAY no Zenodo: <https://zenodo.org/records/11637681> (licença lida pela API: `cc-by-4.0`, acesso aberto).
* BRESSAY no TC-11: <https://tc11.cvc.uab.es/datasets/BRESSAY_1> (fora do ar na consulta; licença citada por
  resultado de busca).
* Escriba-OCR, que deriva do BRESSAY e repete a restrição de pesquisa e ensino: <https://github.com/tardellirs/escriba-ocr>.
* BFL na UFPR: <https://web.inf.ufpr.br/vri/databases/brazilian-forensic-letter-database/>; espelho no Mendeley:
  <https://data.mendeley.com/datasets/m8d45ykf9n/1> (licença não legível na consulta).
* LHTR.br (DSW 2023): <https://sol.sbc.org.br/index.php/dsw/article/view/25501>.
* TraPrInq, dados: <https://zenodo.org/records/13986218>; modelo: <https://zenodo.org/records/14538271> (ambos
  `cc-by-4.0` pela API).
* CVL (alemão e inglês, CC BY-NC 3.0, "non-commercial research purpose only"): fora do domínio, não proposto.

## Apêndice A — Rascunho das mensagens (o usuário envia, se quiser)

**Assunto:** Esclarecimento de licença do [BRESSAY / BFL] para uso não comercial

> Olá,
>
> Desenvolvo o Leitorum, um aplicativo pessoal, gratuito e sem nenhum fim comercial (sem anúncios, assinatura
> ou venda de dados), que lê cadernos manuscritos localmente, no computador de quem usa.
>
> Gostaria de usar o conjunto [BRESSAY / Brazilian Forensic Letter Database] para treinar o reconhecedor de
> texto desse aplicativo. O modelo treinado seria distribuído de graça junto com o aplicativo; as imagens e as
> transcrições não seriam redistribuídas, e o trabalho de vocês seria citado.
>
> Encontrei sinais diferentes sobre a licença: [BRESSAY: o registro no Zenodo indica CC BY 4.0, e o README do
> arquivo restringe a "non-commercial research and teaching purposes only" / BFL: a página indica CC BY 4.0 e
> também "non-commercial research"]. Esse uso é permitido?
>
> Obrigado pela atenção e pelo trabalho de disponibilizar os dados.
>
> [nome]
