# EXP-057 — Relatório: modelo de língua de caracteres na decodificação

* **Data:** 2026-12-08
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**Decodificar com um modelo de língua próprio é o maior ganho desde o R1, sem treinar o leitor nem usar
imagem nova.**

* **H1 confirmada:** no BRESSAY teste, o R1 vai de 23,2 % para **15,4 %** de CER (−7,8 pontos). O WER cai de
  63,2 % para 36,8 %.
* **H2 confirmada:** no autor, 51,3 % → **46,5 %** (−4,8 pontos).
* **H3 refutada:** o GNHK, em inglês, piora 1,26 ponto (14,6 % → 15,9 %). O limite era 1,0.
* **Decisão** (regra da spec, escrita antes): H1 confirmada e H3 refutada → **a decodificação com modelo de
  língua entra na receita só para texto em português.** O inglês perde 1,3 ponto com o modelo de língua do
  português.

O modelo de língua vencedor é o **L2** (Wikipédia, texto atual), com α 0,5 e β 2. Ele foi escolhido na validação,
e cada conjunto de teste foi decodificado uma única vez.

## 2. Validação (500 linhas do BRESSAY validação, semente `exp-057`)

| Condição | CER |
| :--- | ---: |
| G (guloso) | 24,8 % |
| F (feixe 8, sem modelo de língua) | 24,6 % |
| L1, melhor (α 0,5, β 2) | 17,1 % |
| **L2, melhor (α 0,5, β 2)** | **16,5 %** |

A grade completa está em `resultados.json`. O padrão é o mesmo nos dois corpus:
* α alto demais piora (α 1,2 e β 0 dá ~30 %, pior que o guloso);
* β (bônus por letra) ajuda em todos os α, porque o modelo de língua sozinho prefere leituras curtas;
* **o melhor caiu na borda da grade (β = 2).** Um β maior pode render mais; a grade era fixa na spec e não foi
  estendida.

## 3. Teste

| Conjunto | Medida | G | F | L1 | **L2** |
| :--- | :--- | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | CER | 23,2 % | 23,0 % | 15,9 % | **15,4 %** |
| | WER | 63,2 % | 62,8 % | 38,4 % | **36,8 %** |
| | acentos | 31,0 % | 31,1 % | 24,5 % | **23,1 %** |
| GNHK (1.918) | CER | 14,6 % | 14,5 % | 19,6 % | **15,9 %** |
| | WER | 48,9 % | 48,7 % | 61,8 % | 51,6 % |
| autor (62) | CER | 51,3 % | 51,5 % | 47,7 % | **46,5 %** |
| | WER | 89,8 % | 92,1 % | 81,5 % | 80,6 % |
| | acentos | 76,3 % | 76,3 % | 72,5 % | 61,3 % |
| | 20 densas | 61,1 % | 61,0 % | 55,3 % | 53,1 % |
| | 42 outras | 42,3 % | 42,8 % | 40,9 % | 40,4 % |

* **O feixe sozinho não faz nada** (F ≈ G). O ganho é todo do modelo de língua.
* **Por linha:** com L2, 1.842 das 2.000 linhas do BRESSAY melhoram e 71 pioram. No autor, 39 melhoram e 15
  pioram. No GNHK, 458 melhoram e 739 pioram.
* **O texto atual ganha do domínio público:** L2 é melhor que L1 em tudo, e muito melhor no inglês (15,9 % contra
  19,6 %). A ortografia antiga e o texto literário do Wikisource puxam mais para longe do inglês.
* **A omissão continua sendo o erro do autor:** 48 % do erro do L2 no autor ainda é letra que falta (51 % no
  guloso). O modelo de língua corrige letras trocadas, não lê o que o leitor não viu.

**Comparação com o EXP-054** (as mesmas 300 linhas sorteadas; observação fora das hipóteses):

| Conjunto | R1 guloso | VLM (Qwen3-VL-4B) | R1 + L2 |
| :--- | ---: | ---: | ---: |
| BRESSAY 300 | 22,7 % | 19,7 % | **14,7 %** |
| GNHK 300 | 13,9 % | 12,7 % | 14,8 % |

No português, o leitor próprio com o modelo de língua próprio passa a ler melhor que o VLM local, a ~0,03 s
por linha contra 23,7 s.

## 4. Custo

