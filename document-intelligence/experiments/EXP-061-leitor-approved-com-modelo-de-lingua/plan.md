# Plano: EXP-061 — Leitor treinado só com dados `APPROVED`, com o modelo de língua do site

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-11 · **Status:** `DONE` (2026-12-11, [relatório](./report.md))

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-059:
    * `site_reader.py` (o preparo e o guloso do motor);
    * de `probs.py`, os conjuntos (`sets()`) e a poda das colunas;
    * de `run.py`, `decode_rows` e a medida;
    * os modelos PTPD e ENPD (`D:\Leitorum-DI\trabalho\exp-059\modelos\`);
    * as medidas do Dp (`teste-medidas.json`), que são relidas;
  * do EXP-031P: `evaluate.py` (`load`, `freeze_batchnorm`, normalização);
  * do EXP-017: o roteiro de exportação (`torch.onnx.export`, opset 17, lote e largura dinâmicos, `character`
    nos metadados).
* **Ambientes:**
  * exportação e probabilidades no ambiente `ft` do EXP-014 (PyTorch, ONNX, `onnxruntime`, OpenCV);
  * decodificação no ambiente do subprojeto.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-061\`, com `onnx\`, `probs-{semente}\`, `validacao.json`, `teste.json`
  e `teste-medidas.json`.

## Etapas

1. **Exportar (`harness/export.py`, ambiente `ft`):**
   * `E1.pt` e `E1-s4321.pt` → `onnx\E1-s1234.onnx` e `onnx\E1-s4321.onnx`, com SHA-256;
   * a diferença máxima PyTorch × ONNX em linhas fictícias de seis larguras.
2. **Probabilidades (`harness/probs.py`, ambiente `ft`):**
   * o `probs.py` do EXP-059 com o caminho do ONNX como parâmetro, para cada semente: BRESSAY val, BRESSAY,
     GNHK e autor;
   * a conferência do guloso contra o EXP-056 (folga de 1 ponto).

   A GNHK validação também é lida, só para descrição.
3. **Validação (`harness/run.py validar`):** grade α × β na BRESSAY val, com o CER médio das duas sementes, e
   a escolha do α e do β.
4. **Teste (`harness/run.py testar`):**
   * E1g e E1d de cada semente nos três conjuntos;
   * o Dp e o G0 relidos do EXP-059.
5. **Decisão (`harness/decide.py`):** H1–H3, com `resultados.json` só com números.
6. **Fechamento:**
   * `report.md`;
   * atualizar `CLAUDE.md` e os docs 08 e 10;
   * commit e merge. Push só com aprovação.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| A exportação muda a saída | Diferença máxima medida. Acima de 1e-3, a exportação para e o caso é investigado. |
| A validação favorece um α/β que só serve ao português | A regra é a da spec (só BRESSAY val). O GNHK teste mostra o efeito no inglês. |
| Memória: PyTorch + ONNX no mesmo processo | Exportar e ler em passos separados, uma semente por vez, esperando 1,5 GB livres. |
