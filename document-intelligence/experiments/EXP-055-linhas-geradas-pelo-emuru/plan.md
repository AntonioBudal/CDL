# Plano: EXP-055 — Linhas em português geradas pelo Emuru

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-05 · **Status:** `DONE` (encerrado no piloto; desvios no [report](./report.md), §4)

## Contexto técnico

* **Reaproveitado sem alteração:**
  * o corpus em cache do EXP-031P (`D:\Leitorum-DI\trabalho\exp-031p\corpus-dominio-publico.json`), o
    `charset.json` e as fontes OFL de `dataset/fixtures/exp-002/fonts`;
  * `train.py` e `evaluate.py` do EXP-031P, pelo invólucro do EXP-044, como no EXP-048;
  * a leitura do autor no A2 (`read` do EXP-051 com `D:\Leitorum-DI\trabalho\exp-052\A2\autor.json`);
  * a lista R1 do EXP-048, de onde saem as 2 mil linhas do GNHK.
* **Ambientes:**
  * `emuru` (novo, `D:\Leitorum-DI\envs\emuru`, Python 3.11, `uv`, versões fixadas do `requirements.txt` do
    Emuru, só as de inferência, torch CPU): só a geração;
  * `ft` do EXP-014: leitura do C0, treino e medida;
  * ambiente do subprojeto (stdlib e PIL): frases, estilos, degradação, listas e decisão.
* **Pastas:**
  * modelo: `D:\Leitorum-DI\modelos\emuru\` (cópia exata e `MODEL.json`);
  * trabalho: `D:\Leitorum-DI\trabalho\exp-055\` (`frases.json`, `estilos\`, `emuru-limpo\`, `E1\`, `F1\`,
    `listas\`, `medida\`, `piloto.json`, `geracao.json`);
  * leitores treinados: `D:\Leitorum-DI\modelos\exp-055\`.

## Etapas

### 0. Cópia do modelo (`harness/fetch_model.py`, ambiente `emuru`)

* `snapshot_download` do `emuru` e do `emuru_vae` com a revisão fixada no commit do dia; do `byt5-small`, só o
  tokenizador; do `t5-large`, só o `config.json`.
* `MODEL.json` com o repositório, a revisão, o tamanho e o SHA-256 de cada arquivo.
* Leitura de `modeling_emuru.py` e `configuration_emuru.py` antes de qualquer execução: nada de rede, disco fora
  do esperado ou `exec`. O resultado da leitura vai para o relatório.
* A partir daí, `HF_HUB_OFFLINE=1` e carga só pelos caminhos locais, depois de conferir os hashes.

### 1. Frases e estilos (`harness/texts.py`, `harness/styles.py`)

* `sentences(corpus, n, seed)`: N + 40 frases de 3 a 10 palavras (as 40 primeiras são do piloto). Frases com
  caractere fora do `charset.json` são trocadas por outra sorteada.
* `pick_styles(rows, seed)`: das linhas do GNHK de treino no catálogo, uma por foto, com texto não vazio e no
  máximo 768 px de largura depois de levadas a 64 px de altura. Gravadas em `estilos\` com o texto delas.
* `frases.json`: id, texto, estilo sorteado e semente da degradação (`exp-055-{id}`).

### 2. Geração (`harness/generate.py`, ambiente `emuru`)

* Para cada frase ainda fora do cache:
  * espera ≥ 2 GB livres;
  * `model.generate(style_text, gen_text, style_img, max_new_tokens=256)` com torch em 4 threads;
  * grava a linha limpa em PNG cinza (`emuru-limpo\`) e o tempo em `geracao.json`.
* No fim, o pico de memória do processo vai para `geracao.json`.
* `--only-pilot` gera só as 40 do piloto.

### 3. Piloto (`harness/pilot.py`, ambiente `ft`)

* O C0 lê as 40 linhas limpas (o `measure` do EXP-031P e o CER por linha).
* P1–P3 da spec, e N, gravados em `piloto.json`. Se algum portão falhar, segue direto para o relatório.

### 4. Linhas do E1 e do F1 (`harness/render.py`, ambiente do subprojeto)

* `degrade(image, rng)`: a parte do `render` do EXP-031P que vem depois do desenho (pauta, cisalhamento,
  ondulação, rotação, ruído, desfoque, perda de resolução e JPEG), com os mesmos intervalos.
* `font_line(text, font, rng)`: o desenho com a fonte do EXP-031P, sem a degradação.
* Para a frase *i*: E1 = `degrade(emuru_i, Random(seed_i))` e F1 = `degrade(font_line(...), Random(seed_i))`.
  As duas recebem os mesmos sorteios da degradação; a fonte é sorteada por uma semente separada.
* Filtro do E1: o C0 lê as N linhas limpas (ambiente `ft`); CER > 80 % sai da lista. A taxa vai para
  `geracao.json`.

### 5. Listas e treino (`harness/prepare.py`, `harness/run.py`)

* `listas\E1.json` e `listas\F1.json`: linhas geradas + as 2 mil do GNHK da lista R1, nas mesmas posições.
* Um ciclo `experimento` por condição no catálogo, com os itens do GNHK e as notas: modelo e revisão do Emuru,
  sementes, N, filtro.
* `run.py train --cond E1|F1 --lr 2.5e-5` e `run.py evaluate --conds E1,F1`, um treino por vez, com a espera de
  memória do EXP-031P.
* Autor: leitura A2 de cada leitor treinado, com as medidas do EXP-052.

### 6. Decisão (`harness/decide.py`)

* BRESSAY (CER, WER, acentos), GNHK e autor para E1 e F1, ao lado do C0 e da R1.
* H1–H3, a regra da semente (margem < 1,0 ponto → semente 4321 nas duas) e a decisão.
* `resultados.json` só com números.

### 7. Testes (`tests/test_exp055.py`, dados fictícios)

* `sentences`: determinística, de 3 a 10 palavras, só com caracteres do conjunto dado.
* `pick_styles`: uma por foto, respeita os 768 px, ignora texto vazio.
* `degrade`: a mesma semente dá a mesma imagem; duas imagens diferentes com a mesma semente recebem os mesmos
  sorteios.
* `gates`: P1–P3 nos limites (5 GB exatos passam; 30 h exatas decidem 6.000; CER de 50 % passa; 20 % de falha
  passa) e a escolha de N.
* `decide`: H1–H3 nos limites (2,0 pontos exatos confirma H1; 27,0 % e 15,1 % confirmam H2; 50 % confirma H3),
  a regra da semente e as três saídas da decisão.

## Riscos

| Risco | O que fazer |
| :--- | :--- |
| Emuru lento demais em CPU | piloto com portão de tempo; N cai para 3.000 ou o experimento para |
| Pouca RAM (jogos do usuário) | espera de 2 GB por linha; geração e treino retomáveis; um processo por vez |
| `trust_remote_code` | código lido antes; carga só local, com hashes; sem rede depois do download |
| O gerador não para ou escreve outra coisa | portão P3 e o filtro de 80 % pelo C0 |
| Acentos e "õ" malfeitos | os acentos medidos à parte (H3) e citados no relatório |
| Estilos só de inglês (GNHK) | limite declarado; nenhum estilo do autor ou do BRESSAY |
