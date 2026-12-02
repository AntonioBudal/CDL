# EXP-051 — De onde vem o erro do autor: palavras curtas, números e símbolos

* **Criado em:** 2026-12-02
* **Status:** `DONE` (aprovado pelo usuário em 2026-12-02: "Aprovo, executar"; concluído em 2026-12-02, [report](./report.md))
* **Origem:** próximo passo 2 do [EXP-050](../EXP-050-medida-em-512-px/report.md), §5
* **Depende de:** EXP-048 (modelo R1 da receita), EXP-031P (conjuntos de medida e avaliação) ·
  **Decide:** se o erro do autor está concentrado em algum tipo de palavra ou espalhado pela letra comum

---

## 1. Pergunta

Com a receita R1, as 62 linhas do autor erram 57,8 % dos caracteres, contra 23,2 % no BRESSAY: uma distância
de 34,6 pontos. O EXP-050 mostrou que o tamanho de 512 px não explica essa distância. O EXP-027 apontou dois
candidatos que nenhuma receita tratou: as fórmulas e as palavras de 1 ou 2 letras.

**Quanto do erro do autor está em cada tipo de palavra? A distância ao BRESSAY vem de algum tipo em
particular ou da palavra comum?**

O que já se sabe sobre as 62 linhas (contagens feitas para esta spec; só números):

| Medida | Valor |
| :--- | ---: |
| Caracteres de referência (espaços colapsados) | 3.224 |
| Palavras | 547 |
| Palavras de 1 ou 2 letras | 162 (30 %) |
| Algarismos / outros símbolos | 15 / 11 |
| Trechos de fórmula marcados (`$…$`) na anotação | 0 |
| Trechos de fórmula na referência do EXP-027 para as mesmas 4 páginas (p10, p11, p14, p15) | 0 |

**As páginas do autor medidas não têm fórmulas marcadas.** O EXP-027 achou fórmulas em outras páginas do teste,
não nestas. Por isso a classe aqui é "números e símbolos", definida pelos caracteres, e não "fórmulas". Ela é
pequena, e o resultado dela vale como teto.

## 2. Como se mede

Sem treino. Um leitor: **R1** (EXP-048, semente 1234). Dois conjuntos:

* **autor:** as 62 linhas (512 px), com o mesmo texto de referência do EXP-031P (1ª passada, sem marcas);
* **BRESSAY teste:** 2.000 linhas, como controle em português.

**Leitura:** a mesma do `evaluate.py` do EXP-031P (linha a 48 px de altura, margem de 640 px, lotes de 16 em
ordem de largura). A leitura de cada linha fica só em `D:\Leitorum-DI\trabalho\exp-051\`, fora do Git.

**Conferência:** o CER recalculado a partir das leituras deve dar exatamente 57,75 % (autor) e 23,15 %
(BRESSAY), os números do EXP-048.

**Classes de palavra.** Uma palavra é o trecho da referência entre dois espaços. A pontuação nas pontas não
conta para o tamanho.

| Classe | Regra |
| :--- | :--- |
| **números e símbolos** | tem algarismo ou símbolo matemático (`= + × ÷ / ^ < > ≤ ≥ ≠ ≈ √ π %`, letras gregas, `−`) |
| **curta** | senão, 1 ou 2 letras |
| **comum** | senão, 3 letras ou mais |
| **espaço** | os espaços entre palavras |

**Repartição do erro.** O alinhamento de caracteres do EXP-031P (distância de edição) dá cada troca, omissão e
inserção:

* a troca e a omissão contam para a palavra do caractere da referência;
* a inserção conta para a palavra encostada à esquerda, ou à direita no começo da linha.

Para cada classe:

* **CER da classe:** erros dela ÷ caracteres dela;
* **parte do erro:** erros dela ÷ todos os erros;
* **ganho se perfeita:** quanto o CER total cairia sem os erros dela, em pontos;
* **mistura:** a fração de caracteres de cada classe.

**Mistura trocada:** o CER que o autor teria com a mistura de classes do BRESSAY e o CER de cada classe dele
mesmo. Separa "as páginas do autor têm outro conteúdo" de "o leitor erra mais a letra dele".

Também ficam registrados, sem hipótese:

* a parte do erro que é troca, omissão e inserção;
* por linha, a razão entre o tamanho da leitura e o tamanho da referência.

## 3. Hipóteses

Todas com o R1. Um quarto da distância é 8,7 pontos.

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | as palavras curtas explicam uma parte relevante | ganho se perfeitas ≥ 8,7 pontos no autor |
| **H2** | números e símbolos explicam uma parte relevante | ganho se perfeitos ≥ 5 pontos no autor |
| **H3** | o conteúdo das páginas (a mistura) explica uma parte relevante | mistura trocada baixa o CER do autor ≥ 8,7 pontos |
| **H4** | a distância está na palavra comum | CER do autor na classe comum ≥ CER do BRESSAY na classe comum + 25 pontos |

**Regra de decisão:**
* **H1 ou H2 confirmada:** a classe confirmada é um alvo próprio. Próximo passo proposto: uma spec que trate só
  dela, por exemplo com linhas sintéticas de números e símbolos, ou com leitura que use o contexto para as
  palavras curtas.
* **H3 confirmada:** a medida do autor pesa conteúdo além da letra. O relatório mostra a medida com a mistura
  trocada ao lado da normal.
* **Só H4 confirmada:** o erro está espalhado pela letra comum. Nenhum tipo de palavra é atalho, e o caminho é
  a decisão de dados (letras parecidas com a do autor).
* **Nenhuma confirmada:** o relatório descreve a repartição, sem passo novo.

## 4. Regras

* Nenhum treino, nenhum dado novo, nenhum ciclo no catálogo.
* As leituras do leitor (texto) ficam só em `D:\Leitorum-DI\trabalho\exp-051\`. No Git, no relatório e no chat
  vão só contagens e taxas, por linha identificada pelo id (`p10:l3`), nunca texto.
* Nenhuma imagem, recorte ou transcrição do BRESSAY ou do autor vai para o Git, para relatórios ou para o chat.
* Tudo local, em CPU, com espera de RAM livre.
