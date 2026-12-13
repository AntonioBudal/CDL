# Estado técnico do leitor (Leitorum DI) — 2026-12-10

Levantamento para o plano novo. Números tirados do repositório, do catálogo em `D:\Leitorum-DI\` e das leituras
gravadas no D: (só contagens e taxas). Onde algo **não foi medido**, o texto diz.

> **Atualização 2026-12-12:** os autores da BFL e do BRESSAY autorizaram o uso no Leitorum, e as duas fontes
> passaram a `APPROVED` ([respostas](./mensagens-de-licenca.md)). Neste retrato de 2026-12-10, a BFL
> `EXPERIMENT_ONLY`, o BRESSAY "só pesquisa" e "o R1 não pode ir ao site" deixaram de valer.

## 0. Correções ao pedido antes de planejar

1. **Disco:** a regra em vigor é **100 GB no D:**. O D: é um **HD mecânico** (WD 932 GB, 852 GB livres), não SSD.
   Os 800 GB ocupariam quase todo o espaço livre.
   O gargalo, porém, é a geração, não o disco. O Emuru leva ~14 s por linha em CPU e cada linha ocupa ~26 KB:
   800 GB seriam ~30 milhões de linhas, ou **~13 anos** de geração nesta máquina. No ritmo do EXP-056 (6.000
   linhas em 30,4 h), uma semana gera ~33 mil linhas, menos de 1 GB.
2. **Licença:** o Leitorum **nunca será comercial**. Licenças "não comercial" (NC) são avaliadas uma a uma e
   podem ser `APPROVED`. A pergunta sobre "uso comercial permitido" não se aplica.
3. **`leitorum-feedback/1` não serve para treinar o leitor:** o registro guarda **só texto** (a leitura e as
   correções `human_corrections`, no máximo 256 KB). A feature 086 apaga toda imagem depois de ler (SC-002).
   Sem a imagem da linha, a correção não vira dado de treino.
4. **Não há páginas da sua letra livres para usar como estilo:**
   * das 51 páginas do EXP-027, 20 são de teste congelado e 31 de desenvolvimento;
   * as 31 de desenvolvimento **não têm imagem no projeto**;
   * das 20 de teste (512 px), 4 têm referência linha a linha (as 62 linhas da medida); as outras 16 também são
     teste congelado.

## 1. Arquitetura atual e formato dos dados

**O "site" roda no computador do usuário.** O motor (`caderno-leitura-0.1/motor/`, feature 086) é um processo
local aberto pelo backend a cada página, sem rede. A lógica é o ADR-008 sem mudança:

| Etapa | O que faz |
| :--- | :--- |
| Detecção | PP-OCRv6 det small (ONNX, 9,9 MB), linhas |
| Fusão | fragmentos da mesma linha juntados (sobreposição vertical 0,7, distância 1,0, ângulo 20°) |
| Escala | página ampliada por fator inteiro (até 4×) para a altura mediana da linha chegar perto de 80 px |
| Recorte | recorte desentortado do polígono |
| Leitura | PP-OCRv6 rec small (ONNX, 21,2 MB, Apache-2.0, sem treino nosso) |
| Entrada do leitor | 3 × **48 px** de altura, largura proporcional + **640 px de margem** à direita, valores em [−1, 1] |
| Decodificação | **gulosa** (`ctc_greedy`), sem modelo de língua e sem correção lexical |
| Ordem | ordem de leitura das linhas |
| Confiança | linhas abaixo de 0,75 vão para "Linhas para conferir" |

**Alfabeto:** 18.710 símbolos, do dicionário multilíngue do PP-OCRv6. São 15.565 ideogramas CJK e 524 latinos.
Inclui **todos os acentos do português** (á à â ã é ê í ó ô õ ú ü, maiúsculas e minúsculas), `ç`/`Ç`, os
dígitos e toda a pontuação ASCII. O R1 usa o **mesmo** alfabeto (conferido símbolo por símbolo).

**Formato de treino:** **PNG soltos + lista JSON** (`{"image": caminho, "text": …}`), lidos com OpenCV e
reduzidos a 48 px na hora. Não há LMDB, WebDataset nem Parquet.
* **Catálogo:** objetos por SHA-256 em `D:\Leitorum-DI\objetos\` e metadados em SQLite
  (`D:\Leitorum-DI\catalogo\catalogo.sqlite`).
* **Linha padrão:** PNG cinza com **64 px de altura**.

**Espaço por 100 mil linhas:** a média do catálogo (48.682 linhas) é **26,3 KB por linha**, ou **~2,6 GB** a cada
100 mil linhas. Varia com a fonte:

| Fonte | KB por linha | GB por 100 mil linhas |
| :--- | ---: | ---: |
| BFL (fundo limpo) | 9,4 | 0,9 |
| GNHK | 15,9 | 1,6 |
| TraPrInq | 26,4 | 2,6 |
| Belfort | 58,2 | 5,8 |

Uso atual do catálogo: 1,39 GB.

## 2. Diagnóstico dos erros

As categorias se sobrepõem. Os números abaixo **não se somam**.

**(a) Acentos e `ç`:** pesam pouco no CER total.

| | BRESSAY (R1 guloso) | BRESSAY (receita atual, S) | Autor (R1) | Autor (S) |
| :--- | ---: | ---: | ---: | ---: |
| Letras acentuadas na referência | 3,2 % | 3,2 % | 2,5 % | 2,5 % |
| Acentos errados | 31,0 % | 23,1 % | 76,3 % | 61,3 % |
| Parte do erro total | 4,3 % | 4,9 % | 3,7 % | 3,3 % |
| Pontos de CER se todos os acentos saíssem certos | **1,0** | 0,75 | **1,9** | 1,5 |

* O leitor do site, sem treino, erra **76 %** dos acentos.
* O BRESSAY de teste tem 1.264 `ç`; as linhas do autor têm 18.

**(b) Letra cursiva ou ligada:** não há medida direta da confusão entre letras. O que existe:

| Medida | BRESSAY (R1) | Autor (R1) |
| :--- | ---: | ---: |
| Trocas, parte do erro | 69,6 % | 35,8 % |
| **Omissões**, parte do erro | 24,4 % | **56,1 %** |
| Inserções, parte do erro | 6,0 % | 8,1 % |
| CER nas palavras comuns (3+ letras) | 26,3 % | 62,0 % |

* As 20 linhas mais densas do autor têm 60 % do erro dele (EXP-051).
* No EXP-027, com o motor do site, as páginas cursivas erram 50 % e as mistas 63 %.

**(c) Fundo, pauta, iluminação, borrão:** **não medido em fotos reais.** O que existe são aproximações:
* **EXP-019, degradação artificial:** o leitor ajustado vai de 11,8 % a 21,6 % (leve) e a 70,6 % (forte); parte
  da perda vem do detector.
* **EXP-022:** uma página impressa e fotografada, mas já limpa por software, lê como digitalizada (11,0 % contra
  10,7 %).
* **EXP-050, resolução:** a 512 px, o BRESSAY piora 4,4 pontos. As imagens da sua letra são de 512 px.

**(d) Detector e recorte:**
* **EXP-028B:** o mesmo leitor erra 50,9 % com as caixas certas e 64,3 % com a detecção do produto. São
  **10,9 pontos** de detecção (de 5 a 23 por página) e 2,5 de ordem de leitura.
* **EXP-052:** o recorte reto em vez do polígono endireitado custava **6,5 pontos** no autor (57,8 % contra
  51,3 %).

**(e) Palavras fora do vocabulário:** medido agora contra o vocabulário dos 5 milhões de caracteres da Wikipédia
em português.

| | BRESSAY | Autor |
| :--- | ---: | ---: |
| Palavras da referência fora do vocabulário | 8,2 % | 11,0 % |
| Leitura certa, palavras dentro do vocabulário (S) | 72 % | 34 % |
| Leitura certa, palavras fora do vocabulário (S) | 41 % | 10 % |

No EXP-011, corrigir com dicionário depois da leitura quase não ajudou (34,4 % → 33,8 %).

**Emuru e acentos (EXP-055/056):**
* **Com estilos longos (EXP-056),** as frases com acento saíram tão legíveis quanto as sem acento: CER de
  11,6 % contra 8,2 %.
* **No EXP-055,** a diferença (62,7 % contra 23,1 %) vinha dos estilos curtos.
* **Não dá para saber se o Emuru desenha os acentos certos.** O leitor que conferia as linhas geradas (C0) erra
  76 % dos acentos sozinho.
* **Evidência indireta:** treinar com o Emuru levou os acentos do leitor só de 76 % a 67,6 %. Com português real
  (R1), foram a 32,6 %.

## 3. Hardware e tempos

| Item | Valor |
| :--- | :--- |
| CPU | Intel i5-8265U (notebook), 4 núcleos / 8 threads, 1,6 GHz |
| RAM | 7,9 GB, compartilhada com jogos (treino espera ≥ 1,5 GB livres) |
| GPU | NVIDIA MX110, 2 GB, **não usada**: todo treino e geração até hoje foram em CPU |
| C: | SSD NVMe 466 GB, 66 GB livres (teto de experimentos: 20 GB) |
| D: | **HD mecânico** 932 GB, 852 GB livres (teto do projeto: 100 GB) |

**Ciclo de uma hipótese de dados (receita R1):**
* 392 passos, lote 16 (~6.300 linhas vistas, menos de uma época de 8 mil), 4 threads: **52 a 68 min**;
* avaliação no BRESSAY 2.000, no GNHK 1.918 e no autor: **16 a 20 min**;
* duas sementes, uma por vez por causa da RAM: **~2,5 a 3 h por hipótese**.

**Ciclo de uma hipótese de decodificação** (modelo de língua, sem treino): minutos. A grade de validação leva
~8 min.

**Geração (Emuru):** mediana de 13,9 s por linha; 6.000 linhas em **30,4 h**, com pico de 3,5 GB.

**Limites do produto** (spec 086):
* do envio ao texto: ≤ **20 s por página** (SC-001); hoje ~7 s com os modelos carregados, ~12 s com a carga;
* ~**800 MB de RAM** por página, um pedido por vez, recusado com pouca memória;
* sem rede (SC-003) e sem imagem guardada (SC-002);
* modelos: leitor de 21,2 MB e detector de 9,9 MB; o ambiente do motor tem ~260 MB. **Não há teto escrito para o
  ONNX**; o limite real é o tempo e a RAM numa CPU de notebook;
* o motor só carrega leitores com `license_status: VERIFIED`.

## 4. Licenças e inventário

**Política** (estratégia de dados v2, doc 09):
* custo zero, nunca comercial;
* situações: `APPROVED` (vai ao produto), `EXPERIMENT_ONLY` (só pesquisa e medida), `PENDING_REVIEW` (só
  metadados), `REJECTED`, `BLOCKED`;
* cada ciclo de treino guarda a lista exata dos itens;
* nunca contornar login, paywall ou bloqueio.

**Inventário do catálogo:** 48.682 linhas, das quais 36.566 `APPROVED` e 12.123 `EXPERIMENT_ONLY`.

| Fonte | Língua | Linhas | Licença | Situação |
| :--- | :--- | ---: | :--- | :--- |
| BFL | pt (moderno) | 11.923 | CC BY 4.0 conflitante com "só pesquisa" | `EXPERIMENT_ONLY` |
| TraPrInq | pt (séc. XVI–XIX) | 9.234 | CC BY 4.0 | `APPROVED` |
| GNHK treino | en | 5.917 | CC BY 4.0 | `APPROVED` |
| iForal | latim/pt medieval | 2.474 | CC BY 4.0 | `APPROVED` |
| LdoD (Pessoa) | pt (moderno, 1 pessoa) | 1.165 | CC BY-NC 4.0 | `APPROVED` |
| Joseph Hooker | en (histórico) | 317 | CC BY-SA 4.0 | `APPROVED` |
| francês, latim, norueguês (13 fontes) | outros | 17.459 | CC BY / CC BY-NC | `APPROVED` |
| IAM | en | 200 | só pesquisa | `EXPERIMENT_ONLY` |
| FLY (CLUL) | pt | 0 (só a fonte) | CC BY-NC-ND 3.0 | `PENDING_REVIEW` |

**Fora do catálogo:**
* BRESSAY: só pesquisa (`NEEDS VALIDATION`), usado **só como medida**;
* GNHK teste: medida;
* Emuru: código e pesos MIT, treinado só com sintético; as linhas geradas foram propostas como `APPROVED`;
* fontes do EXP-031P: OFL;
* Dom Casmurro (texto das frases sintéticas): domínio público.

**Pesos:**
* **PP-OCRv6** (Apache-2.0) é o único leitor `VERIFIED`, e é o do site;
* **R1** (EXP-048) foi treinado com a BFL e fica `EXPERIMENT_ONLY`: não pode ir ao site.

**O buraco:** português **moderno** à mão `APPROVED` só existe no LdoD (1.165 linhas, de uma pessoa só). Só com
`APPROVED`, o melhor treino deu 33,7 % no BRESSAY, pior que sem treino (EXP-047).

**`leitorum-feedback/1`:** 1 registro revisado na última contagem (2026-10-29; o EXP-026 pede 30). Uma contagem
nova pede uma cópia do banco ativo, que não fiz. Mesmo com mais registros, não há imagem (§0).

**Páginas da sua letra:** veja o §0. Não há página livre de contaminação, com imagem, fora das 4 de medida.

## 5. Validação e teste

| Conjunto | Língua | Tamanho | Uso hoje |
| :--- | :--- | ---: | :--- |
| BRESSAY teste (amostra) | pt | 2.000 linhas (de 5.496) | **teste**, nunca usado para escolher nada |
| BRESSAY validação | pt | 4.609 linhas | 500 usadas para escolher α e β (EXP-057/058); **4.109 nunca usadas** |
| autor (A2) | pt | 62 linhas, 4 páginas, 512 px | **teste** |
| autor, outras 16 páginas de teste | pt | sem referência por linha | teste congelado |
| `dev-val` do autor | pt | 10 páginas | **sem imagens**: não existe na prática |
| GNHK teste | en | 1.918 linhas | **teste** |
| GNHK treino | en | 5.917 linhas, 515 fotos | 2.000 entram no treino do R1; **não há validação em inglês** |

**Existe uma validação separada do teste para um agente em loop?**
* **Português, sim:** as 4.109 linhas restantes do BRESSAY validação. Mas otimizar só nelas vicia no estilo do
  BRESSAY (redações digitalizadas). A BFL por pessoa (309 pessoas, `EXPERIMENT_ONLY`, que serve para medir)
  daria uma segunda validação: algumas pessoas separadas, fora de qualquer treino.
* **Inglês, não existe:** teria de ser criada a partir das fotos do GNHK treino que não entram no treino,
  separadas por foto.
* **A sua letra:** nenhuma validação limpa. As 4 páginas são só teste.

## 6. Modelo de língua e corpus de texto

**Código pronto (EXP-057/058, Python puro, sem dependência nova):**
* `CharLM`: n-gramas de caracteres, ordem 6, Witten-Bell;
* busca em feixe CTC por prefixos (feixe 8, pontuação `log P_ctc + α·log P_lm + β·tamanho`);
* escolha por linha entre português e inglês (receita atual: α 0,5, β 2);
* custo: ~0,055 s por linha com as duas línguas.

**Corpora no D:** (`D:\Leitorum-DI\trabalho\exp-057\corpus\` e `exp-058\corpus\`):

| Corpus | Língua | Caracteres | Licença |
| :--- | :--- | ---: | :--- |
| L1 Wikisource (614 páginas) | pt | 5,0 M | **domínio público** |
| L2 Wikipédia (introduções) | pt | 5,0 M | CC BY-SA 4.0, a analisar |
| EN Wikipédia (introduções) | en | 5,0 M | CC BY-SA 4.0, a analisar |
| Dom Casmurro (frases sintéticas) | pt | — | domínio público |

* **Falta texto em inglês de domínio público.** Hoje só há o EN da Wikipédia, CC BY-SA.
* **O leitor do site só decodifica pelo guloso** (`ctc_greedy` em `pipeline.py`). Não há feixe nem KenLM.
* **O modelo de língua nunca foi medido sobre o leitor do site** (C0). Todo o ganho medido (BRESSAY 23,2 % →
  15,4 %) foi sobre o R1.
* **Custo para levar ao site:**
  * cada modelo ocupa ~0,37 GB em dicionários Python, contra os ~800 MB por página de hoje;
  * o feixe soma ~1–2 s por página (~25 linhas).

  Um formato mais compacto (KenLM binário, ou as contagens podadas) ainda não foi medido.
