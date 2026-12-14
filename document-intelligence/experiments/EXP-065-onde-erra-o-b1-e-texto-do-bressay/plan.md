# Plano: EXP-065 — Onde o B1 erra, e o texto do BRESSAY no modelo de língua

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-14 · **Status:** `APPROVED` (2026-12-14)

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-064: os ONNX do B1 e do B1-s4321 (`D:\Leitorum-DI\modelos\exp-064\`, SHA-256 em `export.json`), as
    probabilidades gravadas (`D:\Leitorum-DI\trabalho\exp-064\probs-B1*`) e o `probs.py` (para o
    desenvolvimento);
  * do EXP-059: `run.py` (`decode_rows`, construção, `memory_child`), `lmtools.prune` e `choose_k`;
  * do EXP-057: `CharLM`, `corpus.needles` e `corpus.contaminated`;
  * do EXP-051/057: as contas de CER e a repartição em omissão, troca e inserção (`r057.measure`).
* **Desenvolvimento do BRESSAY:** `dataset/processed/exp-014/val.json` (validação oficial, 4.609 linhas) menos os
  500 ids de `splits/validacao-v1.json`, com o SHA-256 da imagem conferido para os que ficam de fora.
* **Texto do BRESSAY treino:** as transcrições das linhas `upe-bressay` com `split = train` no catálogo
  (19.565), lidas do catálogo e não do zip.
* **Ambientes:** probabilidades do desenvolvimento no ambiente `ft` do EXP-014; o resto no ambiente do
  subprojeto (`uv run`).
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-065\`.

## Etapas

1. **Desenvolvimento (`harness/conjuntos.py`):**
   * monta a lista de 4.109 linhas;
   * confere que nenhuma está na val 500 nem no catálogo de treino (por id e por página);
   * grava `dev.json` só no D:.
2. **Probabilidades do desenvolvimento (`harness/probs_dev.py`, ambiente `ft`):** B1 e B1-s4321, mesmo preparo e
   poda do EXP-064; o SHA-256 do ONNX é conferido contra o `export.json` do EXP-064.
3. **Modelos de língua (`harness/construir.py`):**
   * texto do BRESSAY treino do catálogo, com a regra de contaminação contra val 500, desenvolvimento e teste;
   * K1 (PTPD + BRESSAY) e K2 (PTPD + 3× BRESSAY), com ordem, alfabeto e pico de memória como no EXP-059, e as
     podas k = 2 e 3;
   * D é o PTPD do EXP-059, sem reconstruir;
   * grava contagens (linhas, linhas tiradas, caracteres, n-gramas), sem texto.
4. **Memória (`construir.py memoria`):** um processo novo por (condição, k), como o `memory_child` do EXP-059.
   Os pares acima de 300 MB saem da grade.
5. **Validação (`harness/decodificar.py validar`):** grade α × β × k na val 500, para D, K1 e K2, duas sementes;
   escolha de D* e K*.
6. **Teste (`decodificar.py testar`):** D* e K*, duas sementes, nos quatro conjuntos de teste; tempo por linha.
7. **Análise (`harness/analisar.py`):** pergunta 1 sobre o desenvolvimento, com D*, guloso e modelo de língua.
   Só números.
8. **Decisão (`harness/decide.py`):** H1–H4 e `resultados.json`.
9. **Fechamento:**
   * `report.md`;
   * `CLAUDE.md`, doc 10 (linha E3.1t) e o roadmap 12 (passo A1);
   * commit e merge. Push só com aprovação.

## Custo

* **Probabilidades do desenvolvimento:** 2 × 4.109 linhas, ~25 min.
* **Modelos de língua:** ~10 min cada; o pico do EXP-059 foi < 3 GB.
* **Validação:** 3 condições × 12 pontos × até 3 podas × 500 linhas × 2 sementes, ~0,05 s por linha. Cerca de
  3 h no pior caso; as podas fora da memória saem antes.
* **Teste:** 2 × 2 × 5.145 linhas, ~20 min.
* **Total:** ~4 h, sem treino; em segundo plano, com espera de RAM.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| O BRESSAY K* passa por decorar redações do mesmo tema | Contaminação por linha inteira, relatada; H2 vigia autor e LdoD; o relatório diz quantas linhas do teste têm uma linha de treino a distância ≤ 10 % (paráfrase) |
| O modelo maior não cabe nos 300 MB | Podas k = 2 e 3, escolhidas pela tolerância de 0,3 ponto; sem poda que caiba, H4 refutada |
| A análise vira escolha pelo teste | A análise usa só desenvolvimento e val 500; o teste só entra nas hipóteses |
| Algum trecho de texto escapa para o relatório | `resultados.json` e o relatório só com números; teste automatizado confere que a saída não tem campos de texto |
