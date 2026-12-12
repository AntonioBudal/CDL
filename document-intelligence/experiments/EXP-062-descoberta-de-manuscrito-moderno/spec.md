# EXP-062 — Descoberta e viabilidade de coleta de manuscrito moderno sem transcrição

* **Criado em:** 2026-12-11
* **Status:** `APPROVED` pelo usuário em 2026-12-11 ("Aprovado o EXP-062"), com o download de amostras do §5.
  Concluído em 2026-12-11: `coleta_encerrada` ([report](./report.md)).
* **Frente:** coleta web + rotulador próprio, benchmark 1 de 3:
  * **EXP-062, descoberta (este);**
  * EXP-063, pré-rotulagem e protótipo do rotulador;
  * EXP-064, piloto de impacto no CER.

  Cada um só começa se o anterior passar no portão.
* **Origem:**
  * Com dados abertos já transcritos, o site chegou perto do teto (EXP-060 e EXP-061, ~0,5 ponto cada).
  * Os pedidos de licença (BFL, BRESSAY, FLY) foram reenviados em 2026-12-11, sem expectativa de resposta.
  * O EXP-046 procurou manuscrito moderno em português **já transcrito** e não achou substituto da BFL.
  * **Este experimento procura imagens sem transcrição:** o rotulador do EXP-063 faria a transcrição. O conjunto
    de fontes possíveis é bem maior.
* **Decide:** se existe caminho verificável para linhas suficientes, de muitas pessoas, com licença que permita
  treinar. Se não existir, a coleta na internet acaba aqui, e o rotulador do EXP-063 serve só para bases já
  aprovadas (LdoD, TraPrInq) e para eventuais respostas positivas de licença.

---

## 1. Pergunta

**Há, na internet, manuscrito moderno em português (séculos XX e XXI), sem transcrição e com licença explícita
que permita treinar, em quantidade e variedade suficientes para a receita do leitor?**

## 2. Primeiro passo: congelar as validações

Antes da frente nova, as duas validações usadas nos EXP-057 a 061 viram um manifesto congelado, como o teste:
* a BRESSAY val 500 (sorteio `exp-057`);
* a GNHK val 500 (EXP-059).

O manifesto `splits/validacao-v1.json` guarda ids e SHA-256 das imagens, sem imagem nem texto. Um teste confere
o hash do manifesto, como o `test_frozen`. Os testes congelados (BRESSAY 2.000, GNHK 1.918, autor 62) não mudam.

## 3. O que conta como linha útil

Uma linha conta quando passa nas quatro condições:
1. **Licença:** explícita **no próprio item** (página ou arquivo), e não só na coleção, e permite treinar.

   | Licença | Situação | Conta para o portão |
   | :--- | :--- | :--- |
   | domínio público declarado, CC0, CC BY, CC BY-SA | `APPROVED` | sim |
   | CC BY-NC, CC BY-NC-SA | `APPROVED` (o Leitorum nunca será comercial; regra da estratégia v2) | sim |
   | ND, "só pesquisa", sem licença, só `robots.txt`, "sem restrições conhecidas" | `PENDING_REVIEW` | não; só metadados |

2. **Domínio:** escrita à mão, em português, de 1900 em diante. O inglês é registrado à parte e não conta.
3. **Triagem automática** (o detector do motor e OpenCV, sem rótulo):
   * linha com altura de 20 a 200 px e proporção ≥ 3:1;
   * o leitor do site lê ao menos 3 letras;
   * confiança do leitor abaixo do limite de impresso.

     O limite é o percentil 99 da confiança das linhas manuscritas da BRESSAY val e da GNHK val. Acima dele, a
     linha é tratada como provavelmente impressa ou datilografada, como as páginas datilografadas que
     atrapalharam o LdoD (EXP-047).
4. **Fora das medidas:** nenhuma página de BRESSAY, GNHK, BFL ou do autor.

## 4. Fases

