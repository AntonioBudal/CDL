# EXP-058 — Modelo de língua que não estraga o inglês

* **Criado em:** 2026-12-09
* **Status:** `DONE` em 2026-12-09 ([relatório](./report.md)); aprovado pelo usuário em 2026-12-09, com o
  download de texto da §5 ("Aprovo, executar")
* **Origem:** o [EXP-057](../EXP-057-modelo-de-lingua-na-decodificacao/report.md) mostrou que um modelo de
  língua de caracteres próprio na decodificação tira 7,8 pontos do BRESSAY (23,2 % → 15,4 %) e 4,8 do autor, mas
  piora o GNHK em 1,26 ponto (14,6 % → 15,9 %). Por isso entrou na receita **só para português**. O leitor é
  geral ([objetivo](../../docs/replanejamento-0.13/08-roadmaps-v3-leitor-geral.md)): uma receita que valha para as
  duas línguas dispensa saber a língua da página antes de ler. Além disso, a melhor combinação do EXP-057 ficou
  na borda da grade (β = 2).
* **Depende de:** probabilidades podadas do R1 gravadas pelo EXP-057 (`D:\Leitorum-DI\trabalho\exp-057\probs\`),
  modelo L2 do EXP-057, medidas do EXP-031P (BRESSAY, GNHK) e recorte A2 do autor (EXP-052)
* **Decide:** se há **uma** receita de decodificação para português e inglês, e com que α e β

---

## 1. Pergunta

**Um modelo de língua que também conhece inglês mantém o ganho no português sem perder no inglês?**

Dois jeitos de juntar as línguas, sem mexer no leitor:

* **mistura:** um só modelo de língua, contado sobre o texto em português e em inglês juntos;
* **escolha por linha:** cada linha é decodificada duas vezes, com o modelo português e com o inglês, e fica a
  leitura de maior pontuação (`log P_ctc + α · log P_lm + β · tamanho`). A escolha faz o papel de
  identificar a língua, sem treino.

## 2. Condições

Sem treino e sem rodar o leitor de novo: todas usam as probabilidades gravadas pelo EXP-057. Feixe 8, ordem 6,
Witten-Bell, mesmo código do EXP-057.

| Condição | Decodificação |
| :--- | :--- |
| **G** | gulosa (tem de repetir os números do EXP-057) |
| **P** | feixe + L2 (português, o do EXP-057), com α e β escolhidos de novo na grade maior |
| **E** | feixe + modelo inglês (introduções da Wikipédia em inglês), com o α e o β do P; só descreve |
| **M** | feixe + modelo misto (L2 + inglês contados juntos), com α e β escolhidos na grade |
| **S** | escolha por linha entre P e E, com o α e o β do P |

## 3. Onde se mede

| Conjunto | Linhas | Uso |
| :--- | ---: | :--- |
| BRESSAY validação | 500 | o mesmo sorteio do EXP-057; **só para escolher** α e β de P e M |
| BRESSAY teste | 2.000 | medida do EXP-031P |
| GNHK teste | 1.918 | medida do EXP-031P (inglês) |
| autor | 62 | recorte A2 (EXP-052) |

* **Grade:** α ∈ {0,3; 0,5; 0,8}, β ∈ {1; 2; 3; 4; 5}. Vence o menor CER; empate fica com o menor α, depois o
  menor β. Se o vencedor ainda estiver na borda de β (5), o relatório registra.
* **Sem validação em inglês:** as linhas de treino do GNHK entraram no treino do R1 (lista G1) e não servem para
  escolher nada. O inglês só é medido no teste, com α e β escolhidos no português.
* **Teste:** cada conjunto é decodificado **uma vez** por condição.
* **Medidas:** CER, WER, erro nos acentos e, no autor, as medidas do EXP-052. Tempo por linha. No S, a fração de
  linhas em que a escolha ficou com o inglês, por conjunto.

## 4. Hipóteses

Para cada candidato X ∈ {S, M}:

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | mantém o português | CER no BRESSAY(X) ≤ CER no BRESSAY(P) + 0,5 ponto |
| **H2** | não estraga o inglês | CER no GNHK(X) ≤ CER no GNHK(G) |
| **H3** | mantém a letra do autor | CER no autor(X) ≤ CER no autor(P) + 1,0 ponto |

**Regra de decisão:**

* **Um candidato passa nas três:** a receita de referência passa a ser **uma só** (R1 + feixe 8 + esse
  candidato), para as duas línguas. Se os dois passarem, fica o de menor média de CER entre BRESSAY e GNHK.
* **Nenhum passa:** continua a decisão do EXP-057, só para português, com o α e o β do P.
* **Descreve, sem decidir:**
  * o ganho da grade maior (P contra o L2 do EXP-057);
  * quanto o inglês ganha com um modelo próprio (E no GNHK);
  * quanto a escolha erra a língua (linhas do BRESSAY e do autor que foram para o inglês).

## 5. Download (precisa de autorização)

Só texto, pela mesma API pública e do mesmo jeito do EXP-057 (20 introduções por requisição, uma requisição a
cada 3 s, um corpus por vez, respeitando o `Retry-After`, `User-Agent` genérico, sem login):

| Corpus | Origem | Licença | Tamanho |
| :--- | :--- | :--- | :--- |
| EN | `en.wikipedia.org`, artigos aleatórios do espaço principal, texto puro da introdução | CC BY-SA 4.0, com a lista de páginas e revisões guardada para atribuição | até 5 milhões de caracteres (~5 MB) |

* Gravado em `D:\Leitorum-DI\trabalho\exp-058\corpus\`, com título, revisão e SHA-256 de cada página.
* **Contaminação:** as páginas cujo texto contém uma linha inteira da medida (BRESSAY, GNHK ou autor) são
  tiradas antes de contar, como no EXP-057.
* A licença é a mesma do L2 e tem a mesma pendência: analisar CC BY-SA antes de ir ao produto.

## 6. Regras

* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) e nenhuma leitura vai para o Git, para relatórios
  ou para o chat. Só números e ids.
* Corpus, modelos de língua e leituras ficam em `D:\Leitorum-DI\trabalho\exp-058\`, fora do Git.
* Memória: o pico de cada modelo de língua é medido e não pode passar de 3 GB.
