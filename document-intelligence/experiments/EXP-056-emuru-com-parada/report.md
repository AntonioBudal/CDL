# EXP-056 — Relatório: Emuru com a parada corrigida

* **Data:** 2026-12-07
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**A parada foi corrigida, e o traço do Emuru ensina mais que as fontes, mas não substitui o português real.**

* **Piloto:** passou nos três portões. Linhas ilegíveis caíram de 27,5 % (EXP-055) para 16,3 %, e só 4 de 80
  frases não pararam em nenhuma das 3 tentativas.
* **H1 confirmada:** no BRESSAY, o E1 (Emuru) fica 3,9 pontos abaixo do F1 (fontes), na média de duas sementes
  (28,7 % contra 32,6 %).
* **H2 refutada:** o E1 fica em 28,7 % no BRESSAY, acima do limite de 27,0 %. É só 1,2 ponto melhor que o leitor
  sem treino (29,9 %) e bem pior que a receita com português real R1 (23,2 %).
* **H3 refutada:** acentos do E1 em 67,6 %, acima de 50 % (C0 76 %, R1 32,6 %).
* **Decisão** (regra do EXP-055, escrita antes): com a H2 refutada, **o caminho gerador fecha**. O sintético, por
  fontes ou pelo Emuru, não substitui português real nesta receita.

## 2. Piloto

80 frases novas (semente `exp-056`), 40 com acento e 40 sem. Estilos: 468 fotos do GNHK de treino, uma linha
por foto entre 384 e 768 px. Teto de fatias pelo tamanho da frase e até 2 tentativas a mais com outro estilo.

| # | Portão | Medida | Critério | Resultado |
| :--- | :--- | ---: | :--- | :--- |
| **P1** | memória | pico de 3,52 GB | ≤ 5 GB | passa |
| **P2** | tempo | mediana de 13,5 s por frase, tentativas somadas | ≤ 18 s para N = 6.000 | passa (N = 6.000) |
| **P3** | legibilidade | CER do C0 24,9 %; falha 16,3 % | ≤ 50 % e ≤ 20 % | passa |

EXP-055, para comparar: CER 46,1 % e falha 27,5 %.

| Grupo | Frases | CER mediano | Falhas |
| :--- | ---: | ---: | ---: |
| parou na 1ª tentativa | 62 | 11,0 % | 8 |
| parou com nova tentativa | 14 | 8,0 % | 1 |
| não parou em nenhuma | 4 | 100 % | 4 |
| com acento | 40 | 11,6 % | 4 |
| sem acento | 40 | 8,2 % | 9 |

* **A nova tentativa funciona:** das 18 frases que não pararam na 1ª, 14 pararam depois (10 na 2ª, 4 na 3ª), e
  escrevem tão bem quanto as outras.
* **O efeito dos acentos no EXP-055 vinha dos estilos curtos:** com estilos longos, frases com e sem acento têm
  CER parecido, e as com acento falham menos.

## 3. Geração e filtro

| Medida | Valor |
| :--- | ---: |
| frases | 6.000 |
| não pararam em nenhuma tentativa | 139 (2,3 %) |
| precisaram de nova tentativa | 1.717 (28,6 %) |
| mediana por frase | 13,9 s |
| tempo total | 30,4 h |
| pico de memória | 3,50 GB |
| CER do C0 nas 6.000 linhas limpas | 32,1 % |
| tiradas do E1 pelo filtro (CER > 80 % ou sem parada) | 880 (14,7 %) |
| **linhas do E1** | **5.120** (+ 2.000 GNHK = 7.120) |
| **linhas do F1** | **6.000** (+ 2.000 GNHK = 8.000) |

O F1 tem as mesmas 6.000 frases, com a mesma degradação; o E1 ficou com 880 a menos.

## 4. Treino e medida

Receita R1: 392 passos × 16, taxa 2,5e-5, margem 640. A H1 ficou a 0,9 ponto do limite na semente 1234, então E1
e F1 repetiram com a semente 4321, como manda a spec. A decisão usa a média.