| Medida | Valor |
| :--- | ---: |
| decodificação com L2, mediana por linha (Python puro) | 0,027 s (BRESSAY), 0,006 s (GNHK), 0,023 s (autor) |
| modelo de língua L2 | ordem 6, 1,6 milhão de n-gramas, 28 MB em disco, pico 0,37 GB ao contar |
| corpus L2 | 10.067 introduções de artigos, 5,0 milhões de caracteres |
| corpus L1 | 614 páginas com texto (de 1.915 sorteadas), 5,0 milhões de caracteres |

## 5. Hipóteses

| # | Hipótese | Critério | Medida | Resultado |
| :--- | :--- | :--- | ---: | :--- |
| **H1** | o modelo de língua ajuda no português | BRESSAY ≤ G − 1,5 ponto | −7,8 pontos | **confirmada** |
| **H2** | ajuda também na letra do autor | autor ≤ G − 1,5 ponto | −4,8 pontos | **confirmada** |
| **H3** | não estraga o inglês | GNHK ≤ G + 1,0 ponto | +1,26 ponto | **refutada** |

## 6. Decisão

Pela regra da spec: **H1 confirmada e H3 refutada → a decodificação com modelo de língua entra na receita de
referência só para texto em português:** R1, feixe 8, L2, α 0,5, β 2. Para o inglês, o guloso continua.

O que isso muda:
* **No BRESSAY, a receita chega a 15,4 %.** Isso fica perto do leitor ajustado com o próprio BRESSAY no EXP-014
  (13,6 %, medido em outra amostra), sem usar o BRESSAY no treino. O BRESSAY entrou só para escolher α e β, na validação.
* **No autor, é o maior ganho sem dados novos depois do recorte A2 do EXP-052** (6,5 pontos): 4,8 pontos, sem
  mexer na imagem.
* **O modelo de língua é próprio e barato:** contagens nossas sobre texto aberto, em Python puro, rodando em
  milissegundos. Ele cabe no roteiro de [modelos próprios](../../docs/objetivo-modelos-proprios.md).
* **Licença:** o L2 vem da Wikipédia (CC BY-SA 4.0). A lista de páginas e revisões está guardada para
  atribuição. Um modelo de língua de contagens feito desse texto precisa de análise de licença antes de ir ao
  produto. O L1 (domínio público) é a alternativa sem essa questão, 0,5 ponto atrás no BRESSAY.

**Próximos passos possíveis:**
* estender β além de 2, porque a melhor combinação ficou na borda da grade;
* um modelo de língua que não estrague o inglês: misturar texto em inglês ou escolher o modelo pela língua da
  página;
* ir ao produto, que pede spec própria do Leitorum.

## 7. Desvios do plano

1. **Download em lotes.** A primeira versão pedia uma página por vez (Wikisource por `action=parse`), com os dois
   corpus em paralelo, e caiu no limite de taxa da Wikimedia (HTTP 429). A versão final pede 20 páginas por
   requisição, com o texto até o primeiro título de seção (`prop=extracts&exintro`), um corpus de cada vez e 3 s
   entre requisições, respeitando o `Retry-After`. As poucas páginas da primeira versão foram apagadas. Por
   isso o L2 é feito de **introduções** de artigos, e o L1 do texto das páginas do Wikisource até o primeiro
   título; no Wikisource, 1.301 das 1.915 páginas sorteadas vieram sem texto (índices e páginas de navegação).
2. **Pico de memória.** A primeira leitura do pico (ctypes) devolvia 0; corrigida, o L2 foi contado de novo
   (mesmas contagens).
3. **Contaminação:** 4 páginas do L2 e nenhuma do L1 continham uma linha inteira da medida e foram tiradas.

## 8. Regras seguidas

* Nenhuma imagem, recorte ou transcrição (autor, BRESSAY, GNHK) e nenhuma leitura foi para o Git, para relatórios
  ou para o chat. Só números e ids.
* O download foi só de texto, por API pública, sem login, com `User-Agent` genérico e sem dados do usuário.
* **Dados no D: (`D:\Leitorum-DI\trabalho\exp-057\`):** corpus (`corpus\L1.jsonl`, `corpus\L2.jsonl`, com título,
  revisão e SHA-256 de cada página), modelos de língua (`*.lm.pkl`), probabilidades podadas (`probs\`),
  leituras (`teste.json`), validação e logs.
