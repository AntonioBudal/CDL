# EXP-045 — Dá para manter o ganho da BFL sem perder o inglês em foto?

* **Criado em:** 2026-11-24
* **Status:** `DONE` (aprovado pelo usuário em 2026-11-24; [relatório](./report.md))
* **Etapa:** E3.1, continuação, da [estratégia de dados v3](../../docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)
* **Depende de:** EXP-044 (BFL no catálogo, régua e condição D2), EXP-031P (régua e C0) · **Decide:** a receita
  de dados do leitor geral, que segue para a E4' e o EXP-033G

---

## 1. Pergunta

No EXP-044, 8 mil linhas da BFL levaram o BRESSAY de 29,9 % para 23,0 %, mas pioraram o GNHK de 15,1 % para
20,5 %. Pela regra, a piora no GNHK não pode passar de 2 pontos. Todo treino até aqui piorou o GNHK: o ajuste
empurra o leitor para longe do inglês fotografado que ele já lia.

**Misturar linhas de inglês em foto, ou treinar com mais cuidado, segura o GNHK sem perder o ganho no
português?**

## 2. Fonte nova

| Fonte | O que é | Situação no catálogo |
| :--- | :--- | :--- |
| **GNHK, divisão de treino** | 515 fotos de celular com letra em inglês, de várias regiões; 5.917 linhas aproveitáveis (as linhas com palavra impressa ou marca especial ficam de fora) | `APPROVED` (CC BY 4.0, `VERIFIED` no EXP-007) |

O GNHK já está no disco desde o EXP-007 (`dataset/raw/exp-007/gnhk/`). As 515 fotos de treino e as 172 de teste
não têm nenhuma imagem em comum. Só a divisão de treino entra no catálogo. O teste continua sendo só medida.

## 3. Condições

Receita do EXP-044: ajuste fino do PP-OCRv6 small, 392 passos de 16 linhas, taxa 5e-5, margem 640 px, semente
1234, modelo final.

| Condição | Dados de treino | Taxa | Pergunta |
| :--- | :--- | ---: | :--- |
| **C0** | nenhum (EXP-031P: 29,9 % / GNHK 15,1 %) | — | referência |
| **D2** | BFL, 8 mil (EXP-044: 23,0 % / GNHK 20,5 %) | 5e-5 | referência |
| **G1** | BFL 6 mil + GNHK treino 2 mil (25 %) | 5e-5 | um quarto de inglês em foto segura o GNHK? |
| **G2** | BFL 4 mil + GNHK treino 4 mil (50 %) | 5e-5 | metade segura mais, e quanto custa no português? |
| **G3** | BFL, 8 mil (a lista do D2) | **2,5e-5** | treinar com mais cuidado basta, sem dado novo? |

As linhas da BFL saem com cota igual por pessoa. As do GNHK saem com cota igual por foto. As listas são
sorteadas com semente fixa e registradas como ciclos `experimento` no catálogo.

## 4. Onde se mede

As mesmas listas do EXP-031P e do EXP-044, sem mudança:
* **BRESSAY teste:** 2.000 linhas sorteadas, a medida principal;
* **GNHK teste:** 1.918 linhas, inglês em foto;
* **as 62 linhas do autor:** 4 páginas, 512 px.

Medidas: CER, WER e erro nas letras acentuadas.

**Atenção:** com o GNHK de treino na mistura, o GNHK teste deixa de ser um domínio nunca visto. A pergunta que
ele responde passa a ser "o leitor manteve o inglês em foto que já sabia?". O BRESSAY e o autor continuam fora
de qualquer treino.

## 5. Hipóteses

Limites da regra: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2).

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | um quarto de inglês em foto basta | G1 passa na regra: BRESSAY ≤ 26,9 % **e** GNHK ≤ 17,1 % |
| **H2** | mais inglês protege mais e custa no português | GNHK(G2) < GNHK(G1) **e** BRESSAY(G2) > BRESSAY(G1) |
| **H3** | treinar com mais cuidado basta | G3 passa na regra |
| **H4** | o inglês não atrapalha a letra do autor | autor(G1) ≤ autor(D2) + 2 |

**Regra de decisão:** a vencedora é a condição que passa na regra com o menor CER no BRESSAY.

* **Se alguma passar:** a mistura dela vira a receita de dados do leitor geral (E4' e EXP-033G). Ela segue
  `EXPERIMENT_ONLY` por causa da BFL, e nenhum modelo vai ao produto até os autores responderem sobre a licença.
* **Se nenhuma passar:** a decisão volta ao usuário, com os números. As opções seriam aceitar um custo maior no
  GNHK, rever a regra ou buscar fotos em português.

**Ruído:** se a vencedora ficar a menos de 1,5 ponto de um dos limites, ela é repetida com a semente 4321 e vale
a média das duas.

## 6. Regras

* Dados de treino **só pelo catálogo**; cada condição é um ciclo `experimento` com a lista exata.
* A fonte `gnhk` entra com a evidência de licença no catálogo: a página oficial do conjunto, se acessível; se
  não, a nota de verificação do EXP-007.
* Nenhuma imagem, recorte ou transcrição do GNHK ou da BFL vai para o Git, para relatórios ou para o chat.
* Tudo local, em CPU, retomável e com espera de RAM livre. Espaço extra estimado: ~0,5 GB no D:.
* Nenhum modelo deste experimento vai ao produto.
