# EXP-048 — Relatório: G1 com taxa menor

* **Data:** 2026-11-29 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só medidas, sem texto)
* **Dados e modelos:** `D:\Leitorum-DI\` (catálogo, listas, modelos de experimento), fora do Git. Nenhum modelo
  deste experimento vai ao produto.

## 1. Resumo

1. **A taxa menor é melhor em tudo.** Com a lista do G1 e taxa 2,5e-5 (R1), na média de duas sementes: BRESSAY
   **23,2 %** (G1: 24,2 %), acentos **32,6 %** (37,3 %), GNHK **14,5 %** (15,2 %), autor 57,9 % (58,4 %).
2. **Os acentos voltam quase ao nível do D2** (32,1 %, só BFL) sem perder o inglês em foto. Esse era o custo do
   G1 que o experimento queria recuperar.
3. **O autor quase não muda** (−0,6 ponto), longe dos 2 pontos do H3. O que o G1 perdia nas páginas do autor em
   relação ao D2 não volta com a taxa.
4. **A taxa menor também é mais estável.** As duas sementes do R1 diferem 0,04 ponto no BRESSAY; as do G1, 1,8.
5. **Decisão pela regra da spec (H1, H2 e H4): a receita do leitor geral passa a usar a taxa 2,5e-5.**

## 2. Resultados

CER de linha (WER e acentos no BRESSAY). Mesma lista do G1 (BFL 6 mil + GNHK de treino 2 mil, run-0011), 392
passos de 16 linhas, margem 640 px, modelo final. Mesmas medidas do EXP-031P ao EXP-047.

| Execução | Taxa | Semente | BRESSAY | WER | Acentos | GNHK | Autor |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C0 (sem treino, EXP-031P) | — | — | 29,9 % | 73,1 % | 76,0 % | 15,1 % | 65,8 % |
| G1 (EXP-045) | 5e-5 | 1234 | 23,3 % | 62,9 % | 36,6 % | 15,0 % | 58,1 % |
| G1 | 5e-5 | 4321 | 25,1 % | 65,6 % | 37,9 % | 15,4 % | 58,8 % |
| **G1, média** | 5e-5 | | 24,2 % | 64,2 % | 37,3 % | 15,2 % | 58,4 % |
| R1 | 2,5e-5 | 1234 | 23,2 % | 63,2 % | 31,0 % | 14,6 % | 57,8 % |
| R1 | 2,5e-5 | 4321 | 23,2 % | 62,6 % | 34,3 % | 14,3 % | 58,0 % |
| **R1, média** | 2,5e-5 | | **23,2 %** | **62,9 %** | **32,6 %** | **14,5 %** | **57,9 %** |

Limites da regra: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2).

**Ruído.** Diferença entre sementes:

| Condição | BRESSAY | Acentos | GNHK | Autor |
| :--- | ---: | ---: | ---: | ---: |
| G1 | 1,8 | 1,3 | 0,3 | 0,6 |
| R1 | 0,0 | 3,3 | 0,3 | 0,3 |

A diferença decisiva do H2 (−4,6 pontos nos acentos) é maior que a diferença entre sementes de qualquer das duas
condições, então não fica dentro do ruído. A vantagem no BRESSAY (−1,0 ponto) é menor que a diferença entre as
sementes do G1 (1,8): o R1 não custa no português (H4), mas não dá para dizer que ganha.

**Treino.** De 52 a 68 min por execução em CPU, um por vez, com espera de memória livre. Ciclos no catálogo,
todos com os itens exatos do run-0011: run-0017 (G1, semente 4321), run-0018 (R1), run-0019 (R1, semente 4321).

## 3. Hipóteses

Todas sobre a média das duas sementes.

| # | Hipótese | Critério | Resultado |
| :--- | :--- | :--- | :--- |
| **H1** | a taxa menor mantém a régua | R1 passa na regra | **confirmada**: 23,2 % e 14,5 % |
| **H2** | a taxa menor recupera os acentos | ≥ 3 pontos melhor que o G1 | **confirmada**: 37,3 → 32,6 % (−4,6) |
| **H3** | a taxa menor recupera o autor | ≥ 2 pontos melhor que o G1 | **refutada**: 58,4 → 57,9 % (−0,6) |
| **H4** | a taxa menor não custa no português | BRESSAY ≤ G1 + 1 ponto | **confirmada**: 24,2 → 23,2 % (melhor) |

Pela regra de decisão (H1, H4 e H2 ou H3), **a taxa 2,5e-5 é adotada**.

## 4. O que isso quer dizer

* **A taxa de 5e-5 era alta para a mistura.** Com metade da taxa, o leitor esquece menos o que já sabia (GNHK
  14,5 %, abaixo até do leitor sem treino) e aprende os acentos melhor. No EXP-045, a mesma troca sem o GNHK na
  lista (D2 → G3) já reduzia o esquecimento; com a mistura, passou a ajudar também o português.
* **Um G1 com uma semente só enganava um pouco.** O G1 da semente 1234 (23,3 %) era o melhor dos dois; a média é
  24,2 %. A receita nova se compara com a média.
* **As páginas do autor não respondem nem à taxa nem à mistura.** Ficam entre 57,8 % e 58,8 % em todas as
  execuções com a lista do G1. O que as melhorava era mais BFL (D2: 53,1 %). Em 62 linhas de 512 px, isso pode ser
  efeito do tamanho da imagem, que nenhuma das receitas trata.

## 5. Decisão

**Receita de dados e de treino do leitor geral: lista G1 (BFL 75 % + GNHK de treino 25 %), taxa 2,5e-5, 392
passos de 16, margem 640 px.** Ela continua `EXPERIMENT_ONLY` por causa da BFL. Nenhum modelo vai ao produto até
os autores da BFL responderem sobre a licença (mensagem com o usuário).

**Próximos passos possíveis** (decisão do usuário; nada foi iniciado):
1. Treino mais longo com a taxa nova (o EXP-044 testou 4× os passos só com 5e-5 e com outros dados).
2. Medir em fotos de 512 px de outras pessoas para separar o efeito do tamanho da imagem nas páginas do autor.
3. A decisão de dados do EXP-047 continua aberta: CLUL/FLY, autores da BFL e do BRESSAY, ou coleta com pessoas
   conhecidas.

## 6. Limites

* **Duas sementes por condição.** O ganho nos acentos passa da diferença entre sementes; o do BRESSAY, não.
* **GNHK teste não é domínio nunca visto**, porque o GNHK de treino está na lista (como no EXP-045).
* **Só duas taxas.** Uma taxa ainda menor ou um agendamento de taxa não foram testados.
* **As páginas do autor são poucas** (62 linhas) e de 512 px.
