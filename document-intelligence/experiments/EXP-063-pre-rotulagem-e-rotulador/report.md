# EXP-063 — Relatório: pré-rotulagem local e protótipo mínimo do rotulador

* **Data:** 2026-12-13 · **Spec:** [spec.md](./spec.md) (aprovada pelo usuário em 2026-12-13) ·
  **Números:** [resultados.json](./resultados.json)
* **Status:** `DONE`. **H1 refutada, H2 confirmada, H3 não medida** (sem a sessão cronometrada do usuário).
* **Decisão: o rotulador fica no protótipo** (`tools/rotular/`). Com os leitores do site, revisar linhas do
  LdoD rende ~186 linhas por hora na metade mais fácil da fila, abaixo das 300 do portão. O piloto de rotulagem
  não acontece, e o número EXP-064 fica livre.

Só números e ids. Rascunhos, filas e transcrições ficam em `D:\Leitorum-DI\trabalho\exp-063\`.

---

## 1. Resultado

Ritmo pelo modelo de tempo do §4 (KLM, registrado antes da medida), em linhas revisadas por hora:

| Conjunto | Linhas | P0 (site, guloso) | **P1 (site + modelo de língua)** | P2 (E1 + modelo de língua) |
| :--- | ---: | ---: | ---: | ---: |
| **LdoD, fila toda** | 1.165 | 145 | **177** | 165 |
| **LdoD, 1ª metade da fila** | 582 | 152 | **186** | 182 |
| TraPrInq | 500 | 178 | 182 | 169 |
| BRESSAY val | 500 | 70 | 95 | 89 |
| GNHK val | 500 | 385 | 529 | 539 |

| Conjunto | CER P0 | CER P1 | CER P2 | Acentos P0 | Acentos P1 | Acentos P2 | Rascunhos certos (P1) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LdoD | 39,5 % | 38,5 % | 36,1 % | 99,1 % | 98,5 % | 95,7 % | 1,1 % |
| TraPrInq | 55,6 % | 48,4 % | 45,1 % | 93,8 % | 92,5 % | 92,5 % | 3,6 % |
| BRESSAY val | 31,8 % | 23,5 % | 21,9 % | 79,5 % | 70,1 % | 67,8 % | 1,8 % |
| GNHK val | 13,3 % | 10,3 % | 8,6 % | — | — | — | 36,2 % |

Segundos por linha no LdoD: 24,8 (P0), 20,3 (P1), 21,9 (P2).

## 2. Hipóteses

| # | Critério | Medida | Situação |
| :--- | :--- | :--- | :--- |
| **H1** | melhor pré-rotulador ≥ 300 linhas por hora no LdoD, 1ª metade da fila | P1: 186 | **refutada** |
| **H2** | P1 ≥ 10 % mais rápido que P0 no LdoD e no BRESSAY val, sem piorar acentos | +22,3 % e +34,6 %; acentos 99,1 → 98,5 % e 79,5 → 70,1 % | **confirmada** |
| **H3** | sessão do usuário dentro de ± 30 % do modelo | sem sessão | **não medida**: os ritmos acima são estimativas do modelo |

## 3. Leitura

* **O que custa é a quantidade de trechos errados, não a redigitação.** No LdoD, só 4,5 % das linhas da 1ª metade
  da fila passariam de 50 % de CER (P1). O tempo vem dos trechos errados espalhados pela linha: cada um custa
  apontar e decidir (2,45 s) e mais as teclas. Com ~30 % de CER numa linha de 33 caracteres, são cinco a seis
  trechos.
* **Os acentos explicam boa parte.** O leitor do site quase nunca acerta uma letra acentuada do LdoD (98,5 % de
  erro com P1), e cada uma vira um trecho. O modelo de língua quase não ajuda ali (39,5 → 38,5 % de CER), ao
  contrário do BRESSAY (31,8 → 23,5 %): o português de Pessoa e os rascunhos riscados fogem do texto dos modelos.
* **No inglês a revisão já passaria do portão** (GNHK val, 529 por hora com P1). O problema é o português
  manuscrito, que é justamente o que falta.
* **Para chegar a 300 por hora** (12 s por linha, ~3,3 s só para ver a linha) o rascunho do LdoD precisaria, pela conta do modelo,
  de ~10 % de CER na metade mais fácil da fila. Hoje está em 29,4 % (P1).
* **O R1 ficou fora** por ser `EXPERIMENT_ONLY` na data da spec. Desde 2026-12-12 a BFL está `APPROVED` (resposta
  dos autores), e o leitor de produto treinado com ela é o assunto do próximo experimento. Se ele vier com
  muito menos erro em português, este mesmo harness mede o ritmo de novo em minutos (`rascunhos.py` com o leitor
  novo, `decide.py`).

## 4. O protótipo (`tools/rotular/`)

* Página local (`127.0.0.1:8767`): recorte da linha e rascunho; `Enter` aprova, `Delete` com o cursor no fim
  descarta.
* A fila começa pelas linhas de maior confiança do leitor (`fila.py`).
* A aprovação vira item de linha novo no catálogo (fonte `rotulador-<origem>`, com a licença e a situação da
  origem).
* O registro (`<fila>.registro.jsonl`) guarda ação, edição e segundos, sem texto. Parar e voltar retoma de onde
  parou.
* Conferido só com dados fictícios: 10 testes em `tests/tools/test_rotular.py`, com ida e volta pelo servidor.
  A fila do LdoD com P1 está pronta no D: (1.165 linhas, confiança de 0,967 a 0,287). Ela serve para a sessão da
  H3, se o usuário quiser fazer: 20 minutos, depois `decide.py`.

## 5. Desvios da spec

* **Acentos:** a medida usa o `accent_errors` do EXP-057 (Python puro), cópia do alinhamento do EXP-031P. O
  `evaluate.py` do EXP-031P importa PyTorch, que o ambiente do subprojeto não tem.
* **BRESSAY val e GNHK val:** as probabilidades foram relidas do EXP-059 (site) e do EXP-061 (E1). Os ids foram
  conferidos contra `splits/validacao-v1.json` (`conjuntos.py`).

## 6. Próximo passo

O rotulador não escala com os leitores de hoje. O caminho de dados mudou com as licenças da BFL e do BRESSAY:
o próximo experimento treina o leitor do produto com elas (spec do EXP-064, para aprovação). Com um leitor
melhor, o ritmo de rotulagem pode ser medido de novo, sem trabalho novo.
