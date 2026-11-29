# EXP-047 — Uma mão do século XX com licença limpa ajuda a receita?

* **Criado em:** 2026-11-28
* **Status:** `DONE` (aprovado pelo usuário em 2026-11-28: "Aprovo, executar"; concluído em 2026-11-29, [report](./report.md))
* **Etapa:** E3.2c da [estratégia de dados v3](../../docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)
* **Depende de:** EXP-045 (receita G1 e régua), EXP-046 (LdoD no catálogo, amostra e método de alinhamento),
  EXP-044 (alinhamento forçado, listas, treino) · **Decide:** se o LdoD entra na receita do leitor geral e se
  já existe uma receita só com dados `APPROVED`

---

## 1. Pergunta

A receita do EXP-045 (G1: BFL 6 mil + GNHK 2 mil) leva o BRESSAY de 29,9 % a 23,3 % sem perder o GNHK. Mas
depende da BFL, que é `EXPERIMENT_ONLY`, então nenhum modelo dela vai ao produto. O EXP-046 achou uma fonte
`APPROVED` de manuscrito moderno em português: os autógrafos de Fernando Pessoa no Arquivo LdoD (CC BY-NC,
1913–1935, ~3.200 linhas). É uma pessoa só.

**Trocar metade da BFL pelo LdoD mantém o ganho? E o LdoD sozinho, com o GNHK, já dá uma receita toda `APPROVED`
que passa na régua?**

O EXP-044 mostrou que o que ensina é ver muitas mãos. A expectativa para uma mão só é baixa. O experimento
existe para medir isso, porque é a única fonte `APPROVED` em português moderno que temos.

## 2. Fonte

| Fonte | O que é | Situação |
| :--- | :--- | :--- |
| **LdoD** (`ldod-uc`) | autógrafos do *Livro do Desassossego*: 458 documentos marcados como manuscrito, 826 páginas, transcrição autoral linha a linha | `APPROVED` condicional (CC BY-NC 4.0; regra NC da estratégia v2) |

Na amostra do EXP-046, o alinhamento aceitou 27,5 % das linhas detectadas (6,2 por página), com 0 rótulos errados
em 20. Mas 3 dos 20 recortes eram **datilografados**: há páginas datilografadas dentro de documentos marcados
como manuscrito. Elas precisam sair antes do treino (§5).

## 3. Condições

Receita do EXP-045: ajuste fino do PP-OCRv6 small, 392 passos de 16 linhas, taxa 5e-5, margem 640 px, semente
1234, modelo final.

| Condição | Dados de treino | Pergunta |
| :--- | :--- | :--- |
| **C0** | nenhum (EXP-031P: 29,9 % / GNHK 15,1 %) | referência |
| **G1** | BFL 6 mil + GNHK 2 mil (EXP-045: 23,3 % / GNHK 15,0 %) | referência |
| **L1** | BFL 3 mil + **LdoD 3 mil** + GNHK 2 mil | trocar metade da BFL por uma mão `APPROVED` custa quanto? |
| **L2** | **LdoD, todo o aproveitável** (~3 mil) + GNHK na proporção 75/25 (~1 mil) | uma receita **só com dados `APPROVED`** passa na régua? |

* Se o LdoD render menos de 3 mil linhas, o L1 usa tudo o que houver e a BFL completa as 6 mil linhas de
  português.
* O L2 tem lista menor (~4 mil linhas). Com 392 passos de 16 (6.272 linhas vistas), cada linha é vista ~1,5 vez,
  contra ~0,8 nas listas de 8 mil. Isso fica registrado como diferença do desenho.

## 4. Onde se mede

As mesmas medidas do EXP-031P, do EXP-044 e do EXP-045, sem mudança: BRESSAY teste (2.000 linhas), GNHK teste
(1.918 linhas) e as 62 linhas do autor (512 px). Medidas: CER, WER e erro nas letras acentuadas.

## 5. Hipóteses

Limites da regra: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2).

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | trocar metade da BFL pelo LdoD custa pouco | L1 passa na regra **e** BRESSAY(L1) ≤ BRESSAY(G1) + 1,5 (≤ 24,8 %) |
| **H2** | o LdoD sozinho já dá uma receita `APPROVED` que passa | L2 passa na regra |
| **H3** | o filtro de datilografado funciona | na conferência a olho de 50 linhas do LdoD ingerido, ≤ 1 datilografada e ≤ 2 rótulos errados |

**Regra de decisão:**

* **H2 confirmada:** é a primeira receita só com dados `APPROVED` que passa na régua. Ela vira candidata a
  leitor do produto, ainda sujeita ao portão de promoção da estratégia (manifesto só `APPROVED`, conferência de
  licença e decisão do usuário). Nada vai ao produto neste experimento.
* **Só H1:** o LdoD reduz a dependência da BFL pela metade. Ele entra na receita do leitor geral, ainda
  `EXPERIMENT_ONLY` por causa da BFL.
* **Nem H1 nem H2:** o LdoD não entra na receita. Uma mão só não substitui muitas, e a decisão de dados volta ao
  usuário: resposta do CLUL sobre o FLY, resposta dos autores da BFL e do BRESSAY, ou coleta com pessoas
  conhecidas.

**Ruído:** se uma condição ficar a menos de 1,5 ponto de um limite que decide H1 ou H2, ela é repetida com a
semente 4321 e vale a média das duas.

## 6. Regras

* Dados de treino **só pelo catálogo**. Cada condição é um ciclo `experimento` com a lista exata.
* O LdoD é coletado só por endereços públicos, com pausa entre requisições e sem contornar nada. O servidor não
  envia o certificado intermediário, então o download vai pelo PowerShell, que completa a cadeia pelo Windows,
  como no EXP-046. A verificação de certificado nunca é desligada.
* As quatro edições críticas do LdoD (Prado Coelho, Sobral Cunha, Zenith, Pizarro) **não são usadas**. A
  licença delas não permite. Só entram os fac-símiles e a transcrição autoral do próprio arquivo.
* Nenhuma imagem, recorte ou transcrição do LdoD, da BFL ou do GNHK vai para o Git, para relatórios ou para o
  chat.
* Tudo local, em CPU, retomável e com espera de RAM livre. Espaço estimado: ~2 GB no D:.
* Nenhum modelo deste experimento vai ao produto.
