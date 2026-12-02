# EXP-050 — Medida em 512 px com a letra de outras pessoas

* **Criado em:** 2026-12-01
* **Status:** `DONE` (aprovado pelo usuário em 2026-12-01: "Aprovo, executar"; concluído em 2026-12-02, [report](./report.md))
* **Origem:** próximo passo 1 do [EXP-049](../EXP-049-treino-longo-taxa-nova/report.md), §5, e 2 do
  [EXP-048](../EXP-048-g1-taxa-menor/report.md), §5
* **Depende de:** EXP-048 (modelo R1 da receita), EXP-031P (leitor sem ajuste C0 e conjuntos de medida) ·
  **Decide:** como ler a medida do autor daqui em diante

---

## 1. Pergunta

As 62 linhas do autor erram 57,9 % com a receita R1, contra 23,2 % no BRESSAY. Nada do que mudou o BRESSAY
(dados, taxa, duração) mexeu no autor. As fotos do autor só existem em 512 px no lado maior (as originais se
perderam).

**Quanto dessa distância de 34,6 pontos vem só do tamanho da imagem?** Para responder, a letra de outras pessoas
passa pelo mesmo tamanho: as páginas do BRESSAY e as fotos do GNHK são reduzidas a 512 px no lado maior e medidas
com o mesmo leitor.

O que já se sabe (só medidas de tamanho, sem conteúdo):

| Conjunto | Lado maior da página | Altura mediana da linha |
| :--- | ---: | ---: |
| Autor (fotos) | 512 px | 33 px (caixas de 22 a 36 px por página) |
| BRESSAY teste (digitalizações) | 450 a 1.770 px, mediana 628 | 24 px |
| GNHK teste (fotos de trabalho) | 2.048 px | 86 px |

As linhas do BRESSAY já são **menores** que as do autor e o leitor erra 23 % nelas. Isso sugere que o número de
pixels sozinho não explica o autor, mas não mede o efeito de reduzir uma foto. O GNHK, reduzido 4×, mede isso.

## 2. Condições

Sem treino. Dois leitores, já prontos:
* **C0:** o leitor sem ajuste (EXP-031P);
* **R1:** a receita atual (lista G1, taxa 2,5e-5, 392 passos, semente 1234; EXP-048). A semente 4321 não é
  avaliada: as duas diferem 0,04 ponto no BRESSAY.

Três tamanhos para os três conjuntos de medida:

| Nível | O que muda |
| :--- | :--- |
| **original** | nada; números já medidos no EXP-031P (C0) e no EXP-048 (R1) |
| **512** | cada linha é reduzida pelo fator que leva a página dela a 512 px no lado maior; o autor não muda |
| **384** | o mesmo com 384 px; o autor também é reduzido (fator 0,75) |

* A redução usa o mesmo fator da página da linha: é o mesmo que reduzir a página e depois recortar.
* **Nenhuma linha é ampliada:** página com lado maior abaixo do alvo fica como está.
* O nível 384 mostra a curva e dá ao autor uma medida de quanto ele próprio perde com menos pixels.

## 3. Onde se mede

As mesmas medidas do EXP-031P ao EXP-049, sem mudança no texto de referência: BRESSAY teste (2.000 linhas), GNHK
teste (1.918 linhas) e as 62 linhas do autor. CER, WER e erro nas letras acentuadas (no BRESSAY). Para cada nível
também ficam registradas a altura mediana das linhas e a fração de linhas reduzidas.

## 4. Hipóteses

Todas com o R1. A **piora** é o CER no nível 512 menos o CER original, em pontos.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o tamanho de 512 px pesa no português | piora no BRESSAY ≥ 5 pontos |
| **H2** | o tamanho explica a maior parte da distância do autor | piora no BRESSAY ≥ 17 pontos (metade dos 34,6) |
| **H3** | reduzir uma foto a 512 px pesa | piora no GNHK ≥ 5 pontos |

**Regra de decisão:**
* **H2 confirmada:** a medida do autor passa a ser lida como medida da resolução, não da letra. Próximo passo
  proposto: ensinar o leitor com linhas reduzidas (spec própria).
* **H1 ou H3 confirmada, H2 refutada:** o tamanho explica uma parte. O relatório mostra quanto, e a medida do autor
  continua, com a parte do tamanho descontada na leitura.
* **H1 e H3 refutadas:** o tamanho não explica o autor. A distância vem da letra e do conteúdo das páginas, e a
  medida do autor continua valendo como medida da letra, com a marca "512 px".

**Cuidado na leitura:** no nível 512 as linhas do BRESSAY e do GNHK ficam menores que as do autor. Se elas
piorarem muito, a piora no autor é no máximo essa, não igual a ela.

## 5. Regras

* Nenhum treino, nenhum dado novo, nenhum ciclo no catálogo.
* As linhas reduzidas são cópias em `D:\Leitorum-DI\trabalho\exp-050\`, fora do Git. Os originais não mudam.
* Nenhuma imagem, recorte ou transcrição do BRESSAY, do GNHK ou do autor vai para o Git, para relatórios ou para o
  chat. Só números.
* Tudo local, em CPU, com espera de RAM livre.
