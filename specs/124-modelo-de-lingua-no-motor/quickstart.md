# Quickstart e validação: Modelo de Língua na Leitura

**Data:** 2026-12-10 · **Máquina:** i5-8265U, 8 GB, Windows 11 · só páginas sintéticas e dados fictícios.
O BRESSAY, o GNHK e as linhas do autor entraram só na conferência local, que imprime contagens.

## Ligar, desligar, conferir

```powershell
motor\.venv\Scripts\python -I -m leitorum_motor check
```

* Com o bloco `language_model` no `config.json` (o padrão), o `check` informa os dois modelos de língua.
* Sem o bloco, a leitura é a gulosa de antes.
* Um SHA-256 diferente ou um `license_status` diferente de `VERIFIED` dá o código 3.

## SC-001 — paridade com o EXP-059

O teste usa `document-intelligence/experiments/EXP-059-…/harness/paridade.py`. Para cada linha, ele roda o
código do motor: preparo, ONNX, guloso, poda das colunas e escolha por linha com os `.lm.gz`.

| Conjunto | Linhas | Guloso ≠ G0 do experimento | Leitura ≠ Dp do experimento |
| :--- | ---: | ---: | ---: |
| BRESSAY teste | 2.000 | 0 | **0** |
| GNHK teste | 1.918 | 0 | **0** |
| autor (A2) | 62 | 0 | **0** |

Os arquivos exportados também repetem as contagens dos modelos do experimento (`exportar.py` confere). Duas
exportações seguidas dão o mesmo SHA-256.

## SC-002 — sem o bloco, nada muda

Nas quatro páginas sintéticas, o motor novo sem o bloco `language_model` dá o mesmo resultado do motor antes da
feature: mesmo texto, mesma confiança e mesma caixa em todas as 237 linhas.

As 458 linhas da paridade da 086 (páginas do EXP-022) não foram relidas (desvio). O guloso do motor já foi
conferido nas 3.980 linhas do SC-001, e sem o bloco o motor segue o mesmo caminho de código de antes.

Com o bloco, a confiança é a mesma em todas as linhas (FR-005). O texto muda em 2 das 237 linhas, todas da
página de letra minúscula.

## SC-003 e SC-004 — tempo e memória

Medida com o motor real em processo novo, como o backend o chama. O pico é a memória comprometida do processo
do motor, medida por um *job object* do Windows.

| Página sintética | Antes: tempo | Com modelo de língua: tempo | Antes: pico | Com modelo de língua: pico |
| :--- | ---: | ---: | ---: | ---: |
| 1200 × 800, 3 linhas | 2,6 s | 5,7 s | 482 MB | 733 MB |
| **12 MP, 29 linhas** | **5,5 s** | **10,1 s** | 804 MB | 1.054 MB |
| 12 MP, 72 linhas (ampliação 2×) | 11,4 s | 17,0 s | 1.086 MB | 1.335 MB |
| 12 MP, 133 linhas (ampliação 3×) | 16,3 s | 22,0 s | 1.266 MB | **1.518 MB** |

* **SC-003 passa:**
  * a página de 29 linhas leva +4,6 s (limite +5 s) e fica em 10,1 s (limite 20 s);
  * ~3 s do acréscimo são fixos, porque o motor carrega os modelos e refaz os totais a cada página;
  * fora do critério: a página de 133 linhas minúsculas passa de 20 s (22,0 s), mas fica bem abaixo do
    tempo-limite do serviço (120 s).
* **SC-004:**
  * o pico máximo sobe de 1.266 para 1.518 MB;
  * pela regra da 088 (pico + 1 GiB, arredondado para cima em múltiplos de 256 MB), o mínimo de memória
    comprometível passa de **2.304 para 2.560 MB** (`DEFAULT_DIGITIZE_MIN_FREE_MB`).
* **Melhoria possível, se o tempo apertar:** gravar os totais (`stats`) no próprio arquivo (formato `/2`). Isso
  tiraria parte dos ~3 s fixos. Pede medida antes.

## SC-006 — suítes

| Suíte | Resultado |
| :--- | :--- |
| `pytest` do backend (motor do worktree) | 912 passaram, 1 pulado; os 7 testes do motor real passaram |
| `npm test` | 825 passaram |
| `npm run build` | ok |
