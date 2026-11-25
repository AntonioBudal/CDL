# Plano: EXP-045 — BFL sem perder o inglês

**Spec:** [spec.md](./spec.md) · **Data:** 2026-11-24 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `train.py` e `evaluate.py` do EXP-031P (ambiente `EXP-014/envs/ft`), pelos invólucros do EXP-044;
  * `run.py` do EXP-044, com `WORK` e `MODELS` trocados para `D:\Leitorum-DI\trabalho\exp-045` e
    `D:\Leitorum-DI\modelos\exp-045`, e repasse do `--lr` ao treino;
  * `pick.py` do EXP-044 (cotas por chave);
  * as medidas de `trabalho\exp-031p\medida\`, copiadas;
  * o recorte de linha do EXP-009 (`crop.py`: retângulo mínimo da linha, desentortado por perspectiva), o mesmo
    usado para montar o GNHK teste.
* **Catálogo:** fonte nova `gnhk` (`APPROVED`), linhas com `Catalog.ingest_line` e ciclos com `start_run`.

### GNHK de treino

1. Ler `train_data.zip` em `C:\Users\User\caderno\document-intelligence\dataset\raw\exp-007\gnhk\`, só leitura.
   Os ids de foto são conferidos contra o `test_data.zip`: nenhum pode coincidir.
2. Linhas pelo `line_idx` das palavras. Seguindo o EXP-009, fica de fora a linha que tiver alguma palavra
   impressa (`type` ≠ `H`) ou marca especial (`%…%`).
3. Texto da linha: as palavras em ordem horizontal, separadas por espaço, exatamente como no GNHK teste.
4. Recorte pelo `crop_line` do EXP-009, na mesma escala (lado maior ≤ `MAX_SIDE`). O catálogo grava no padrão
   dele.
5. Linhas com caractere fora do dicionário do leitor são descartadas e contadas.
6. Metadados: `language="en"`, `split="train"`, `writer=<id da foto>` (o GNHK não identifica a pessoa).
7. Licença: guardar a página oficial do GNHK como termos da fonte. Se não for acessível sem cadastro, registrar a
   nota `VERIFIED` do EXP-007 e o link.

### Listas e treino

| Condição | Lista | Comando |
| :--- | :--- | :--- |
| G1 | BFL 6 mil (cota por pessoa) + GNHK 2 mil (cota por foto) | `run.py train --cond G1` |
| G2 | BFL 4 mil + GNHK 4 mil | `run.py train --cond G2` |
| G3 | a lista do D2 do EXP-044, copiada; o ciclo novo usa os mesmos itens | `run.py train --cond G3 --lr 2.5e-5` |

Cada condição é avaliada logo depois do treino com `run.py evaluate`. Os resultados vão para
`trabalho\exp-045\resultados.json`, e a tabela do relatório traz o C0 e o D2 copiados.

## Orçamento

| Item | Custo estimado |
| :--- | :--- |
| Ingestão do GNHK | ~10 min |
| Treino | ~1 h por condição (3 h no total) |
| Avaliação | ~15 min por condição |
| Espaço final no D: | ~0,5 GB (linhas e modelos) |

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| O GNHK teste deixa de ser domínio nunca visto | declarado na spec; o BRESSAY e o autor seguem fora do treino |
| A mesma pessoa em fotos de treino e de teste (o GNHK não identifica quem escreveu) | divisão oficial por foto, conferida sem sobreposição; registrado como limitação |
| A página de licença pede cadastro | não contornar; usar a nota `VERIFIED` do EXP-007 |
| Ruído entre condições | repetir a vencedora com a semente 4321 se ficar a < 1,5 ponto de um limite |
| Máquina compartilhada | treino retomável, espera de RAM, um por vez |
