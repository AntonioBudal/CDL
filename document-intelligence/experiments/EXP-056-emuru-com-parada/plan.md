# Plano: EXP-056 — Emuru com a parada corrigida

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-05 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado do EXP-055 sem alteração** (importado pelo caminho, com o `WORK` trocado para
  `D:\Leitorum-DI\trabalho\exp-056`):
  * `texts.sentences`, `render` (degradação, fontes, listas E1/F1);
  * `generate.check_hashes`, `load_model`, `style_tensor`;
  * `c0_read`, `prepare`, `run` (treino, medida, autor A2) e `decide` (`gates`, `decide`, `main`).
* **Novo no EXP-056:**
  * `generate_stop` (`harness/gen.py`): o laço com cache do `fast.py` do EXP-055, copiado, devolvendo também se
    parou, e o teto por frase;
  * a escolha dos estilos longos;
  * a nova tentativa;
  * o piloto estratificado por acento.
* **Ambientes:** `emuru` (geração), `ft` do EXP-014 (C0, treino, medida), subprojeto (frases, estilos,
  degradação, listas, decisão).
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-056\`, com a mesma estrutura do EXP-055; leitores em
  `D:\Leitorum-DI\modelos\exp-056\`.

## Etapas

### 1. Estilos e frases (`harness/prepare_inputs.py`, ambiente do subprojeto)

* `pick_long_styles(rows, seed)`: uma linha por foto, com texto e largura entre 384 e 768 px a 64 px de
  altura; fotos sem nenhuma ficam de fora.
* `token_cap(text)`: `ceil(1,5 × len(text) × 23,4 / 8)`, limitado a [16, 256].
* `pilot_split(sentences, k)`: as primeiras *k* frases com acento e as primeiras *k* sem, na ordem do sorteio.
* `frases.json`:
  * 80 do piloto (40 + 40) e depois N frases;
  * semente `exp-056`;
  * uma lista de 3 estilos sorteados por frase (a 1ª e as 2 tentativas a mais), o teto e a semente da
    degradação.

### 2. Geração (`harness/gen.py`, ambiente `emuru`)

* **Para cada frase fora do cache:**
  * espera 0,5 GB livres;
  * tenta cada estilo da lista em ordem, até um parar;
  * grava a linha limpa, o número de tentativas, o tempo somado e se parou (`geracao.json`).
* **Semente por tentativa:** `torch.manual_seed` de `"{semente}-{tentativa}"`.
* **No fim:** o pico de memória e a mediana do tempo por frase.
* `--only-pilot` gera só as 80.

### 3. Piloto (`harness/pilot.py`, ambiente `ft`)

* O C0 lê as linhas que pararam. Falha é CER > 80 % ou frase que não parou em nenhuma tentativa.
* P1–P3 pelo `gates` do EXP-055, com o tempo somado.
* Descrição com e sem acento, e das tentativas.
* Grava `piloto.json`.

### 4. Se passar

* `gen.py --n N`.
* O C0 lê as N para o filtro.
* `render` (E1/F1).
* `prepare` (listas e ciclos no catálogo).
* `run` (treino do E1 e do F1, medida, autor A2).
* `decide`.

Os passos são os do EXP-055, com os caminhos do EXP-056.

### 5. Testes (`tests/test_exp056.py`, dados fictícios)

* `pick_long_styles`: respeita 384 e 768 px nos dois limites, uma por foto, ignora texto vazio.
* `token_cap`: 1 caractere dá 16; 37 caracteres dão 163; 200 caracteres dão 256.
* `pilot_split`: 40 com acento e 40 sem, na ordem, sem repetir.
* `attempts` (a lógica da nova tentativa, com um gerador falso):
  * para na 1ª;
  * para na 3ª;
  * nunca para (falha com 3 tentativas);
  * o tempo é somado.

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| A nova tentativa encarece o tempo | P2 usa o tempo somado por frase |
| Estilos longos deixam a geração mais lenta (mais contexto) | o cache faz o estilo custar uma vez; P2 mede |
| O teto corta frases que parariam depois | folga de 1,5×; quantas batem no teto vai para o relatório |
| Acentos continuam ruins | descritos no piloto; H3 mede o efeito no leitor |
| Pouca RAM | as mesmas esperas do EXP-055; retomável |
