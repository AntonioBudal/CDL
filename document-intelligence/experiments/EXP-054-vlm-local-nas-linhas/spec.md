# EXP-054 — Modelo visão-linguagem local lendo as linhas

* **Criado em:** 2026-12-05
* **Status:** `DONE` em 2026-12-08 ([relatório](./report.md)); aprovado por delegação do usuário em
  2026-12-05 ("Pode continuar"), com as medições sem treino sobre o autor fechadas no EXP-053
* **Ajuste (2026-12-07, aprovado pelo usuário: "Sim, retomar"):** o uso do professor passa de "corrigir
  rascunhos de uma coleta" para "rotular imagens de manuscrito da internet"; hipóteses e limites não mudam
* **Origem:** a baseline Qwen3-VL local que ficou pendente no [EXP-027](../EXP-027-analise-50-paginas/report.md)
  (H5 "não medida") e o EXP-029 do [roadmap v3](../../docs/replanejamento-0.13/08-roadmaps-v3-leitor-geral.md)
  (professores locais)
* **Depende de:** cópia guardada do Qwen3-VL-4B-Instruct (GGUF, `models/exp-027/qwen3-vl-4b`, hashes no
  `MODEL.json`) e do `llama.cpp` b12444; EXP-052 (recorte A2 do autor); EXP-048 (R1) · **Decide:** se há um
  professor local viável para rotular imagens de manuscrito da internet

---

## 1. Pergunta

A receita R1 lê 51,3 % de erro nas 62 linhas do autor (recorte A2) e 23,2 % no BRESSAY. Nenhuma medida sem
treino mexe mais nisso; a distância é da letra. No EXP-027, um modelo externo grande transcreveu as mesmas fotos
de forma que o usuário considerou "praticamente perfeita". A baseline com um modelo local aberto nunca foi
medida.

**Um modelo visão-linguagem local, em CPU, lê a letra do autor muito melhor que a receita?** Se sim, ele serve
de **professor local**: transcreve imagens de manuscrito em português achadas na internet sem transcrição, que
viram rótulos de treino (a coleta e os e-mails aos autores saíram em 2026-12-05, e o sintético fechou no
EXP-056). O papel
dele no projeto é só esse, de baseline e professor, nunca componente do produto
([modelos próprios](../../docs/objetivo-modelos-proprios.md)).

## 2. Condições

Sem treino. Dois leitores nas mesmas linhas:
* **R1:** a receita (EXP-048, semente 1234), com a leitura do EXP-031P;
* **VLM:** Qwen3-VL-4B-Instruct Q4_K_M com o `mmproj` F16, no `llama-server` local (só 127.0.0.1), com os
  hashes conferidos antes de subir.

**O VLM recebe cada linha:**
* em PNG, ampliada ou reduzida para 96 px de altura (Lanczos), com o lado maior limitado a 1.600 px;
* com um prompt fixo, escrito antes de qualquer leitura: transcrever fielmente o texto manuscrito da imagem,
  no idioma em que está escrito, mantendo acentos, maiúsculas e pontuação, sem explicar nem corrigir;
* com temperatura 0 e no máximo 128 tokens.

**A saída do VLM** passa por uma limpeza fixa: as quebras de linha viram espaço, e as aspas ou crases que
envolvem a resposta inteira são tiradas. Depois passa pela mesma normalização do EXP-031P.

## 3. Onde se mede

| Conjunto | Linhas | Origem |
| :--- | ---: | :--- |
| autor | 62 | recorte A2 (EXP-052) |
| BRESSAY | 300 | amostra fixa (semente `exp-054`) das 2.000 linhas de medida do EXP-031P |
| GNHK | 300 | amostra fixa (semente `exp-054`) das 1.918 linhas de teste |

* **Medidas:** CER e WER, o CER nas 20 linhas densas e nas 42 outras, e a parte do erro que é omissão.
* **O R1 lê as mesmas amostras;** no autor ele tem de repetir os 51,27 % do EXP-052.
* **Custo do VLM:** o tempo por linha (mediana) e o pico de memória do `llama-server`.

## 4. Hipóteses

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o VLM lê a letra do autor muito melhor | CER do VLM no autor ≤ CER do R1 − 10 pontos |
| **H2** | o VLM é um leitor geral pelo menos tão bom quanto a receita | CER do VLM no BRESSAY ≤ CER do R1 na mesma amostra |
| **H3** | o VLM cabe como professor local | tempo mediano ≤ 15 s por linha e pico do servidor ≤ 5 GB |

**Regra de decisão:**
* **H1 e H3 confirmadas:** o Qwen3-VL-4B passa a ser o **professor local** candidato para rotular imagens de
  manuscrito em português da internet que não têm transcrição. O próximo passo é buscar essas imagens e medir
  os rótulos dele. Nada vai para o produto.
* **H1 refutada:** não há professor local desse tamanho para a letra do autor, e imagens sem transcrição não
  viram dados por esse caminho. O relatório mostra onde o VLM erra (por conjunto, densas e outras).
* **H2 só descreve.** Ela diz se o VLM serve além da letra do autor.

## 5. Regras

* O servidor só escuta em 127.0.0.1. Nenhuma imagem ou texto sai da máquina.
* As leituras (texto) do VLM e do R1 ficam só em `D:\Leitorum-DI\trabalho\exp-054\`. No Git, no relatório e no
  chat vão só números.
* Nenhuma imagem, recorte ou transcrição do autor, do BRESSAY ou do GNHK vai para o Git, para relatórios ou
  para o chat.
* **Memória:**
  * o servidor só sobe com ≥ 4,5 GB livres;
  * cada linha espera ≥ 1,5 GB livres;
  * a leitura é retomável (cache por linha);
  * o servidor é encerrado no fim, para devolver a memória.
* O modelo é usado como cópia guardada, com os hashes conferidos. Nada é baixado.
