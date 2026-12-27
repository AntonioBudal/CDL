# Tasks: Digitalizar Caderno — Leitor Novo (B2)

**Input**: [spec.md](spec.md) e [plan.md](plan.md) (aprovação conjunta)

**Regras de toda a fatia**: só dados fictícios, páginas sintéticas e banco em `tmp_path`; nunca abrir
`backend/data/caderno.db` nem fotos reais do usuário; nenhum texto lido em log, Git ou chat (as bases entram só nas
conferências locais, que imprimem contagens).

## Phase 1: Linha de base

- [x] T001 Rodar as suítes de digitalização e anotar o resultado. Medir tempo e pico do motor de hoje nas quatro páginas
  sintéticas da 088 e guardar as leituras delas para o SC-002.

## Phase 2: Testes primeiro

- [x] T002 [US1] [US2] Motor, com dados fictícios:
  * arquivo ausente usa o reserva, com α, β e limiar dele;
  * arquivo ausente sem reserva dá código 3;
  * SHA-256 errado ou licença não verificada no preferido dá código 3, mesmo com reserva;
  * `config.json` antigo, sem os campos novos, funciona como hoje;
  * o resultado e o `check` informam o leitor usado.
- [x] T003 [US1] Backend: o limiar do resultado prevalece; sem o campo ou com valor inválido, vale o do `config.json`.
- [x] T004 [US3] Frontend: a tela "Sobre" traz as quatro citações; a Leitura 0.6 traz os números novos e a meta em aberto.

## Phase 3: Implementação

- [x] T005 [US2] `pipeline.py`: `resolve_reader` e o limiar no resultado.
- [x] T006 [US1] `digitize_service.py`: o limiar do resultado.
- [x] T007 [US1] `instalar_leitor.py`, `calibrar.py`, o `.gitignore` e o `config.json` com o B2 e o limiar escolhido.
- [x] T008 [US3] Conferir as referências na fonte; seção na `AboutView.vue` e `readingHistory.ts`.

## Phase 4: Conferências

- [x] T009 SC-001: `paridade.py` nas 3.980 linhas, com zero diferenças.
- [x] T010 SC-002: sem o ONNX, as páginas sintéticas repetem a linha de base.
- [x] T011 SC-003 e SC-004: tempo e pico; ajustar a trava se for preciso.
- [x] T012 SC-005: ler as 15 páginas do EXP-022 com os dois leitores e comparar o erro de página.
- [x] T013 Tela "Sobre" e versões em 360 px e desktop, nos temas claro e escuro.

## Phase 5: Fechamento

- [x] T014 README do motor, `quickstart.md`, `CHANGELOG.md`, versão, `HANDOFF.md` e `CLAUDE.md` do `document-intelligence/`.
- [x] T015 Rebase no `main`, suítes completas, build e commit único. Push só com aprovação.
- [ ] T016 Com o usuário: reiniciar o serviço e ler uma foto própria em `/digitalizar`.
