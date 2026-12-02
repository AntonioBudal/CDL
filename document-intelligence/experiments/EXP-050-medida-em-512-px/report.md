# EXP-050 — Relatório: medida em 512 px com a letra de outras pessoas

* **Data:** 2026-12-02 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só medidas, sem texto)
* **Dados:** linhas reduzidas em `D:\Leitorum-DI\trabalho\exp-050\`, fora do Git. Sem treino, sem modelo novo.

## 1. Resumo

1. **O tamanho de 512 px não explica o autor.** Com a receita R1, reduzir as páginas do BRESSAY a 512 px piora
   **4,4 pontos** (23,2 % → 27,5 %), e as fotos do GNHK, reduzidas 4×, pioram **2,0 pontos** (14,6 % → 16,6 %). A
   distância do autor ao BRESSAY é de 34,6 pontos.
2. **E isso com linhas menores que as do autor:** no nível 512, a mediana das linhas é de 18 px no BRESSAY e 23 px no
   GNHK, contra 33 px no autor. O efeito do tamanho sobre o autor deve ser ainda menor.
3. **O autor perde com menos pixels na mesma proporção que os outros:** reduzir as páginas dele de 512 a 384 px
   (33 → 25 px de linha) piora 4,3 pontos; reduzir o BRESSAY de 24 a 18 px piora 4,4. A curva é de alguns pontos,
   não de dezenas.
4. **A piora no BRESSAY ficou perto do limite do H1** (4,4 contra 5 pontos). O tamanho pesa um pouco, mas não é a
   causa da distância.
5. **Decisão pela regra da spec (H1, H2 e H3 refutadas): a medida do autor continua valendo como medida da letra,
   com a marca "512 px".** A distância vem da letra e do conteúdo das páginas.

## 2. Resultados

CER de linha (WER e acentos no BRESSAY). Linhas reduzidas pelo fator que leva a página a 512 ou 384 px no lado
maior (Lanczos, sem ampliar); o texto de referência não muda. O original vem do EXP-031P (C0) e do EXP-048 (R1,
semente 1234). Mesma avaliação do EXP-031P ao EXP-049.

| Leitor | Nível | BRESSAY | WER | Acentos | GNHK | Autor |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| C0 (sem ajuste) | original | 29,9 % | 73,1 % | 76,0 % | 15,1 % | 65,8 % |
| C0 | 512 | 34,8 % | 78,8 % | 79,2 % | 17,7 % | 65,8 % |
| C0 | 384 | 47,3 % | 88,0 % | 85,8 % | 23,2 % | 71,9 % |
| **R1 (receita)** | original | **23,2 %** | 63,2 % | 31,0 % | **14,6 %** | **57,8 %** |
| R1 | 512 | 27,5 % | 70,2 % | 36,1 % | 16,6 % | 57,8 % |
| R1 | 384 | 37,3 % | 80,4 % | 46,8 % | 21,2 % | 62,0 % |

**Piora em relação ao original**, em pontos:

| Leitor | Nível | BRESSAY | GNHK | Autor |
| :--- | :--- | ---: | ---: | ---: |
| C0 | 512 | +4,9 | +2,5 | 0 (não reduzido) |
| C0 | 384 | +17,3 | +8,0 | +6,1 |
| R1 | 512 | **+4,4** | **+2,0** | 0 (não reduzido) |
| R1 | 384 | +14,1 | +6,6 | +4,3 |

**Tamanho das linhas** (altura mediana; fração de linhas reduzidas):

| Conjunto | Original | 512 | 384 |
| :--- | ---: | ---: | ---: |
| BRESSAY (lado maior mediano da página: 628 px) | 24 px | 18 px (89 %) | 14 px (100 %) |
| GNHK (2.048 px) | 85 px | 23 px (100 %) | 17 px (100 %) |
| Autor (512 px) | 33 px | 33 px (0 %) | 25 px (100 %) |

**Conferência:** no nível 512 as linhas do autor não mudam, e o R1 dá 57,75 %, o mesmo do EXP-048. O caminho da
avaliação está certo.

**Custo:** quatro avaliações de ~15 min cada, em CPU, uma por vez. Sem treino nem ciclo no catálogo.

## 3. Hipóteses

Todas com o R1, no nível 512.

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| **H1** | o tamanho de 512 px pesa no português | piora no BRESSAY ≥ 5 pontos | **refutada**: +4,4 |
| **H2** | o tamanho explica a maior parte da distância do autor | piora no BRESSAY ≥ 17 pontos | **refutada**: +4,4 |
| **H3** | reduzir uma foto a 512 px pesa | piora no GNHK ≥ 5 pontos | **refutada**: +2,0 |

Pela regra de decisão (H1 e H3 refutadas), **o tamanho não explica o autor.**

## 4. O que isso quer dizer

* **A medida do autor mede a letra e o conteúdo, não a resolução.** O que separa o autor do BRESSAY são 30 pontos
  ou mais que não vêm do tamanho. O EXP-027 já apontava candidatos: fórmulas (12–16 % do erro) e palavras de 1
  ou 2 letras (18 % das palavras erradas); nenhum deles foi tratado por receita alguma.
* **O tamanho pesa cada vez mais quando a linha encolhe.** De 33 para 25 px o autor perde 4 pontos; de 24 para 18
  px o BRESSAY perde 4; de 24 para 14 px, 14. Abaixo de ~20 px o leitor começa a errar bem mais.
* **A receita também resiste melhor à redução** que o leitor sem ajuste (+4,4 contra +4,9 no BRESSAY a 512; +14,1
  contra +17,3 a 384), mas a diferença é pequena.
* **O caminho para o autor continua sendo dados parecidos com as páginas dele:** caderno de estudo, com fórmulas,
  de várias pessoas. É a decisão de dados que já está com o usuário.

## 5. Decisão

**A medida do autor segue como está (62 linhas, marca "512 px"), lida como medida da letra.** Nenhuma receita muda.

**Próximos passos possíveis** (decisão do usuário; nada foi iniciado):
1. A decisão de dados do EXP-047: CLUL/FLY, autores da BFL e do BRESSAY, ou coleta de páginas de caderno com
   pessoas conhecidas (Dados-13.G).
2. Medir quanto do erro do autor vem das fórmulas e das palavras curtas, linha a linha, nas 62 linhas (só
   números).

## 6. Limites

* **O filtro das fotos do autor é desconhecido.** Lanczos é o filtro comum de exportação; outro filtro poderia
  piorar um pouco mais.
* **Só a resolução foi simulada.** Desfoque, sombra e perspectiva de uma foto de celular não entram aqui (EXP-019 e
  EXP-021 trataram disso).
* **Uma semente do R1.** As duas diferem 0,04 ponto no BRESSAY original.
* **As páginas do autor são poucas** (62 linhas).
