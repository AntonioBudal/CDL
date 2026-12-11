# Tasks: Digitalizar Caderno — Modelo de Língua na Leitura

**Input**: [spec.md](spec.md) e [plan.md](plan.md) (aprovação conjunta)

**Regras de toda a fatia**:

* só dados fictícios, páginas sintéticas e banco em `tmp_path`;
* nunca abrir `backend/data/caderno.db` nem fotos reais;
* nenhum texto lido em log, erro padrão, Git ou chat. O BRESSAY só entra na conferência local, que imprime
  contagens.

## Phase 1: Linha de base

- [x] T001 Rodar as suítes de digitalização (`tests/test_digitize_api.py`, `tests/test_digitize_motor_smoke.py`)
  e anotar quantos testes passam e quantos são pulados. Medir o tempo e o pico comprometido do motor nas quatro
  páginas sintéticas da 088, sem o modelo de língua.

## Phase 2: Testes primeiro

- [x] T002 [US1] Testes do `lm.py` com dados fictícios:
  * carregar um `.lm.gz` pequeno, com cabeçalho certo e com cabeçalho errado;
  * as probabilidades somam 1;
  * o feixe sem modelo dá o mesmo texto que o guloso;
  * a escolha por linha, com empate ficando o primeiro;
  * a letra fora do alfabeto.
- [x] T003 [US2] Testes de configuração:
  * sem o bloco `language_model`, a leitura é a gulosa;
  * SHA-256 errado dá código 3;
  * `license_status` diferente de `VERIFIED` dá código 3;
  * o bloco `engine` informa os modelos de língua.

## Phase 3: Implementação

- [x] T004 [US1] `motor/leitorum_motor/lm.py`: carga do formato, Witten-Bell, feixe com pontuação, `select`.
- [x] T005 [US1] `pipeline.py`:
  * `prune_columns`;
  * `verify` passa a conferir também os modelos de língua;
  * `_read` usa o feixe quando há bloco e mantém a confiança gulosa;
  * `describe` informa os modelos.
- [x] T006 [US1] `document-intelligence/…/EXP-059…/harness/exportar.py`: gera os dois `.lm.gz`, a procedência e
  os SHA-256. Os arquivos vão para `motor/models/` e o bloco entra no `config.json`.

## Phase 4: Conferências

- [x] T007 SC-001: `paridade.py` (ambiente `ft`) compara o motor com o Dp do EXP-059 nas 2.000 linhas do BRESSAY
  teste. O critério é zero diferenças.
- [x] T008 SC-002: sem o bloco, o mesmo texto de hoje nas páginas sintéticas. *Desvio:* as 458 linhas da 086
  não foram relidas. No lugar delas, o guloso do motor foi conferido nas 3.980 linhas do SC-001 (0 diferenças),
  e o caminho sem o bloco é o mesmo código de antes.
- [x] T009 SC-003 e SC-004: tempo e pico com o bloco nas quatro páginas sintéticas. Ajustar
  `DEFAULT_DIGITIZE_MIN_FREE_MB`, se for preciso, e o teste correspondente.

## Phase 5: Fechamento

- [x] T010 README do motor, `quickstart.md` desta feature (números de tempo e memória) e linha no `CLAUDE.md`
  do `document-intelligence/`.
- [x] T011 Suítes completas: `pytest` do backend, `npm test` e `npm run build`. Depois, o commit único
  `feature — modelo de língua na digitalização`. Push só com aprovação.
