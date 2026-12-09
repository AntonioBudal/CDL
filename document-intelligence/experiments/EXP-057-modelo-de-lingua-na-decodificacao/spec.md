# EXP-057 — Modelo de língua de caracteres na decodificação

* **Criado em:** 2026-12-08
* **Status:** `DONE` em 2026-12-08 ([relatório](./report.md)); aprovado pelo usuário em 2026-12-08, com o
  download de texto da §5 ("Aprovo, executar")
* **Origem:** os caminhos de dados estão fechados (coleta e e-mails fora, sintético no EXP-056, professor local
  no EXP-054). Fica uma alavanca nunca medida que só precisa de **texto**, não de imagem: o leitor decodifica
  hoje pelo caminho guloso do CTC, letra por letra, sem saber nada de português.
* **Depende de:** R1 (EXP-048, `D:\Leitorum-DI\modelos\exp-048\R1.pt`); medidas do EXP-031P (BRESSAY, GNHK) e
  recorte A2 do autor (EXP-052); BRESSAY validação do EXP-014
* **Decide:** se a decodificação com um modelo de língua próprio entra na receita de referência

---

## 1. Pergunta

O R1 erra 23,2 % no BRESSAY e 51,3 % no autor. A saída dele é uma tabela de probabilidades por coluna da
imagem, e o leitor escolhe a letra mais provável de cada coluna, sem olhar as vizinhas. No EXP-011, corrigir
palavras **depois** da leitura, com um dicionário, quase não ajudou (34,4 % → 33,8 %). Isso não é o mesmo que
**decodificar** com um modelo de língua: a busca em feixe considera várias leituras e prefere as que parecem
português, usando as probabilidades que o guloso joga fora.

**Um modelo de língua de caracteres em português, treinado só com texto aberto, reduz o erro do R1 sem mexer
no leitor?** O modelo de língua seria **próprio** (contagens nossas, sobre texto de licença aberta), na linha
dos [modelos próprios](../../docs/objetivo-modelos-proprios.md).

## 2. Condições

Sem treino do leitor. As probabilidades do R1 são calculadas uma vez, e cada condição só muda a decodificação.

| Condição | Decodificação |
| :--- | :--- |
| **G** | gulosa (a de hoje; tem de repetir os números do R1) |
| **F** | busca em feixe sem modelo de língua (isola o efeito do feixe) |
| **L1** | feixe + modelo de língua treinado com obras em domínio público (Wikisource em português) |
| **L2** | feixe + modelo de língua treinado com artigos da Wikipédia em português (texto atual, CC BY-SA 4.0) |

**Modelo de língua:** n-gramas de caracteres (ordem 6), interpolação de Witten-Bell, com piso uniforme sobre os
caracteres do leitor. Texto em NFC com os espaços colapsados, maiúsculas e acentos mantidos.

**Busca em feixe:** CTC por prefixos, com pontuação `log P_ctc + α · log P_lm + β · tamanho`. Em cada coluna,
só entram as letras que somam 99,9 % da probabilidade (no máximo 10).

## 3. Onde se mede

| Conjunto | Linhas | Uso |
| :--- | ---: | :--- |
| BRESSAY validação | 500 | sorteio fixo (semente `exp-057`) do `val.json` do EXP-014; **só para escolher** α, β, o feixe e o corpus |
| BRESSAY teste | 2.000 | a medida do EXP-031P |
| GNHK teste | 1.918 | a medida do EXP-031P (inglês: guarda) |
| autor | 62 | recorte A2 (EXP-052) |

* **Escolha na validação:** α ∈ {0,3; 0,5; 0,8; 1,2}, β ∈ {0; 1; 2}, feixe 8, para L1 e L2. Vence a combinação
  com o menor CER; o corpus vencedor é **a** condição medida no teste. O outro corpus é medido também, só para
  descrever.
* **Teste:** cada conjunto de teste é decodificado **uma vez** com a escolha da validação.
* **Medidas:** CER, WER, erro nos acentos (EXP-031P) e, no autor, as medidas do EXP-052. Tempo de decodificação
  por linha.

## 4. Hipóteses

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o modelo de língua ajuda no português | CER no BRESSAY teste ≤ CER guloso − 1,5 ponto |
| **H2** | ajuda também na letra do autor | CER no autor ≤ CER guloso − 1,5 ponto |
| **H3** | não estraga o inglês | CER no GNHK ≤ CER guloso + 1,0 ponto |

**Regra de decisão:**
* **H1 e H3 confirmadas:** a decodificação com modelo de língua entra na **receita de referência** dos
  experimentos (leitor R1 + feixe + modelo de língua do corpus vencedor). Ir ao produto pede spec própria.
* **H1 confirmada e H3 refutada:** entra só para texto em português; o relatório mostra quanto o inglês perde.
* **H1 refutada:** o erro do R1 não se resolve na decodificação; a decisão de dados continua sendo a alavanca.
* **H2 só descreve,** como no EXP-054. Ela diz se a letra do autor tem jeito sem dados novos.

## 5. Download (precisa de autorização)

Só texto, por API pública, com `User-Agent` genérico e uma requisição por segundo:

| Corpus | Origem | Licença | Tamanho |
| :--- | :--- | :--- | :--- |
| L1 | `pt.wikisource.org`, páginas aleatórias do espaço principal (`action=parse`, como no EXP-031P) | domínio público | até 5 milhões de caracteres (~5 MB) |
| L2 | `pt.wikipedia.org`, artigos aleatórios em texto puro (`prop=extracts`) | CC BY-SA 4.0, com a lista de páginas e revisões guardada para atribuição | até 5 milhões de caracteres (~5 MB) |

* Gravado em `D:\Leitorum-DI\trabalho\exp-057\corpus\`, com título, revisão e SHA-256 de cada página.
* **Contaminação:** nenhuma das duas fontes tem as redações do BRESSAY. As páginas cujo texto contém uma linha
  inteira da medida (BRESSAY, GNHK ou autor) são tiradas antes de contar.
* Sem login, sem contornar bloqueio. Se a API recusar, o corpus para onde estiver.

## 6. Regras

* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) vai para o Git, para relatórios ou para o chat.
  Só números e ids.
* As probabilidades e as leituras ficam em `D:\Leitorum-DI\trabalho\exp-057\`.
* O corpus de texto também fica fora do Git (no D:).
* Memória: o leitor espera ≥ 1,5 GB livres, como no EXP-031P. O modelo de língua é medido (pico) e não pode
  passar de 3 GB.
