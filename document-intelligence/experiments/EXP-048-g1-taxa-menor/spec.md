# EXP-048 — A receita G1 com metade da taxa

* **Criado em:** 2026-11-29
* **Status:** `DONE` (aprovado pelo usuário em 2026-11-29: "Aprovo, executar"; concluído no mesmo dia, [report](./report.md))
* **Etapa:** E3.1c da [estratégia de dados v3](../../docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)
  (próximo passo 1 do [EXP-045](../EXP-045-bfl-sem-perder-o-ingles/report.md), §6)
* **Depende de:** EXP-045 (lista e modelo G1, régua), EXP-047 (ruído entre sementes) · **Decide:** a taxa de
  aprendizado da receita do leitor geral

---

## 1. Pergunta

A receita G1 (BFL 6 mil + GNHK de treino 2 mil, taxa 5e-5) passa na régua: BRESSAY 23,3 %, GNHK 15,0 %. Mas
perde, em relação ao D2 (só BFL), nos acentos (32 % → 37 %) e nas páginas do autor (53,1 % → 58,1 %).

No EXP-045, a metade da taxa (G3, lista do D2, 2,5e-5) deu os melhores acentos (30,8 %) e reduziu o esquecimento
do inglês à metade. Sem o GNHK na lista, porém, o GNHK ainda passou do limite. A combinação das duas coisas, a
lista do G1 com a taxa menor, não foi testada.

**A lista do G1 com taxa 2,5e-5 recupera os acentos e as páginas do autor sem perder a régua?**

A expectativa é modesta. Do D2 para o G3, a taxa menor melhorou os acentos em só 1,3 ponto e **piorou** o autor em
2,7. O experimento existe porque é barato (só treino, nenhum dado novo) e decide a taxa antes de qualquer escala.

## 2. Condições

Receita do EXP-045: ajuste fino do PP-OCRv6 small, 392 passos de 16 linhas, margem 640 px, modelo final. **A
mesma lista do G1** (8 mil linhas, run-0011) em todas as condições.

| Condição | Taxa | Sementes | Treinos novos |
| :--- | ---: | :--- | ---: |
| **G1** | 5e-5 | 1234 (EXP-045, reaproveitada) e **4321** (nova) | 1 |
| **R1** | **2,5e-5** | 1234 e 4321 | 2 |

O EXP-047 mediu 2,0 pontos de diferença entre sementes no BRESSAY, e o EXP-045 mediu 2,0 pontos no autor. As
diferenças que este experimento procura são desse tamanho. Por isso **cada condição tem duas sementes e vale a
média**, inclusive o G1, que até agora tinha uma só.

## 3. Onde se mede

As mesmas medidas do EXP-031P ao EXP-047, sem mudança: BRESSAY teste (2.000 linhas), GNHK teste (1.918 linhas) e
as 62 linhas do autor (512 px). Medidas: CER, WER e erro nas letras acentuadas (no BRESSAY).

## 4. Hipóteses

Limites da regra: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2). Todas as comparações usam a média das
duas sementes.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | a taxa menor mantém a régua | R1 passa na regra |
| **H2** | a taxa menor recupera os acentos | acentos(R1) ≤ acentos(G1) − 3 pontos |
| **H3** | a taxa menor recupera o autor | autor(R1) ≤ autor(G1) − 2 pontos |
| **H4** | a taxa menor não custa no português | BRESSAY(R1) ≤ BRESSAY(G1) + 1 ponto |

**Regra de decisão:**

* **H1, H4 e (H2 ou H3):** a receita do leitor geral passa a usar a taxa 2,5e-5. Continua `EXPERIMENT_ONLY` por
  causa da BFL.
* **Qualquer outro caso:** a receita fica com 5e-5, como está.

**Ruído:** como cada condição já tem duas sementes, não há repetição extra. O relatório mostra a diferença entre
as sementes de cada condição. Uma diferença decisiva menor que essa diferença é registrada como "dentro do
ruído", mas a regra pré-registrada decide do mesmo jeito.

## 5. Regras

* Dados de treino **só pelo catálogo**. Cada treino é um ciclo `experimento` com os itens exatos do run-0011.
* Nenhum dado novo é coletado.
* Nenhuma imagem, recorte ou transcrição da BFL, do GNHK ou do BRESSAY vai para o Git, para relatórios ou para o
  chat.
* Tudo local, em CPU, retomável e com espera de RAM livre.
* Nenhum modelo deste experimento vai ao produto.
