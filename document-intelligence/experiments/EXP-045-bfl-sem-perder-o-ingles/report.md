# EXP-045 — Relatório: BFL sem perder o inglês

* **Data:** 2026-11-24 a 2026-11-25 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Números:** [resultados.json](./resultados.json) (só medidas, sem texto)
* **Dados e modelos:** `D:\Leitorum-DI\` (catálogo, listas, modelos de experimento), fora do Git. Nenhum modelo
  deste experimento vai ao produto.

## 1. Resumo

1. **Um quarto de inglês em foto basta.** Com BFL 6 mil + GNHK de treino 2 mil (G1), o BRESSAY fica em
   **23,3 %** (D2: 23,0 %) e o GNHK volta a **15,0 %**, o mesmo do leitor sem treino (15,1 %). É a primeira
   condição que passa na regra completa. **G1 é a vencedora** e vira a receita de dados do leitor geral.
2. **Metade de inglês protege um pouco mais e custa um pouco no português.** G2 dá GNHK 14,0 % e BRESSAY 23,9 %.
   Também passa, mas perde para o G1 no BRESSAY.
3. **Treinar com mais cuidado não basta.** A lista do D2 com metade da taxa (G3) dá o melhor BRESSAY (22,8 %) e
   os melhores acentos (30,8 %), mas o GNHK fica em 18,3 %, acima do limite de 17,1 %.
4. **O preço do inglês está nas páginas do autor:** 58,1 % no G1 contra 53,1 % no D2 (H4 refutada). Em 62
   linhas de 512 px, a diferença está perto do ruído medido entre sementes (2,0 pontos), mas vai no mesmo sentido
   da perda de acentos (32 % → 37 %).

## 2. Resultados

CER de linha (WER e acentos no BRESSAY). Receita do EXP-044: ajuste fino do PP-OCRv6 small, 392 passos de 16
linhas, margem 640 px, semente 1234, modelo final. Mesmas medidas do EXP-031P e do EXP-044.

| Condição | Dados | Taxa | BRESSAY | WER | Acentos | GNHK | Autor | Regra |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| C0 | nenhum (EXP-031P) | — | 29,9 % | 73,1 % | 76,0 % | 15,1 % | 65,8 % | — |
| D2 | BFL 8 mil (EXP-044) | 5e-5 | 23,0 % | 63,5 % | 32,1 % | 20,5 % | **53,1 %** | não (GNHK) |
| **G1** | BFL 6 mil + GNHK 2 mil | 5e-5 | **23,3 %** | 62,9 % | 36,6 % | 15,0 % | 58,1 % | **sim** |
| **G2** | BFL 4 mil + GNHK 4 mil | 5e-5 | 23,9 % | 64,2 % | 41,5 % | **14,0 %** | 60,1 % | sim |
| **G3** | BFL 8 mil (lista do D2) | 2,5e-5 | 22,8 % | 62,8 % | **30,8 %** | 18,3 % | 55,8 % | não (GNHK) |

Limites: BRESSAY ≤ 26,9 % (C0 − 3) e GNHK ≤ 17,1 % (C0 + 2).

**Ruído.** A vencedora fica a 3,6 pontos do limite do BRESSAY e a 2,1 do GNHK. As duas margens passam de
1,5 ponto, então pela spec não houve repetição com a semente 4321. As diferenças entre G1, G2 e D2 no BRESSAY
(0,3 a 0,9 ponto) estão dentro do ruído de uma semente (1,4 ponto no EXP-031P). Na prática, as três empatam no
português, e o que as separa é o GNHK.

**Treino.** De 70 a 100 min por condição em CPU, um por vez. O G1 esperou memória livre antes de começar. Cada
lista é um ciclo `experimento` no catálogo: run-0011 (G1), run-0012 (G2), run-0013 (G3, mesmos itens do D2).

## 3. Hipóteses

| # | Hipótese | Resultado |
| :--- | :--- | :--- |
| **H1** | um quarto de inglês em foto basta: G1 passa na regra | **confirmada**: 23,3 % e 15,0 % |
| **H2** | mais inglês protege mais e custa no português | **confirmada**, com diferenças pequenas: GNHK 15,0 → 14,0 %, BRESSAY 23,3 → 23,9 % |
| **H3** | treinar com mais cuidado basta: G3 passa | **refutada**: GNHK 18,3 % > 17,1 % |
| **H4** | o inglês não atrapalha a letra do autor: autor(G1) ≤ 55,1 % | **refutada**: 58,1 % |

## 4. A fonte nova

### GNHK, divisão de treino (`APPROVED`, CC BY 4.0)

* São 515 fotos de celular, nenhuma em comum com as 172 do teste. Delas saíram **5.917 linhas**. Outras 1.828
  ficaram de fora por terem palavra impressa ou marca especial, pela mesma regra do GNHK teste (EXP-009).
  Nenhuma tinha caractere fora do dicionário do leitor.
* O recorte é o do EXP-009: retângulo mínimo da linha, desentortado, com a foto reduzida a no máximo 2.048 px.
* **Evidência de licença:** a página da GoodNotes não traz a licença. O catálogo guarda como termos o README do
  repositório oficial no GitHub, que declara CC BY 4.0; a API do GitHub também dá `cc-by-4.0`.
* As linhas saem com cota igual por foto. O GNHK não identifica quem escreveu, e o id da foto faz o papel de
  pessoa.

## 5. O que isso quer dizer

* **O GNHK piorava por esquecimento, não por conflito.** Com só 25 % de linhas de inglês em foto, o leitor
  mantém o que já sabia e ainda aprende o português da BFL quase inteiro. A taxa menor (G3) reduz o esquecimento
  pela metade, mas não o evita.
* **O português vem da BFL, e o volume dela pode cair.** De 8 mil para 6 mil linhas da BFL, o BRESSAY quase não
  muda (23,0 → 23,3 %). Com 4 mil, perde 0,9 ponto.
* **Os acentos são o que mais sente a mistura:** 32 % (D2) → 37 % (G1) → 42 % (G2). Menos BFL, menos acento
  visto. O G3 é o melhor nos acentos (31 %). Uma taxa menor combinada com a mistura do G1 não foi testada.
* **As páginas do autor seguem a BFL mais de perto que o BRESSAY.** É a medida em que o inglês mais custa.
  Medida pequena, mas consistente com os acentos.

## 6. Decisão

**G1 passa na regra com o menor CER no BRESSAY e vira a receita de dados do leitor geral: 75 % português
moderno à mão (BFL) + 25 % inglês em foto (GNHK de treino).**

* A receita segue `EXPERIMENT_ONLY` por causa da BFL. Nenhum modelo vai ao produto até os autores da BFL
  responderem sobre a licença (mensagem com o usuário).
* Com a receita definida, a E4' da [estratégia v3](../../docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)
  pode ser destravada, mas o volume de BFL já está todo no catálogo (11.923 linhas). Escalar agora pede **outra
  fonte de português moderno à mão** com licença para produto.

**Próximos passos possíveis** (decisão do usuário; nada foi iniciado):
1. G1 com taxa 2,5e-5, para tentar recuperar os acentos e as páginas do autor sem perder o GNHK.
2. Busca dirigida a manuscrito moderno em português com licença aberta, para escalar a receita sem depender da
   BFL.

## 7. Limites

* **GNHK teste não é mais domínio nunca visto.** Com o GNHK de treino na mistura, a medida responde se o leitor
  manteve o inglês em foto, não se generaliza para foto nova. O GNHK não identifica pessoas: a mesma pessoa pode
  estar em fotos de treino e de teste.
* **Licença da BFL** sem resposta, como no EXP-044.
* **Uma semente por condição.** As diferenças no BRESSAY entre G1, G2 e D2 estão dentro do ruído; a decisão se
  apoia no GNHK, onde as diferenças são maiores.
* **As páginas do autor são poucas** (62 linhas) e de 512 px.
