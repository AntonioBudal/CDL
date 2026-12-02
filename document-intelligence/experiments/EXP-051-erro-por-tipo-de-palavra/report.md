# EXP-051 — Relatório: de onde vem o erro do autor

* **Data:** 2026-12-02 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só contagens e taxas, sem texto)
* **Dados:** leituras do R1 em `D:\Leitorum-DI\trabalho\exp-051\`, fora do Git. Sem treino, sem modelo novo.

## 1. Resumo

1. **Nenhum tipo de palavra explica o autor.** Se o leitor acertasse todas as palavras de 1 ou 2 letras, o CER
   do autor cairia só **4,1 pontos**. Se acertasse todos os números e símbolos, cairia **2,1**. As páginas
   medidas não têm fórmulas.
2. **O conteúdo também não.** Com a mistura de palavras do BRESSAY, o autor erraria 57,7 % em vez de 57,8 %.
3. **O erro está na palavra comum (H4 confirmada).** Nas palavras de 3 letras ou mais, o leitor erra **62,0 %**
   no autor e **26,3 %** no BRESSAY. Elas são 81 % do erro do autor.
4. **Mais da metade do erro do autor é texto que some:** 56 % são omissões, contra 24 % no BRESSAY. Em 13 das 62
   linhas a leitura sai com menos de 70 % do tamanho da referência.
5. **Achado fora das hipóteses:** as omissões se concentram num terço das linhas, as mais densas. São 20 linhas,
   quase todas de p11 e p14, com caixas mais altas e mais texto. Elas têm **60 % de todo o erro do autor**, e
   79 % desse erro é omissão. Sem elas, o autor fica em **44,7 %**.
6. **Decisão pela regra da spec (só H4 confirmada): nenhum tipo de palavra é atalho.** O caminho segue sendo a
   decisão de dados. As caixas densas são um passo novo a conferir antes (§5).

## 2. Resultados

Leitor R1 (EXP-048, semente 1234). A conferência passou: o CER recalculado a partir das leituras deu 57,75 % no
autor e 23,15 % no BRESSAY, iguais ao EXP-048.

**Erro por classe de palavra da referência:**

| Classe | Autor: mistura | Autor: CER | Autor: parte do erro | Autor: ganho se perfeita | BRESSAY: mistura | BRESSAY: CER | BRESSAY: parte do erro |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| números e símbolos | 3,0 % | 71,1 % | 3,7 % | 2,1 pts | 0,2 % | 32,4 % | 0,2 % |
| curta (1–2 letras) | 6,7 % | 61,4 % | 7,1 % | 4,1 pts | 7,1 % | 25,0 % | 7,7 % |
| comum (3+ letras) | 75,3 % | **62,0 %** | **80,8 %** | 46,7 pts | 78,3 % | **26,3 %** | 88,9 % |
| espaço | 15,0 % | 32,4 % | 8,4 % | 4,9 pts | 14,5 % | 5,2 % | 3,2 % |
| **total** | | **57,8 %** | | | | **23,2 %** | |

* As 162 palavras de 1 ou 2 letras são 30 % das palavras do autor, mas só 6,7 % dos caracteres.
* **Mistura trocada:** 57,7 % (queda de 0,1 ponto).

**Tipo de erro** (parte de todos os erros):

| | Trocas | Omissões | Inserções |
| :--- | ---: | ---: | ---: |
| Autor | 35,8 % | **56,1 %** | 8,1 % |
| BRESSAY | 69,6 % | 24,4 % | 6,0 % |

**Tamanho da leitura ÷ tamanho da referência, por linha:**

| | 1º quartil | Mediana | 3º quartil | Linhas abaixo de 0,7 |
| :--- | ---: | ---: | ---: | ---: |
| Autor (62 linhas) | 0,72 | 0,89 | 1,03 | 13 (21 %) |
| BRESSAY (2.000 linhas) | 0,95 | 0,98 | 1,00 | 17 (0,9 %) |

## 3. Hipóteses

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| **H1** | as palavras curtas explicam uma parte relevante | ganho ≥ 8,7 pontos | **refutada**: 4,1 |
| **H2** | números e símbolos explicam uma parte relevante | ganho ≥ 5 pontos | **refutada**: 2,1 |
| **H3** | o conteúdo (a mistura) explica uma parte relevante | queda ≥ 8,7 pontos | **refutada**: 0,1 |
| **H4** | a distância está na palavra comum | autor ≥ BRESSAY + 25 pontos na classe comum | **confirmada**: 62,0 contra 26,3 (+35,7) |

Pela regra de decisão (só H4 confirmada), **o erro está espalhado pela letra comum.**

## 4. Observação fora das hipóteses: linhas densas

A mudança no tipo de erro (omissões em vez de trocas) não estava prevista. Por isso foi medida uma coisa a mais,
sem hipótese prévia: a **densidade** de cada linha. Densidade aqui é a largura da linha depois de escalada a
48 px de altura, dividida pelo número de caracteres da referência. Nenhuma linha do autor passa de 1.600 px,
então nenhuma é espremida pelo leitor.

| Terço (por densidade) | Linhas | px por caractere | CER | Leitura ÷ referência | Parte do erro | Omissões no erro | Altura da caixa | Caracteres |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Autor, mais denso** | 20 | **8,1** | **72,1 %** | **0,68** | **59,5 %** | **78,9 %** | 40,5 px | 59 |
| Autor, meio | 20 | 12,9 | 41,4 % | 0,96 | 23,3 % | 26,3 % | 29,5 px | 49 |
| Autor, menos denso | 22 | 17,6 | 50,2 % | 1,02 | 17,3 % | 18,0 % | 26,5 px | 25,5 |
| BRESSAY, mais denso | 666 | 10,7 | 25,5 % | 0,95 | 42,6 % | 35,8 % | 25 px | 102 |
| BRESSAY, meio | 666 | 13,2 | 23,6 % | 0,98 | 34,4 % | 16,6 % | 22 px | 90 |
| BRESSAY, menos denso | 668 | 16,7 | 19,3 % | 0,99 | 23,1 % | 14,8 % | 27 px | 77 |

* **De onde vêm as 20 linhas densas:** 12 de p11, 6 de p14, 1 de p10 e 1 de p15. Por página, o CER é: p11
  71,6 %, p14 59,0 %, p15 42,8 % e p10 33,4 %. Os ids das 20 linhas estão em `resultados.json`.
* **O que as distingue:** a caixa é mais alta (40,5 px contra 28,5 px nas outras 42 linhas) e tem mais texto (59
  caracteres contra 45). Mesmo assim, por caractere, a linha fica mais estreita que qualquer terço do BRESSAY.
* **Uma explicação possível, não conferida:** a caixa pode cobrir mais de uma linha escrita, ou ter muito espaço
  acima e abaixo da letra. Ao escalar a caixa para 48 px de altura, a letra fica pequena e o leitor pula
  trechos. Também pode ser só letra apertada. Saber qual das duas exige olhar as caixas, o que este experimento
  não faz.
* **As outras 42 linhas** ficam em 44,7 % de CER, ainda 21,5 pontos acima do BRESSAY. A letra pesa mesmo sem as
  linhas densas.

## 5. Decisão

**Nenhuma receita muda e nenhum tipo de palavra vira alvo.** A medida do autor segue como está.

**Próximos passos possíveis** (decisão do usuário; nada foi iniciado):
1. **Conferir as 20 caixas densas** antes de confiar nelas como medida da letra. O usuário pode abrir as linhas
   listadas em `resultados.json` no anotador e olhar. Também dá para medir sem olhar: contar as faixas de tinta
   em cada caixa e reler as linhas com a caixa justa à tinta (só números). Se as caixas estiverem largas
   demais, a medida do autor muda; se não, fica como está.
2. A decisão de dados do EXP-047: CLUL/FLY, autores da BFL e do BRESSAY, ou coleta de páginas de caderno com
   pessoas conhecidas (Dados-13.G).

## 6. Limites

* **O ganho de uma classe perfeita é aproximado.** Se o leitor acertasse uma classe, o alinhamento mudaria.
* **A repartição segue um caminho de alinhamento fixo** (o desempate do `align` do EXP-031P). Outro caminho de
  mesmo custo moveria poucos erros entre classes vizinhas.
* **"Números e símbolos" não é "fórmulas":** as páginas medidas não têm fórmulas marcadas.
* **Densidade por caractere da referência:** usa o texto como régua. Linhas com texto omitido na referência
  pareceriam menos densas.
* **A observação de densidade não tinha hipótese prévia.** Vale como pista, não como conclusão.
* **Só 62 linhas, 4 páginas e uma semente do R1.** A referência é a 1ª passada; 7 das 12 linhas com 2ª passada
  diferem dela.
