# Tasks — Coletor da Biblioteca (Project Gutenberg)

**Input**: [spec.md](spec.md) e [plan.md](plan.md). Começa depois do aceite da spec 130. Testes com fonte falsa e livros
fictícios; o `caderno.db` ativo não é aberto. Cada tarefa de código começa pelos testes que falham.

## Fase 1 — Provas

- [x] T001 Baixar o catálogo RDF (uma vez) e registrar em `research.md`: contagem por língua que passa na regra de
  direitos, assuntos mais comuns, endereço dos arquivos no espelho, redação do crédito aceita pela licença e pico de
  memória do Edge. Conferir no PDF fictício acentos, outras escritas e scripts bloqueados.
  **Se menos de 500 livros em português passarem, avisar o usuário** e propor pesos novos antes de seguir.

## Fase 2 — Base

- [x] T002 Migração `0002` do catálogo, modelos, configuração, trava, memória e espaço.
- [x] T003 `http.py`: pausa, tentativas, domínios, redirecionamento, tamanho, 429 e 403.
- [x] T004 `gutenberg.py`: leitura do RDF em fluxo, pessoas e papéis, direitos, assuntos, arquivos.
- [x] T005 `selection.py`: meta, pesos, vagas que sobram, temas carentes, repetibilidade.

## Fase 3 — Livro

- [x] T006 `clean.py`: extração segura, retirada da marca, conteúdo ativo, imagens, relatório de fidelidade.
- [x] T007 `render_pdf.py`: modelo do livro, sumário, página final, tempo máximo, encerramento só do próprio processo.
- [x] T008 `subjects.py` e `library_subject_map.json`: LCC, LCSH em partes, fila e reclassificação.

## Fase 4 — Operação

- [x] T009 `pipeline.py` e comandos: etapas, interrupção em cada ponto, duplicatas, retirados, reavaliação de janeiro.
- [x] T010 Administração: andamento, configuração, simulação, conferência e fila de assuntos.
- [x] T011 `agendar-coletor.ps1` (criar, ver, remover) e página `/biblioteca/sobre`.

## Fase 5 — Piloto e aceite

- [x] T012 Simulação completa e relatório por língua e tema.
- [x] T013 Piloto com 20 livros reais em pelo menos 4 línguas, incluindo poesia, teatro, obra ilustrada e um livro de
  nicho. Medir SC-004 a SC-006. **Parada: o usuário confere os 20.** Aceito em 2026-12-24, com
  a ordem de ligar a coleta; três livros seguem em conferência.
- [x] T014 Testes novos e vizinhos; `npm run build`; navegador em 375 e 1366 px.
- [x] T015 Versão `0.14.0-alpha.2`, linha do tempo, `CHANGELOG`, `HISTORICO-ROADMAPS`, HANDOFF e RETOMADA; um commit
  (`feature — coletor semanal de livros do Project Gutenberg`); levar ao `main`; build no checkout principal. Sem push.
- [x] T016 Com o usuário: rodar o script de agendamento e ligar a meta semanal. Ligada em 2026-12-24.
