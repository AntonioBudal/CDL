# Plano: EXP-047 — LdoD na receita

**Spec:** [spec.md](./spec.md) · **Data:** 2026-11-28 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `sources.ldod_pages`, `sources.link` e `sample.fetch_powershell` do EXP-046;
  * `detect.py` do EXP-046 (invólucro do `bfl_detect.py` do EXP-044, ambiente do motor);
  * `align.align_detail`, `align.accept` e `pick.by_key` do EXP-044;
  * `run.py` do EXP-045 (treino e avaliação do EXP-031P), com `WORK` e `MODELS` trocados para
    `D:\Leitorum-DI\trabalho\exp-047` e `D:\Leitorum-DI\modelos\exp-047`;
  * as medidas de `trabalho\exp-031p\medida\`, copiadas.
* **Catálogo:** a fonte `ldod-uc` já existe (EXP-046). As linhas entram com `ingest_line` e os ciclos com
  `start_run`.

## Etapas

### 1. Coleta do LdoD

1. Ler a lista de documentos (`/source/list`) e ficar com os marcados como manuscrito: link da transcrição
   autoral e fac-símiles em ordem.
2. Para cada documento, buscar a página da testemunha e tirar dela o identificador interno da transcrição.
   Depois baixar a transcrição autoral com riscados, acréscimos e substituições marcados
   (`del=true&ins=true&subst=true`).
3. Guardar o documento só se o número de páginas da transcrição for igual ao de fac-símiles. Senão, ele sai,
   contado por motivo.
4. Baixar os fac-símiles. Manifesto JSONL com endereço, data, SHA-256 e licença. Uma requisição por segundo,
   retomável.

Pasta: `D:\Leitorum-DI\trabalho\exp-047\ldod\` (`html/`, `paginas/`, `fonte/`, `manifesto.jsonl`).

### 2. Filtro de datilografado

O leitor atual lê página datilografada muito melhor que a letra de Pessoa. Na amostra do EXP-046, o CER de página
ficou em 58 %, com páginas datilografadas no meio.

1. Calcular o CER de página do leitor atual contra a transcrição autoral.
2. Calibrar um limite nas 19 páginas da amostra do EXP-046, que já foram vistas: a página datilografada tem CER
   bem menor.
3. Conferir a olho uma folha de miniaturas das páginas perto do limite.
4. Páginas abaixo do limite saem, contadas.

Se o CER não separar os dois grupos, a separação passa a ser a olho, em folhas de miniaturas de todas as
páginas, e o tempo fica registrado.

### 3. Linhas e ingestão

* Detecção e leitura com o motor (`detect.py`). Alinhamento com o método da BFL, pré-registrado no EXP-046 e
  conferido a olho: `align_detail`, trecho que cobre exatamente uma linha limpa (`link`), palavra partida fora,
  CER ≤ 0,45 e ≥ 3 palavras.
* Ingestão em `ldod-uc`: `script="manuscript"`, `split="train"`, `language="pt"`, `writer="pessoa"`,
  `acquired_via="exp-047"`. O endereço do item é o fac-símile com o número da linha.
* Conferência a olho de 50 linhas aceitas, sorteadas, em folhas de contato no D:. Conta rótulos errados e linhas
  datilografadas (H3).

### 4. Listas, treino e avaliação

| Condição | Lista | Comando |
| :--- | :--- | :--- |
| L1 | BFL 3 mil (cota por pessoa) + LdoD 3 mil (ou tudo, se houver menos) + GNHK 2 mil (cota por foto) | `run.py train --cond L1` |
| L2 | LdoD todo + GNHK = LdoD ÷ 3 | `run.py train --cond L2` |

Cada lista é um ciclo `experimento`. Treino um por vez, com espera de RAM, e avaliação logo depois. A tabela do
relatório traz o C0 e o G1 copiados.

## Orçamento

| Item | Custo estimado |
| :--- | :--- |
| Coleta do LdoD (~440 documentos, ~830 páginas, ~1.700 requisições) | ~1 h |
| Detecção e leitura | ~5 s por página, ~1 h 10 min |
| Treino | ~1 h 30 min por condição (3 h) |
| Avaliação | ~15 min por condição |
| Espaço no D: | ~1,5 GB de fac-símiles + ~0,5 GB de linhas e modelos |

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| Uma mão só: o modelo decora a letra de Pessoa | é a pergunta do experimento; o BRESSAY e o autor medem a transferência |
| Páginas datilografadas passam | filtro por CER calibrado e conferido; H3 mede o que sobra |
| Ortografia de 1913–1935 ("escripto", "commigo") diferente da atual | registrado como limitação; a régua mede o efeito |
| Rendimento menor que o previsto (< 3 mil linhas) | L1 completa com BFL; L2 usa o que houver e registra o tamanho |
| Servidor do LdoD lento ou fora | coleta retomável, com pausa; não contornar |
| Ruído entre condições | repetir com a semente 4321 se ficar a < 1,5 ponto de um limite decisivo |
