# Tarefas: EXP-045 — BFL sem perder o inglês

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Testes que falham primeiro, com dados fictícios:
  * linhas do GNHK a partir de palavras: agrupamento por `line_idx`, ordem horizontal, linha com palavra impressa
    ou marca especial fora;
  * conferência de sobreposição entre treino e teste;
  * montagem das listas com cotas;
  * repasse do `--lr` no invólucro.
  *Feito:* 4 testes; módulos carregados com nome próprio (o EXP-044 também tem `run.py`).
- [x] T002 Fonte `gnhk` no catálogo com a evidência de licença; ingerir as linhas do GNHK de treino e registrar
  as contagens (aceitas, puladas, fora do dicionário).
  *Feito:* 515 fotos, 5.917 linhas, 1.828 puladas (impressa ou marca especial), 0 fora do dicionário, nenhuma
  foto em comum com o teste. Recorte no ambiente `ft` (OpenCV), ingestão no do subprojeto. Termos: a página da
  GoodNotes não traz a licença; vale o README do repositório oficial ("CC-BY-4.0 License"; API do GitHub:
  `cc-by-4.0`).
- [x] T003 Montar as listas G1–G3 pelo catálogo, cada uma como ciclo `experimento`.
  *Feito:* run-0011 (G1), run-0012 (G2), run-0013 (G3, mesmos itens do D2).
- [x] T004 Treinar G1, G2 e G3, um por vez, retomável, com espera de RAM, avaliando cada um nas três medidas.
  Repetir a vencedora com a semente 4321 se ela ficar a < 1,5 ponto de um limite.
  *Feito:* G1 23,3 % / GNHK 15,0 %, G2 23,9 % / 14,0 %, G3 22,8 % / 18,3 %. Vencedora G1, a 3,6 e 2,1 pontos
  dos limites: sem repetição.
- [x] T005 Fechamento:
  * `report.md` com H1–H4 e a decisão sobre a receita de dados;
  * `resultados.json` só com números;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-045(document-inteligence) …`.
