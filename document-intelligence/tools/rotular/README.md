# Rotulador (protótipo do EXP-063)

Revisão de linhas no teclado: o recorte da linha (64 px) e o rascunho de um pré-rotulador; a fila começa
pelas linhas em que o leitor tem mais confiança. Roda só no seu computador (`127.0.0.1`). Spec:
[EXP-063](../../experiments/EXP-063-pre-rotulagem-e-rotulador/spec.md).

## Uso (a partir de `document-intelligence/`)

1. **Fila** a partir dos rascunhos do EXP-063 (ids do catálogo, ordenados pela confiança):

   ```powershell
   uv run python -m tools.rotular.fila --rascunhos D:/Leitorum-DI/trabalho/exp-063/rascunhos-P1.json --conjunto ldod --pre P1 --saida D:/Leitorum-DI/trabalho/exp-063/fila-ldod.json
   ```

2. **Abrir:**

   ```powershell
   uv run python -m tools.rotular.server --fila D:/Leitorum-DI/trabalho/exp-063/fila-ldod.json
   ```

   e abrir http://127.0.0.1:8767/.
3. **Rotular:**
   * `Enter` aprova o texto do campo, corrigido ou não;
   * `Delete` com o cursor no fim do texto descarta a linha (detecção ruim ou ilegível).

## O que grava

* **Aprovação:** item de linha novo no catálogo, na fonte `rotulador-<origem>`, com a licença e a situação
  da origem; em `extra`, o item de origem e o pré-rotulador.
* **Registro:** `<fila>.registro.jsonl` ao lado da fila, com ação, se houve edição e segundos por linha. Só ids
  e números, nunca texto.
* Parar e voltar retoma de onde parou.