| Condição | BRESSAY | WER | Acentos | GNHK | Autor (A2) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| C0 (sem treino) | 29,9 % | — | 76 % | 15,1 % | 58,9 % |
| R1 (português real, EXP-048) | 23,2 % | — | 32,6 % | 14,5 % | 51,3 % |
| E1, semente 1234 | 28,7 % | 72,3 % | 65,4 % | 14,1 % | 56,3 % |
| E1, semente 4321 | 28,6 % | 72,2 % | 69,8 % | 13,8 % | 54,7 % |
| F1, semente 1234 | 31,6 % | 74,6 % | 72,4 % | 13,7 % | 62,5 % |
| F1, semente 4321 | 33,5 % | 75,9 % | 79,6 % | 14,0 % | 59,3 % |
| **E1 (média)** | **28,7 %** | 72,2 % | **67,6 %** | **13,9 %** | **55,5 %** |
| **F1 (média)** | **32,6 %** | 75,3 % | **76,0 %** | **13,8 %** | **60,9 %** |

## 5. Hipóteses

| # | Hipótese | Critério | Medida | Resultado |
| :--- | :--- | :--- | ---: | :--- |
| **H1** | o traço do Emuru ensina mais que as fontes | E1 ≤ F1 − 2,0 pontos no BRESSAY | ganho de 3,9 pontos | **confirmada** |
| **H2** | uma receita só `APPROVED` ajuda de verdade | BRESSAY ≤ 27,0 % e GNHK ≤ 15,1 % | 28,7 % e 13,9 % | **refutada** (BRESSAY) |
| **H3** | os acentos aprendidos se mantêm | acentos ≤ 50 % | 67,6 % | **refutada** |

* **O autor** (só descreve): o E1 fica em 55,5 %, entre o C0 (58,9 %) e o R1 (51,3 %). O F1 piora o C0 (60,9 %).
* **O que o Emuru acrescenta:** com 880 linhas a menos, o E1 supera o F1 em tudo que é português (BRESSAY,
  acentos e autor). As fontes chegam a piorar o leitor sem treino no BRESSAY (32,6 % contra 29,9 %).
* **O que falta:** o E1 recupera só 1,2 dos 6,7 pontos que o português real (R1) ganha sobre o C0 no BRESSAY, e
  pouco dos acentos (76 % → 67,6 %, contra 32,6 % do R1). Os acentos não podem ser separados aqui entre o
  gerador e o leitor: o C0 que filtra e avalia também erra 76 % deles.

## 6. Decisão

Pela regra do EXP-055: **H2 refutada → o sintético não substitui o português real nesta receita, e o caminho
gerador fecha.** A ressalva da regra ("salvo falha visível do gerador") não se aplica: a parada, que era a falha
do EXP-055, foi corrigida (2,3 % sem parada), e as linhas que sobram são legíveis para o C0.

O que fica para a decisão de dados, com o usuário: a única coisa que moveu o BRESSAY e os acentos até agora foi
português manuscrito real (R1). Linhas do Emuru valem mais que fontes, se algum dia o sintético voltar a ser
usado, por exemplo para completar uma base real pequena.

## 7. Desvios do plano

1. **Nova tentativa também com linha vazia.** A spec previa nova tentativa só quando o gerador não parava. O
   código também tenta de novo quando ele para mas devolve menos de 8 px, porque uma linha vazia contaria como
   falha do mesmo jeito. Nas 6.000 frases, as 139 sem linha são exatamente as que não pararam.
2. **Tempo maior que o previsto.** O P2 usa a mediana (13,5 s no piloto), mas a média pesou mais: a geração
   levou 30,4 h, não 22,5 h. A regra do portão não mudou.
3. **Duas interrupções sem efeito no resultado.** Uma suspensão do computador (pedida pelo menu Iniciar, às
   03:39 de 2026-12-06) e uma pausa pedida pelo usuário. A geração é retomável e continuou de onde parou.
4. **Ids das listas.** O `render` do EXP-055 grava ids `exp055-…`. O invólucro (`steps.py`) os troca por
   `exp056-…` antes do preparo.

## 8. Regras seguidas

* Nada novo foi baixado. A cópia do Emuru é a do EXP-055, com os hashes conferidos antes de carregar, e sem rede.
* Nenhuma imagem, recorte ou transcrição (GNHK, BRESSAY, autor, linhas geradas) foi para o Git, para relatórios
  ou para o chat. Só números e ids.
* A letra do autor nunca foi estilo.
* **Catálogo:**
  * ciclos `run-0022` (E1) e `run-0023` (F1), semente 1234;
  * ciclos `run-0024` (E1-s4321) e `run-0025` (F1-s4321).
* **Dados no D: (`D:\Leitorum-DI\trabalho\exp-056\`):** frases, estilos, linhas limpas e degradadas, listas,
  medidas e logs. Leitores em `D:\Leitorum-DI\modelos\exp-056\`.
