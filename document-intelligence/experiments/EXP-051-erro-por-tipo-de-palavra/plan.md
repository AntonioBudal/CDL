# Plano: EXP-051 — De onde vem o erro do autor: palavras curtas, números e símbolos

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-02 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do `evaluate.py` do EXP-031P: `norm`, `load`, `decode`, `tensors`, `freeze_batchnorm`, `wait_ram`;
  * o modelo `D:\Leitorum-DI\modelos\exp-048\R1.pt`;
  * os conjuntos `D:\Leitorum-DI\trabalho\exp-031p\medida\{bressay,autor}.json`.
* **Ambientes:** a leitura usa o ambiente `ft` do EXP-014 (torch). A repartição roda no ambiente do
  subprojeto, sem torch.
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-051\`, com as leituras (poucos MB).

## Etapas

### 1. Leitura (`harness/read.py`, ambiente `ft`)

Carrega o R1 e lê os dois conjuntos com a mesma ordem e os mesmos lotes do `measure` do EXP-031P. Grava
`trabalho\exp-051\leituras.json` com `{conjunto: [{id, ref, hyp}]}`.

Não imprime texto, só o CER recalculado de cada conjunto para a conferência (57,75 % e 23,15 %). Leva cerca de
10 min.

### 2. Repartição (`harness/decompose.py`, ambiente do subprojeto)

* `word_class(token)`: números e símbolos, curta ou comum, pelas regras da spec.
* `char_owner(ref)`: a classe de cada caractere da referência, com o espaço como classe própria.
* `attribute(ref, hyp)`: refaz a distância de edição e percorre o caminho de volta, somando trocas, omissões e
  inserções por classe, com a regra da spec para a inserção. Em cada linha, a soma das classes tem de dar a
  distância total.
* Por conjunto:
  * caracteres, erros, CER e parte do erro por classe;
  * ganho se perfeita;
  * trocas, omissões e inserções;
  * razão de tamanho por linha: mediana, quartis e linhas abaixo de 0,7.
* Mistura trocada: soma, nas classes, da fração do BRESSAY × CER do autor.
* H1–H4 e a decisão.

Grava o `resultados.json` do experimento, só com números. Por linha do autor: id, caracteres, erros por classe e
razão de tamanho.

### 3. Testes (`tests/test_exp051.py`, dados fictícios)

* classe de palavra: pontuação nas pontas, número, símbolo, 1–2 letras, 3 letras ou mais;
* repartição: troca, omissão e inserção (no meio, no começo e junto a espaço) caem na classe certa, e a soma bate
  com a distância;
* mistura trocada com números simples;
* H1–H4 nos limites (8,6 contra 8,7; 4,9 contra 5,0; 24,9 contra 25,0).

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| Leitura diferente da do EXP-048 (ordem dos lotes) | a conferência exata do CER barra; se falhar, parar e investigar |
| Caminho do alinhamento não é único | regra fixa de desempate (a do `align`: troca, depois omissão, depois inserção), registrada como limite |
| "Ganho se perfeita" não é exato (o alinhamento mudaria) | declarado como aproximação no relatório |
| Classe de números e símbolos muito pequena | o resultado dela vale como teto, como a spec prevê |
| Memória ocupada por jogos | `wait_ram(1,5 GB)` antes de carregar o modelo |
