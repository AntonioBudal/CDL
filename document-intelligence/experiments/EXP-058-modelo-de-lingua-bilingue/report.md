# EXP-058 — Relatório: modelo de língua que não estraga o inglês

* **Data:** 2026-12-09
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Existe uma receita só para as duas línguas: decodificar cada linha com o modelo português e com o inglês, e
ficar com a leitura de maior pontuação (S).** Ela mantém o português, devolve ao inglês o que o EXP-057 tirava e
ainda ganha no inglês.

| Conjunto | G (guloso) | P (EXP-057) | **S (escolha por linha)** | M (modelo misto) |
| :--- | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 23,2 % | 15,4 % | **15,4 %** | 15,5 % |
| GNHK (1.918) | 14,6 % | 15,9 % | **12,3 %** | 12,5 % |
| autor (62) | 51,3 % | 46,5 % | **46,7 %** | 47,3 % |

* **H1 confirmada para S e M:** no BRESSAY, S fica a 0,01 ponto do P e M a 0,18 (limite +0,5).
* **H2 confirmada para S e M:** no GNHK, S tem 12,3 % e M 12,5 %, ambos abaixo do guloso (14,6 %). O EXP-057 piorava
  o inglês em 1,3 ponto; S agora o melhora em 2,3.
* **H3 confirmada para S e M:** no autor, S fica 0,22 ponto acima do P e M 0,87 (limite +1,0).
* **Decisão** (regra da spec, escrita antes): os dois candidatos passam, e fica o de menor média entre BRESSAY e
  GNHK → **S, a escolha por linha.** A receita de referência passa a ser **uma só: R1 + feixe 8 + escolha por
  linha entre o modelo português (L2) e o inglês (EN), α 0,5, β 2.** Ela substitui a regra "só para português"
  do EXP-057.

## 2. Validação (500 linhas do BRESSAY validação, sorteio do EXP-057)

| Condição | Melhor α | Melhor β | CER |
| :--- | ---: | ---: | ---: |
| G | — | — | 24,8 % (igual ao EXP-057) |
| **P** (L2) | 0,5 | 2 | **16,5 %** |
| M (L2 + EN) | 0,5 | 2 | 16,7 % |

* **A grade maior não muda nada:** com β de 1 a 5, o melhor continua α 0,5 e β 2, agora no meio da grade. β 3 já
  piora (17,0 %) e β 5 dispara (25,3 %), porque o bônus por letra passa a inventar letras. O P do teste é,
  portanto, o mesmo L2 do EXP-057, com os mesmos números.
* O modelo misto custa 0,2 ponto no português da validação; S não tem parâmetro próprio (usa o α e o β do P).

## 3. Teste

| Conjunto | Medida | G | P | E (só inglês) | M | **S** |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| BRESSAY | CER | 23,2 % | 15,4 % | 25,6 % | 15,5 % | **15,4 %** |
| | WER | 63,2 % | 36,8 % | 69,3 % | 37,4 % | **36,8 %** |
| | acentos | 31,0 % | 23,1 % | 67,8 % | 24,1 % | **23,1 %** |
| GNHK | CER | 14,6 % | 15,9 % | 12,3 % | 12,5 % | **12,3 %** |
| | WER | 48,9 % | 51,6 % | 38,7 % | 39,4 % | **38,8 %** |
| autor | CER | 51,3 % | 46,5 % | 55,1 % | 47,3 % | **46,7 %** |
| | WER | 89,8 % | 80,6 % | 97,6 % | 83,9 % | **81,2 %** |
| | acentos | 76,3 % | 61,3 % | 98,8 % | 70,0 % | **61,3 %** |
| | 20 densas | 61,1 % | 53,1 % | — | 53,6 % | **53,0 %** |
| | 42 outras | 42,3 % | 40,4 % | — | 41,6 % | **41,0 %** |

* **Um modelo próprio também serve ao inglês:** o E sozinho leva o GNHK de 14,6 % a 12,3 % (−2,3 pontos). É o
  mesmo efeito do EXP-057 no português, menor porque o GNHK já era mais fácil para o R1.
* **A escolha acerta a língua quase sempre:**

  | Conjunto | Linhas em que S ficou com o inglês |
  | :--- | ---: |
  | BRESSAY | 0,75 % (15 de 2.000) |
  | GNHK | 85,6 % |
  | autor | 14,5 % (9 de 62) |

  No GNHK, o CER do S (12,30 %) fica a 0,02 ponto do E (12,28 %). Nas linhas em que a escolha fica com o
  português, a leitura do S é a do P; por isso a diferença entre S e P no autor (0,22 ponto) vem só das 9 linhas
  que foram para o inglês: 3 melhoram e 5 pioram.
