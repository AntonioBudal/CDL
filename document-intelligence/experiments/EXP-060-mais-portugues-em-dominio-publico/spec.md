# EXP-060 — Mais português em domínio público para o modelo de língua do site

* **Criado em:** 2026-12-10
* **Status:** `DONE` em 2026-12-10 ([relatório](./report.md)); aprovado pelo usuário em 2026-12-10, com o
  download da §5 ("aprovado")
* **Origem:**
  * o [EXP-059](../EXP-059-modelo-de-lingua-no-leitor-do-site/report.md) levou o modelo de língua em domínio
    público ao leitor do site (feature 124 do Leitorum): BRESSAY 29,3 % → 21,1 %;
  * o modelo português dele (PTPD) tem só 2,2 M de caracteres: das 614 páginas do L1, só 291 são de domínio
    público;
  * a Wikipédia (5 M de caracteres, CC BY-SA) ficou 1,2 ponto à frente no BRESSAY e 2,6 no autor;
  * o melhor β ficou na borda da grade (3).
* **Depende de:**
  * as probabilidades do leitor do site e os conjuntos do EXP-059 (`D:\Leitorum-DI\trabalho\exp-059\probs\`);
  * o código do EXP-059: `corpus_pd.py`, `run.py`, `lmtools.py`, `decide.py`;
  * o ENPD do EXP-059.
* **Decide:** se o motor do site troca os modelos de língua (por uma feature própria do Leitorum).

---

## 1. Pergunta

**Mais texto português em domínio público, ou um β maior, melhora o modelo de língua do site sem passar do
orçamento de memória?**

O orçamento é o ponto difícil. Os dois modelos de hoje já custam 289 MB, contra o limite de 300 MB do EXP-059.
Mais texto só cabe com poda, e no EXP-059 a poda custava 0,37 ponto. A pergunta, então, é se mais texto podado
ganha de menos texto sem poda.

## 2. Condições

Sem treino e sem ler imagens de novo: as probabilidades do EXP-059 são reaproveitadas.

| Condição | Português | Inglês | Poda *k* | Grade |
| :--- | :--- | :--- | :--- | :--- |
| **Dp** | PTPD (EXP-059) | ENPD | 1 | α 0,5, β 3 (a do motor hoje) |
| **Dβ** | PTPD | ENPD | 1 | α {0,3; 0,5; 0,8} × β {2; 3; 4; 5} |
| **D2-k** | **PTPD2** = PTPD + páginas novas em domínio público | ENPD | *k* ∈ {1, 2, 3}, nos dois modelos | a mesma do Dβ |

* **PTPD2:** páginas aleatórias do Wikisource em português, fora do L1, com marca de domínio público na página
  ou na obra-mãe (o filtro do EXP-059, por predefinições e categorias). Até 5 milhões de caracteres novos, ou
  seja, ~7 M no total.
* **Poda:** a do EXP-059 (n-gramas de ordem ≥ 2 com contagem < *k* saem; os totais são recontados).

## 3. Onde se mede

* **Validação** (a do EXP-059): BRESSAY validação 500 + GNHK validação 500. A escolha é pelo menor CER médio.
* **Teste:** BRESSAY 2.000, GNHK 1.918, autor 62 (as medidas do EXP-031P e o A2).
* **Custo, para cada condição e *k*:**
  * memória a mais dos dois modelos, num processo novo, como no EXP-059;
  * tamanho do `.lm.gz`;
  * tempo de carga do `.lm.gz` com o `lm.load` do motor, num processo novo;
  * tempo de decodificação por linha.

**Escolha do candidato (C):** entre as configurações (Dβ e cada D2-*k*, com o melhor α e β de cada uma) que
custam **≤ 300 MB a mais**, fica a de menor CER médio na validação. Num empate até 0,05 ponto, fica a mais
barata em memória.

## 4. Hipóteses

| # | Hipótese | Critério (no teste, contra o Dp do motor) |
| :--- | :--- | :--- |
| **H1** | o candidato melhora o português | BRESSAY(C) ≤ BRESSAY(Dp) − 0,5 ponto |
| **H2** | não piora o inglês | GNHK(C) ≤ GNHK(Dp) + 0,2 ponto |
| **H3** | cabe no site | memória a mais ≤ 300 MB, carga ≤ carga do Dp + 1 s, decodificação ≤ 2 s por página (30 linhas, média por linha do pior conjunto) |
| **H4** | autor | só descreve: autor(C) contra Dp |

**Regra de decisão:**
* **H1, H2 e H3 confirmadas:** os modelos (e α, β) do candidato vão ao motor, por uma feature do Leitorum. Ela
  repete o que a 124 fez: exportação, SHA-256, paridade e medida de memória.
* **Caso contrário:** o motor fica como está. O relatório diz o que limitou: texto, poda ou β.
* **Descreve:**
  * D2 sem poda, mesmo se passar da memória (quanto o texto rende sem limite);
  * Dβ contra Dp (o efeito do β sozinho);
  * a distância que sobra até a Wikipédia (W do EXP-059).

## 5. Download (precisa de autorização)

Só texto, pela API pública do Wikisource, como no EXP-057/059:
* 20 páginas por requisição, uma a cada 3 s;
* respeitando o `Retry-After`;
* `User-Agent` genérico, sem login.

| O quê | Origem | Licença | Tamanho |
| :--- | :--- | :--- | :--- |
| PTPD2 (páginas novas) | `pt.wikisource.org`, páginas aleatórias do espaço principal, fora dos títulos do L1 | domínio público (marca de licença na página ou na obra-mãe) | até 5 milhões de caracteres novos (~5 MB); para se a API recusar |

* Gravado em `D:\Leitorum-DI\trabalho\exp-060\corpus\`, com título, revisão, marcas de licença e SHA-256 de
  cada página.
* **Contaminação:** saem as páginas que contêm uma linha inteira de qualquer conjunto de medida ou de validação.
* **Tempo estimado:** 2 a 3 h. No EXP-059, ~80 % das páginas sorteadas não tinham texto.

## 6. Regras

* Nenhuma imagem, recorte, transcrição ou leitura vai para o Git, para relatórios ou para o chat. Só números e
  ids.
* Dados em `D:\Leitorum-DI\trabalho\exp-060\`, fora do Git.
* O motor do Leitorum não é alterado por este experimento.
* **Memória:** cada modelo, ao ser contado, não pode passar de 3 GB. A decodificação roda num processo só.
