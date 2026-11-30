# EXP-049 — Relatório: treino mais longo com a taxa nova

* **Data:** 2026-11-30 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só medidas, sem texto)
* **Dados e modelos:** `D:\Leitorum-DI\` (catálogo, listas, modelos de experimento), fora do Git. Nenhum modelo
  deste experimento vai ao produto.

## 1. Resumo

1. **Treinar mais não ajuda.** Com a lista do G1 e a taxa 2,5e-5, na média de duas sementes, o BRESSAY vai de
   **23,2 %** (R1, 392 passos) a 23,3 % (784), 24,2 % (1.176) e 23,9 % (1.568). Nenhuma duração chega a R1 − 1
   ponto.
2. **O que piora são os acentos:** 32,6 % → 32,8 % → 38,4 % → 36,7 %. Depois de 784 passos, o leitor desaprende o
   que a receita curta tinha ensinado.
3. **O inglês em foto se mantém e até melhora um pouco:** GNHK 14,5 % → 14,1 % no passo 1.568, longe do limite de
   17,1 %. A taxa nova segura o esquecimento mesmo com 4× os passos.
4. **O autor não se move** (57,9 % a 58,3 % em todas as durações).
5. **A conferência passou:** a cópia do passo 392 da semente 1234 repete o R1 do EXP-048 exatamente nos três
   conjuntos (BRESSAY 23,15 %, GNHK 14,59 %, autor 57,75 %). Uma cópia por duração vale como um treino daquela
   duração.
6. **Decisão pela regra da spec (H1 refutada): a receita fica com 392 passos.**

## 2. Resultados

CER de linha (WER e acentos no BRESSAY). Lista do G1 (BFL 6 mil + GNHK de treino 2 mil, run-0011), taxa 2,5e-5,
lotes de 16 linhas, margem 640 px. Cada linha de T2–T4 é uma cópia dos pesos do mesmo treino de 1.568 passos.
Mesmas medidas do EXP-031P ao EXP-048.

| Execução | Passos | Semente | BRESSAY | WER | Acentos | GNHK | Autor |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 (sem treino, EXP-031P) | — | — | 29,9 % | 73,1 % | 76,0 % | 15,1 % | 65,8 % |
| R1 (EXP-048) | 392 | 1234 | 23,2 % | 63,2 % | 31,0 % | 14,6 % | 57,8 % |
| R1 (EXP-048) | 392 | 4321 | 23,2 % | 62,6 % | 34,3 % | 14,3 % | 58,0 % |
| **R1, média** | 392 | | **23,2 %** | 62,9 % | **32,6 %** | 14,5 % | 57,9 % |
| T2 | 784 | 1234 | 23,1 % | 62,6 % | 33,0 % | 14,4 % | 58,2 % |
| T2 | 784 | 4321 | 23,4 % | 63,2 % | 32,7 % | 14,9 % | 57,9 % |
| **T2, média** | 784 | | 23,3 % | 62,9 % | 32,8 % | 14,7 % | 58,0 % |
| T3 | 1.176 | 1234 | 23,9 % | 63,9 % | 39,3 % | 14,1 % | 59,0 % |
| T3 | 1.176 | 4321 | 24,5 % | 64,6 % | 37,4 % | 14,1 % | 57,6 % |
| **T3, média** | 1.176 | | 24,2 % | 64,3 % | 38,4 % | 14,1 % | 58,3 % |
| T4 | 1.568 | 1234 | 23,6 % | 63,8 % | 35,0 % | 14,0 % | 57,7 % |
| T4 | 1.568 | 4321 | 24,2 % | 64,4 % | 38,4 % | 14,1 % | 58,4 % |
| **T4, média** | 1.568 | | 23,9 % | 64,1 % | 36,7 % | **14,1 %** | 58,0 % |

Limites da regra: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2). Todas as condições passam.

**Ruído.** Diferença entre sementes, em pontos:

| Condição | BRESSAY | GNHK | Autor |
| :--- | ---: | ---: | ---: |
| R1 | 0,0 | 0,3 | 0,3 |
| T2 | 0,3 | 0,6 | 0,3 |
| T3 | 0,6 | 0,0 | 1,4 |
| T4 | 0,6 | 0,1 | 0,8 |

A piora do BRESSAY de T3 e T4 (+0,8 a +1,0 ponto sobre o R1) é maior que a diferença entre sementes dessas
condições e aparece nas duas sementes. A de T2 (+0,1) fica dentro do ruído.

**Perda de treino** (média dos registros de cada trecho de 392 passos; um registro a cada 25 passos):

| Trecho | Semente 1234 | Semente 4321 |
| :--- | ---: | ---: |
| 1–392 | 1,04 | 1,01 |
| 393–784 | 0,93 | 0,81 |
| 785–1.176 | 0,69 | 0,69 |
| 1.177–1.568 | 0,71 | 0,59 |

A perda continua caindo enquanto o BRESSAY piora a partir do passo 784: o leitor passa a aprender a lista, não o
português.

**Treino.** Um treino de 1.568 passos por semente, em CPU, um por vez, com espera de memória livre: ~5,3 h
(semente 1234, ~80 min por 392 passos) e ~4,4 h (semente 4321, ~66 min). Cada avaliação leva 16 a 20 min. Ciclos no
catálogo, com os itens exatos do run-0011: run-0020 (semente 1234) e run-0021 (semente 4321). A cópia do passo
392 da semente 4321 não foi avaliada; o R1 dessa semente vem do EXP-048, como previsto no plano.

## 3. Hipóteses

Todas sobre a média das duas sementes, contra o R1 (BRESSAY 23,2 %, autor 57,9 %).

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| **H1** | treinar mais ensina mais português | alguma de T2–T4 passa na regra com BRESSAY ≤ 22,2 % | **refutada**: melhor é T2, 23,3 % |
| **H2** | a taxa nova segura o inglês no treino longo | GNHK(T4) ≤ 17,1 % | **confirmada**: 14,1 % |
| **H3** | treinar mais ajuda o autor | autor da condição do H1 ≤ 55,9 % | **refutada**: sem condição escolhida; o autor fica em 58,0–58,3 % |

Pela regra de decisão (H1 refutada), **a receita fica com 392 passos.**

## 4. O que isso quer dizer

* **A receita curta já tira o que a lista tem a ensinar.** A partir da primeira passada pela lista (~500 passos),
  o leitor não melhora no português e começa a perder os acentos. No EXP-044 o D4 (4× os passos, outra lista,
  taxa 5e-5) também não ganhava nada no BRESSAY; agora o mesmo vale para a lista que ensina, com a taxa menor.
* **Uma explicação possível, não verificada:** na BFL, todas as pessoas copiam a mesma carta. Treinar várias
  passadas pode ensinar o texto da carta em vez da letra, o que ajudaria pouco no BRESSAY e explicaria a queda da
  perda sem ganho na medida. Testar isso pediria outra fonte de português, que é justamente o que falta.
* **A taxa menor tem uma margem grande no inglês:** nem 4× os passos tiram o GNHK do lugar. Se a lista crescer
  com outra fonte, há espaço para treinar mais sem esquecer.
* **O gargalo continua nos dados, não no treino.** Taxa (EXP-048) e duração (este experimento) já foram
  ajustadas; o que muda o resultado é a lista.

## 5. Decisão

**Receita do leitor geral sem mudança: lista G1 (BFL 75 % + GNHK de treino 25 %), taxa 2,5e-5, 392 passos de 16,
margem 640 px.** Continua `EXPERIMENT_ONLY` por causa da BFL.

**Próximos passos possíveis** (decisão do usuário; nada foi iniciado):
1. Medir em fotos de 512 px de outras pessoas para separar o efeito do tamanho da imagem nas páginas do autor
   (EXP-048, §5).
2. A decisão de dados do EXP-047 continua aberta: CLUL/FLY, autores da BFL e do BRESSAY, ou coleta com pessoas
   conhecidas. É o único caminho medido que ainda pode mover o português.

## 6. Limites

* **Duas sementes por condição**, com cópias do mesmo treino: T2, T3 e T4 de uma semente não são independentes
  entre si.
* **Taxa constante.** Um agendamento de taxa (aquecimento e queda) não foi testado; ele mudaria o modelo em cada
  passo e invalidaria o atalho das cópias.
* **GNHK teste não é domínio nunca visto**, porque o GNHK de treino está na lista (como no EXP-045 e no EXP-048).
* **As páginas do autor são poucas** (62 linhas) e de 512 px.