* **O modelo misto é quase tão bom:** passa nas três hipóteses, mas perde 1 ponto de acento no BRESSAY e 8,7 no
  autor (61,3 % → 70,0 %). Contar as línguas juntas dilui o português; escolher por linha não dilui.
* **Por linha, contra o guloso:**

  | Conjunto | Melhoram com S | Pioram com S |
  | :--- | ---: | ---: |
  | BRESSAY | 1.841 | 70 |
  | GNHK | 788 | 416 |
  | autor | 41 | 14 |

  Contra o P, no GNHK, S melhora 814 linhas e piora 195.

## 4. Custo

| | P | S |
| :--- | ---: | ---: |
| Tempo por linha (mediana, BRESSAY) | 0,027 s | 0,055 s |
| Tempo por linha (mediana, autor) | 0,022 s | 0,047 s |
| Memória dos dois modelos de língua | 0,37 GB (L2) | + 0,37 GB (EN) |

O S decodifica duas vezes e custa o dobro. O modelo M sozinho tem 2,8 milhões de n-gramas e pico de 0,56 GB ao contar.

## 5. Modelos de língua

| Modelo | Texto | Páginas usadas | Caracteres | n-gramas | Pico ao contar |
| :--- | :--- | ---: | ---: | ---: | ---: |
| L2 (EXP-057) | introduções da Wikipédia em português | 10.067 | 5,0 M | 1,6 M | 0,37 GB |
| EN | introduções da Wikipédia em inglês | 10.435 | 4,98 M | 1,7 M | 0,37 GB |
| M | L2 + EN | 20.502 | 9,98 M | 2,8 M | 0,56 GB |

**Contaminação:** 24 páginas do EN continham uma linha inteira da medida e foram tiradas (no M, 28 no total,
com as 4 do L2).

## 6. Hipóteses e decisão

| # | Hipótese | S | M |
| :--- | :--- | :--- | :--- |
| H1 | BRESSAY ≤ P + 0,5 ponto | **confirmada** (+0,01) | **confirmada** (+0,18) |
| H2 | GNHK ≤ G | **confirmada** (−2,29) | **confirmada** (−2,12) |
| H3 | autor ≤ P + 1,0 ponto | **confirmada** (+0,22) | **confirmada** (+0,87) |

**Decisão: receita única com S.** O leitor geral não precisa saber a língua da página antes de ler. A licença
dos dois textos (CC BY-SA 4.0) continua a analisar antes do produto, como no EXP-057; o L1 em domínio público
ficava 0,5 ponto atrás no português, e não há um equivalente em inglês medido.

**Próximos passos possíveis:**

* licença: uma análise de CC BY-SA para um modelo de língua (contagens de n-gramas) num produto não comercial,
  ou uma versão só com domínio público (Wikisource em português, Gutenberg em inglês) medida contra esta;
* ir ao produto, que pede spec própria do Leitorum;
* o erro do autor continua sendo omissão (48 % do erro do S): o modelo de língua corrige letras trocadas, não lê
  o que o leitor não viu.

## 7. Desvios do plano

1. **Limite de taxa no download:** 51 respostas HTTP 429, todas respeitadas (espera de 9 a 19 s, pelo
   `Retry-After`). O corpus chegou ao tamanho previsto (10.500 páginas, 5,0 M de caracteres) em ~1 h.
2. **Validação em duas etapas:** a grade do P rodou enquanto o texto em inglês baixava (`run.py validar P`), e
   a do M depois (`validar M`), no mesmo `validacao.json`. A escolha é a mesma que numa rodada só.

## 8. Regras seguidas

* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) e nenhuma leitura foi para o Git, para relatórios
  ou para o chat. Só números e ids.
* O download foi só de texto, por API pública, sem login, com `User-Agent` genérico e sem dados do usuário.
* **Dados no D: (`D:\Leitorum-DI\trabalho\exp-058\`):** corpus (`corpus\EN.jsonl`, com título, revisão e SHA-256
  de cada página), modelos de língua (`corpus\EN.lm.pkl`, `corpus\M.lm.pkl`), validação, leituras
  (`teste.json`), medidas e logs.