**A. Levantamento (só metadados, sem imagem).**
* **Canais:**
  * Wikimedia Commons: categorias de manuscritos, cartas e cadernos em português, com a licença de cada arquivo
    lida pela API;
  * Internet Archive: o campo `licenseurl` de cada item;
  * acervos digitais brasileiros e portugueses com declaração de direitos por item;
  * Zenodo e HTR-United, pela busca do EXP-046, agora aceitando itens sem transcrição;
  * nova tentativa no CE-DOHS (servidor fora do ar no EXP-046).
* **Registro de cada fonte:**
  * licença exata e onde ela está (item ou coleção);
  * número de itens no escopo, época e se há transcrição;
  * estimativa de pessoas escrevendo: o mínimo seguro pelos metadados (autores ou remetentes distintos; sem eles,
    documentos distintos ÷ 10).
* **Canais que pedem cadastro ou chave** (por exemplo, a Europeana) ficam de fora. Só entram se o usuário fizer
  o cadastro.

**B. Amostra e triagem.**
* **Escopo:** só para as fontes `APPROVED` com mais de 100 páginas no escopo.
* **Sorteio:** 30 páginas por fonte (semente `exp-062`).
* **Medida:** linhas detectadas por página e fração útil (§3).
* **Estimativa por fonte:** páginas no escopo × linhas por página × fração útil, com intervalo de 90 % por
  *bootstrap* das páginas.

## 5. Download

| Item | Limite |
| :--- | :--- |
| O quê | só imagens de páginas de fontes `APPROVED` com licença no item, para a amostra da fase B |
| Quanto | até 30 páginas por fonte, até 12 fontes, **até 2 GB no total** |
| Onde | `D:\Leitorum-DI\amostras\exp-062\`, cada página no catálogo (licença, URL, SHA-256, origem) |
| Como | APIs e páginas públicas, sem login, sem chave, com `User-Agent` genérico, respeitando `Retry-After` e limites de taxa; nada contorna paywall, CAPTCHA ou bloqueio |
| Depois | as amostras `APPROVED` ficam para o EXP-063; fonte que virar `PENDING_REVIEW` tem as amostras apagadas, como no EXP-046 |

## 6. Hipóteses e portão

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **G1** | há linhas suficientes | Σ das estimativas das fontes `APPROVED` ≥ **6.000** linhas úteis, pelo limite de baixo do intervalo de 90 % |
| **G2** | há pessoas suficientes | pessoas distintas (mínimo seguro) ≥ **50** nas fontes que somam G1 |
| **G3** | cabe | volume estimado das fontes de G1 ≤ 30 GB (teto do D: de 100 GB, com folga para o resto) |

Os números vêm do histórico:
* 6.000 é o tamanho da parte em português da receita R1 (6 mil linhas da BFL), que rendeu 6,7 pontos;
* 20.000 fica como alvo de escala, não como portão;
* 50 pessoas porque o LdoD, com uma pessoa só, piorou o leitor (EXP-047), e a BFL tinha 309.

**Regra de decisão:**
* **G1, G2 e G3 confirmadas:** propor o EXP-063 com essas fontes.
* **Alguma refutada:** a coleta na internet acaba. O EXP-063 é proposto só com LdoD, TraPrInq e eventuais
  respostas de licença, para medir o rotulador.

**Descreve:**
* o volume em `PENDING_REVIEW` (FLY e outros), separado;
* o volume em inglês;
* o rendimento da triagem por fonte, contra os 65 % da BFL, os 40 % do FLY e os 28 % do LdoD.

## 7. Regras

* Nenhuma imagem, recorte ou texto das fontes vai para o Git, para relatórios ou para o chat. Só números,
  licenças, URLs de coleções e ids.
* Tudo em `D:\Leitorum-DI\`, registrado no catálogo único; teto de 100 GB.
* Testes e validações congelados, e o banco do site, não são tocados.
* **Memória:** a triagem espera ≥ 1,5 GB livres; uma fonte por vez.
* Nenhuma mensagem a ninguém; nenhum cadastro.
