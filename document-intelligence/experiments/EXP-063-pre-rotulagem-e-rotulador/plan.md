# Plano: EXP-063 — Pré-rotulagem local e protótipo mínimo do rotulador

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-13 · **Status:** `APPROVED` (2026-12-13)

## Contexto técnico

* **Reaproveitado:**
  * do EXP-059: `site_reader.py` (preparo e guloso do motor), a poda das colunas e `decode_rows`;
  * do EXP-061: o ONNX do E1 (`D:\Leitorum-DI\trabalho\exp-061\onnx\`) e a escolha de α e β do E1d;
  * do motor: o modelo de língua `leitorum-lm/1` (Dp);
  * da F-DI-13.01: o servidor local e o padrão de página de `tools/anotar/`;
  * do catálogo: `ingest_line`, com origem e licença.
* **Ambientes:** probabilidades no ambiente `ft` do EXP-014 (`onnxruntime`); decodificação, modelo de tempo e
  protótipo no ambiente do subprojeto.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-063\` (probabilidades, rascunhos, tempos), fora do Git.

## Etapas

1. **Conjuntos (`harness/conjuntos.py`):**
   * LdoD 1.165 e TraPrInq 500 (sorteio `exp-063`) a partir do catálogo;
   * BRESSAY val 500 e GNHK val 500 pelo manifesto `splits/validacao-v1.json`, conferindo os SHA-256.
2. **Probabilidades (`harness/probs.py`, ambiente `ft`):** leitor do site e E1 nos quatro conjuntos, com a poda
   do EXP-059.
3. **Rascunhos (`harness/rascunhos.py`):** P0 guloso; P1 e P2 com o modelo de língua (α e β do motor para P1, do
   E1d para P2). Guarda texto (só em `D:`), confiança e CER por linha.
4. **Modelo de tempo (`harness/tempo.py`):** função pura com as constantes do §4 da spec; trechos errados pelo
   alinhamento de Levenshtein; ritmo na fila inteira e na primeira metade.
5. **Protótipo (`tools/rotular/`):**
   * `fila.py` monta a fila (recorte de 64 px + rascunho, ordenada pela confiança);
   * `server.py` serve a página e grava aprovações, descartes e tempos;
   * aprovação → `Catalog.ingest_line(fonte="rotulador-<origem>", …)` com o item de origem e o pré-rotulador.
6. **Decisão (`harness/decide.py`):** H1–H3, regra da spec, `resultados.json`.
7. **Sessão do usuário (opcional, H3):** 20 min no LdoD com o protótipo; sem ela, H3 fica "não medida".

## Testes (`tests/test_exp063.py` e `tests/tools/test_rotular.py`)

* **Modelo de tempo:** casos à mão (linha certa, um trecho errado, dois trechos, linha ruim).
* **Fila:** ordem pela confiança; descarte e aprovação gravados.
* **Catálogo:** a aprovação cria o item com origem e licença herdadas, num catálogo descartável (`tmp_path`).
* Só dados fictícios.

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| O modelo do §4 otimista demais | a H3 mede contra uma sessão real; sem ela, o relatório marca "estimativa" |
| LdoD com rascunhos e riscados infla o erro | descrever TraPrInq e BRESSAY ao lado; o portão é no LdoD porque é a fonte real |
| Memória com dois leitores | um conjunto e um leitor por vez, com espera de RAM |
