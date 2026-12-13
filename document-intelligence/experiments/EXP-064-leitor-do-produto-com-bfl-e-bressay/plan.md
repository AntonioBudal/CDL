# Plano: EXP-064 — Leitor do produto treinado com a BFL e o BRESSAY

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-13 · **Status:** `APPROVED` (2026-12-13)

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-031P: `train.py` (espera de RAM, cópias a cada 50 passos, retomada) e `evaluate.py`, pelo invólucro
    do EXP-044 (`run.py`), como no EXP-048;
  * do EXP-045: a montagem da lista a partir dos itens do catálogo (`prepare.py`);
  * do EXP-061: `export.py` (ONNX, opset 17, diferença PyTorch × ONNX), `probs.py` (preparo do site, poda) e a
    decodificação por `decode_rows` do EXP-059;
  * do EXP-063: as probabilidades do LdoD pelo leitor do site (para o Dp) e o `conjuntos.json`.
* **Dados do BRESSAY:** `dataset/raw/exp-001/bressay.zip` (fora do Git), divisão `bressay/sets/training.txt`
  (647 páginas, 19.565 linhas); recorte exato do dataset, convertido ao formato de linha do catálogo.
* **Ambientes:** ingestão, listas, decodificação e decisão no ambiente do subprojeto; treino, exportação e
  probabilidades no ambiente `ft` do EXP-014.
* **Pastas:** `D:\Leitorum-DI\trabalho\exp-064\` (listas, probabilidades, leituras, medidas) e
  `D:\Leitorum-DI\modelos\exp-064\` (pesos e ONNX).

## Etapas

1. **Ingestão do BRESSAY (`harness/ingerir_bressay.py`):**
   * só as páginas de `training.txt`; `writer` = página, `split` = `train`, licença e situação da fonte;
   * antes de gravar, a conferência dos congelados: ids e SHA-256 contra o BRESSAY teste 2.000, a validação
     congelada e o autor. Um choque para tudo.
2. **Listas e ciclos (`harness/preparar.py`):**
   * R1p: os itens do run-0011; B1: os mesmos + 8.000 do BRESSAY treino, sorteados com semente fixa e cota por
     pessoa (todas as 647 entram);
   * um ciclo `produto` por treino (4), com receita, commit e semente; `promover-conferir` tem de passar já na
     abertura.
3. **Treino (`harness/run.py train`, ambiente `ft`):** R1p-s1234, R1p-s4321, B1-s1234, B1-s4321, um por vez, em
   segundo plano, retomável.
4. **Conferência do R1p:** guloso pelo PyTorch no BRESSAY 2.000 contra o R1 do EXP-048.
5. **Exportação e probabilidades (ambiente `ft`):** os quatro pesos → ONNX com SHA-256 e diferença máxima;
   probabilidades na BRESSAY val 500, BRESSAY 2.000, GNHK 1.918, autor 62 e LdoD 1.165.
6. **Validação (`harness/decodificar.py validar`):** grade α × β por condição na BRESSAY val, média das
   sementes.
7. **Teste (`harness/decodificar.py testar`):** guloso e com o modelo de língua, cada semente, nos quatro
   conjuntos; o Dp relido do EXP-059 e, no LdoD, decodificado das probabilidades do EXP-063.
8. **Decisão (`harness/decide.py`):** H1–H4 e o candidato, com `resultados.json` só com números.
9. **Fechamento:** `report.md`; `CLAUDE.md` e docs 08 e 10; commit e merge. Push só com aprovação. Com
   candidato, a proposta da feature do Leitorum (spec própria, fora deste experimento).

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Linha do BRESSAY teste ou validação entra no treino | A divisão oficial separa por página; a ingestão confere id e SHA-256 contra os congelados e para no primeiro choque. Teste automatizado da conferência. |
| O R1p não repete o R1 | Relatado. A decisão usa só o R1p, que é o que pode ir ao site. |
| O formato de linha do catálogo (64 px, cinza) muda o efeito do BRESSAY em relação ao EXP-014 | É o mesmo formato com que a BFL e o GNHK treinaram o R1. O relatório compara com os 13,6 % do EXP-014 só como descrição. |
| O LdoD é uma pessoa só, com rótulos ruidosos | Só compara condições (tolerância de 0,5 ponto), nunca como número absoluto. |
| Memória e tempo (~8 h no total) | Um processo por vez, espera de 1,5 GB, cópias a cada 50 passos; o trabalho segue em segundo plano. |
