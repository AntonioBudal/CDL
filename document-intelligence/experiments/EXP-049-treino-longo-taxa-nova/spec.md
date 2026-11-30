# EXP-049 — Treino mais longo com a taxa nova

* **Criado em:** 2026-11-29
* **Status:** `DONE` (aprovado pelo usuário em 2026-11-29: "Aprovo, executar"; concluído em 2026-11-30, [report](./report.md))
* **Etapa:** E3.1d da [estratégia de dados v3](../../docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)
  (próximo passo 1 do [EXP-048](../EXP-048-g1-taxa-menor/report.md), §5)
* **Depende de:** EXP-048 (receita R1: lista G1, taxa 2,5e-5), EXP-044 (D4, treino 4× com outra lista) ·
  **Decide:** o número de passos da receita do leitor geral

---

## 1. Pergunta

A receita R1 (lista G1 com 8 mil linhas, taxa 2,5e-5, 392 passos de 16) vê 6.272 linhas, menos de uma passada
pela lista. Dá BRESSAY 23,2 %, GNHK 14,5 % e autor 57,9 % (média de duas sementes).

**Treinar 2, 3 ou 4 vezes mais, com a mesma lista e a mesma taxa, melhora o português sem perder o inglês em
foto?**

O que se sabe:
* No EXP-044, 4× os passos com a lista errada (latino moderno + sintético, taxa 5e-5) não mudou o BRESSAY, decorou
  a lista (perda final 0,20) e piorou o GNHK para 20,5 %.
* A lista do G1 é a que ensina. Com taxa menor, o esquecimento caiu (GNHK 14,5 %, abaixo do leitor sem treino).
  Sobra margem de 2,6 pontos até o limite do GNHK.

## 2. Condições

Mesma lista (run-0011 do EXP-045), mesma taxa (2,5e-5), margem 640 px. A taxa é constante, sem agendamento. Por
isso o modelo no passo 784 de um treino longo é o mesmo de um treino de 784 passos. **Um treino de 1.568 passos
por semente** dá todas as durações, com uma cópia do modelo a cada 392 passos.

| Condição | Passos | Passadas pela lista | Sementes |
| :--- | ---: | ---: | :--- |
| **R1** | 392 | 0,8 | 1234 e 4321 (EXP-048, reaproveitadas) |
| **T2** | 784 | 1,6 | 1234 e 4321 |
| **T3** | 1.176 | 2,4 | 1234 e 4321 |
| **T4** | 1.568 | 3,1 | 1234 e 4321 |

* A cópia do passo 392 da semente 1234 é avaliada também, como **conferência**: tem de repetir o R1 do EXP-048
  (BRESSAY 23,2 %) a menos de 0,3 ponto. Se não repetir, o atalho de uma cópia por duração não vale e o
  experimento para.
* Cada condição tem duas sementes e vale a média, como no EXP-048.

## 3. Onde se mede

As mesmas medidas do EXP-031P ao EXP-048, sem mudança: BRESSAY teste (2.000 linhas), GNHK teste (1.918 linhas) e
as 62 linhas do autor (512 px). Medidas: CER, WER e erro nas letras acentuadas (no BRESSAY). A perda de treino de
cada cópia fica registrada para ver se o modelo decora a lista.

## 4. Hipóteses

Limites da regra: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2). Todas as comparações usam a média das
duas sementes, contra o R1 (BRESSAY 23,2 %, autor 57,9 %).

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | treinar mais ensina mais português | alguma de T2, T3, T4 passa na regra **e** tem BRESSAY ≤ R1 − 1 ponto (≤ 22,2 %) |
| **H2** | a taxa nova segura o inglês mesmo no treino longo | GNHK(T4) ≤ 17,1 % |
| **H3** | treinar mais ajuda as páginas do autor | a condição escolhida pelo H1 tem autor ≤ R1 − 2 pontos (≤ 55,9 %) |

**Regra de decisão:**

* **H1 confirmada:** a receita passa a usar o **menor** número de passos que satisfaz o H1. Cada treino da receita
  fica mais caro na mesma proporção (~1 h por 392 passos em CPU).
* **H1 refutada:** a receita fica com 392 passos. Treino mais longo não é a alavanca com estes dados.

**Ruído:** como cada condição tem duas sementes, não há repetição extra. O relatório mostra a diferença entre
sementes de cada condição. Uma diferença decisiva menor que ela é registrada como "dentro do ruído", mas a regra
pré-registrada decide do mesmo jeito.

## 5. Regras

* Dados de treino **só pelo catálogo**. Cada treino é um ciclo `experimento` com os itens exatos do run-0011.
* Nenhum dado novo é coletado.
* Nenhuma imagem, recorte ou transcrição da BFL, do GNHK ou do BRESSAY vai para o Git, para relatórios ou para o
  chat.
* Tudo local, em CPU, retomável e com espera de RAM livre.
* Nenhum modelo deste experimento vai ao produto.
