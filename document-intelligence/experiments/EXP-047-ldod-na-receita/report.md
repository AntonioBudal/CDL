# EXP-047 — Relatório: LdoD na receita

* **Data:** 2026-11-28 a 2026-11-29 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só medidas, sem texto)
* **Dados e modelos:** `D:\Leitorum-DI\` (catálogo, fac-símiles, listas, modelos de experimento), fora do Git.
  Nenhum modelo deste experimento vai ao produto.

## 1. Resumo

1. **O LdoD não entra na receita.** As três hipóteses foram refutadas. Uma mão só, com rótulos mais ruidosos que
   os da BFL, não substitui muitas mãos.
2. **Trocar BFL por LdoD custa no português.** O L1 (BFL 4.836 + LdoD 1.164 + GNHK 2.000) passa na regra pela
   média das duas sementes: BRESSAY **26,1 %**, GNHK 15,2 %. Mas fica 2,8 pontos atrás do G1 (23,3 %), acima do
   limite de 24,8 % do H1. Na mesma semente do G1, o L1 dá 25,1 %, pior até que o G2 (23,9 %), que tinha menos
   BFL. O LdoD não só deixa de ajudar: parece atrapalhar.
3. **Só com dados `APPROVED` o leitor piora.** O L2 (LdoD 1.164 + GNHK 388) leva o BRESSAY a **33,7 %**, pior que
   o leitor sem treino (29,9 %). Os acentos melhoram (76 % → 58 %), mas o resto se perde. O GNHK fica em 16,2 % e o
   autor não muda (65,7 %).
4. **O LdoD rende um terço do esperado.** Foram 1.165 linhas, contra ~3.200 estimadas no EXP-046. A amostra do
   EXP-046 tinha uma carta limpa e uma página datilografada que inflaram a taxa de aproveitamento.

## 2. Resultados

CER de linha (WER e acentos no BRESSAY). Receita do EXP-045: ajuste fino do PP-OCRv6 small, 392 passos de 16
linhas, taxa 5e-5, margem 640 px, modelo final. Mesmas medidas do EXP-031P, do EXP-044 e do EXP-045.

| Condição | Dados | Semente | BRESSAY | WER | Acentos | GNHK | Autor | Regra |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| C0 | nenhum (EXP-031P) | — | 29,9 % | 73,1 % | 76,0 % | 15,1 % | 65,8 % | — |
| G1 | BFL 6.000 + GNHK 2.000 (EXP-045) | 1234 | **23,3 %** | 62,9 % | 36,6 % | 15,0 % | 58,1 % | sim |
| L1 | BFL 4.836 + LdoD 1.164 + GNHK 2.000 | 1234 | 25,1 % | 64,7 % | 32,9 % | 14,8 % | 56,8 % | sim |
| L1 | a mesma lista | 4321 | 27,1 % | 67,7 % | 38,4 % | 15,5 % | 60,2 % | não (BRESSAY) |
| **L1, média** | | | **26,1 %** | 66,2 % | 35,6 % | 15,2 % | 58,5 % | **sim** |
| **L2** | LdoD 1.164 + GNHK 388 (todo `APPROVED`) | 1234 | **33,7 %** | 75,1 % | 57,9 % | 16,2 % | 65,7 % | não (BRESSAY) |

Limites: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2). H1 também exige BRESSAY ≤ 24,8 % (G1 + 1,5).

**Ruído.** Com a semente 1234, o L1 ficou a 0,3 ponto do limite do H1, então pela spec foi repetido com a semente
4321, e vale a média. A diferença entre as duas sementes foi de 2,0 pontos no BRESSAY, mais que os 1,4 do EXP-031P.
Sozinha, a semente 4321 não passaria na regra (27,1 % > 26,9 %). O L2 fica a 6,8 pontos do limite do BRESSAY e
não precisou de repetição.

**Treino.** De ~50 a ~100 min por condição em CPU, um por vez, com espera de memória livre. Cada lista é um ciclo
`experimento` no catálogo: run-0014 (L1), run-0015 (L2) e run-0016 (L1 com a semente 4321, mesmos itens).

**Diferença de desenho no L2.** O LdoD rendeu menos que o previsto, então a lista do L2 tem 1.552 linhas, não
~4 mil. Em 6.272 linhas vistas, cada linha passa ~4 vezes, contra ~0,8 nas listas de 8 mil. Parte da perda do L2
pode ser decoreba de uma mão só. Uma lista maior não existe: é todo o LdoD aproveitável.

## 3. Hipóteses

| # | Hipótese | Resultado |
| :--- | :--- | :--- |
| **H1** | trocar metade da BFL pelo LdoD custa pouco: L1 passa e BRESSAY(L1) ≤ 24,8 % | **refutada**: passa na regra, mas 26,1 % na média |
| **H2** | o LdoD sozinho já dá uma receita `APPROVED` que passa | **refutada**: BRESSAY 33,7 %, pior que sem treino |
| **H3** | o filtro de datilografado funciona: ≤ 1 datilografada e ≤ 2 rótulos errados em 50 | **refutada** pelos rótulos: 0 datilografadas, 3 rótulos com problema |

A regra de decisão da spec para "nem H1 nem H2": o LdoD não entra na receita, e a decisão de dados volta ao
usuário.

## 4. A fonte

### Coleta

* **440 documentos** marcados como manuscrito com fac-símile na lista do arquivo. Deles, 412 entraram, com
  **750 páginas**.
* Saíram 22 documentos com número de páginas transcritas diferente do de fac-símiles, 3 com fac-símile listado
  mas ausente (404) e 3 sem identificador da transcrição.
* Downloads pelo PowerShell, com pausa de 0,5 s, só por endereços públicos. A verificação de certificado nunca
  foi desligada. As edições críticas não foram usadas.

### Páginas datilografadas

* O filtro pelo CER do leitor atual (limite 0,25, calibrado no EXP-046) tirou **35 páginas**.
* As 19 páginas entre 0,15 e 0,35 foram conferidas em miniaturas. Nessa faixa, o CER não separa os dois
  grupos: datilografadas e manuscritas aparecem misturadas.
* Por isso, pela alternativa do plano, as **379 páginas** que tinham linhas aceitas foram conferidas a olho. Saíram
  **20 páginas** com corpo datilografado ou impresso (173 linhas). Cabeçalhos impressos de papel timbrado e de
  diário ficaram, porque a linha manuscrita ao lado é útil.

### Alinhamento

Método da BFL, sem mudança: alinhamento da página inteira, ligação de cada linha detectada a uma linha limpa da
transcrição, CER ≤ 0,45 e ≥ 3 palavras.

| Etapa | Linhas | Parte |
| :--- | ---: | ---: |
| detectadas (695 páginas) | 13.671 | 100 % |
| palavra partida entre linhas | 5.260 | 38 % |
| sem linha limpa (riscado, acréscimo ou substituição) | 5.220 | 38 % |
| CER alto ou curta | 2.026 | 15 % |
| **aceitas** | **1.165** | **8,5 %** |

A BFL aproveita 65 %, e a amostra do EXP-046 tinha dado 27,5 %. Os autógrafos de Pessoa são rascunhos: muito
riscado, entrelinha e palavra partida. Uma linha entrou na lista e outra ficou de fora por ter caractere fora do
dicionário do leitor (1.164 na lista).

### Conferência a olho (H3)

50 linhas sorteadas do que foi ingerido, vistas em folhas de recortes no D: (nada vai ao chat nem ao Git):

* **0 datilografadas.** A exclusão a olho funcionou.
* **3 rótulos com problema (6 %):**
  * um recorte que pega parte da linha vizinha;
  * uma palavra riscada na imagem que ficou no rótulo;
  * uma linha com rabiscos sobre as palavras, de leitura incerta.
* 1 caso pequeno: um sinal no começo da linha que não está no rótulo.

A BFL tinha ~2 % de rótulos errados no EXP-044. O ruído do LdoD vem do que é rascunho, e o filtro de datilografado
não resolve isso.

## 5. O que isso quer dizer

* **O ganho vem de ver muitas mãos.** A BFL tem 309 pessoas copiando o mesmo texto. O LdoD tem uma pessoa, com
  letra muito própria, em rascunho. Trocar 1.164 linhas da BFL por linhas do LdoD piora o BRESSAY, enquanto tirar
  2 mil linhas da BFL sem pôr nada no lugar (G2, EXP-045) quase não custa.
* **Os acentos aprendem com qualquer português.** No L2, mesmo uma mão só tira 18 pontos do erro de acentos. O
  resto da leitura piora. Isso combina com o sintético do EXP-031P, que também ensinava acentos sem melhorar o
  CER.
* **Uma receita só `APPROVED` não existe hoje.** As fontes `APPROVED` em português são o LdoD (uma pessoa), a
  TraPrInq (histórica; não ajuda, EXP-044) e o iForal (medieval). Nenhuma leva o leitor ao nível da BFL.
* **O ruído de semente é maior com dados mistos.** São 2,0 pontos entre sementes no L1. Diferenças de 1 a 2 pontos
  entre receitas não decidem nada com uma semente só.

## 6. Decisão

**O LdoD fica fora da receita do leitor geral.** A receita continua sendo a G1 (BFL 75 % + GNHK de treino 25 %),
`EXPERIMENT_ONLY` por causa da BFL. As linhas do LdoD ficam no catálogo como `APPROVED`, disponíveis para
experimentos futuros (por exemplo, como teste de mão nunca vista), mas fora do treino.

**A decisão de dados volta ao usuário.** Os caminhos que restam, todos dependentes dele:
1. resposta do CLUL sobre o FLY (572 pessoas no projeto, CC BY-NC-ND), com a pergunta descrita no EXP-046, §5;
2. resposta dos autores da BFL e do BRESSAY sobre a licença (rascunho no Apêndice A da estratégia v3);
3. coleta com pessoas conhecidas (kit de coleta do roadmap v3, termo de consentimento e ids anônimos).

## 7. Limites

* **Uma fonte, uma mão.** O resultado diz que o LdoD não ajuda. Não diz que uma fonte de muitas mãos com licença
  aberta não ajudaria.
* **A lista do L2 é pequena** (1.552 linhas, ~4 passadas). Com mais linhas de uma mão, a decoreba poderia ser
  menor, mas não há mais LdoD aproveitável.
* **Duas sementes só no L1.** O L2 e o G1 têm uma semente cada. A refutação do H2 tem margem grande (6,8 pontos);
  a do H1 (1,3 ponto acima do limite na média) está perto do ruído entre sementes.
* **GNHK teste não é domínio nunca visto**, como no EXP-045, porque o GNHK de treino está nas listas.
* **As páginas do autor são poucas** (62 linhas) e de 512 px.
