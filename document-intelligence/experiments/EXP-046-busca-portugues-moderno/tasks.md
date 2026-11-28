# Tarefas: EXP-046 — Busca de manuscrito moderno em português

**Entrada:** [spec.md](./spec.md) e [plan.md](./plan.md).

- [x] T001 Busca pelos seis canais da spec (§2), registrando cada candidato em `fontes.json` com licença,
  evidência, época, tipo de transcrição, acesso, volume estimado e decisão.
  *Feito:* 12 entradas. Lista curta: LdoD (`APPROVED` condicional); condicional: FLY (`PENDING_REVIEW`, ND).
  PorTEXTO fica como régua. CE-DOHS sem resposta o dia todo. Figshare (403), Pessoa Digital (antirrobô) e a
  pesquisa da Springer (login) não foram contornados.
- [x] T002 Testes que falham primeiro, com dados fictícios, só para o código novo:
  * limpeza do texto de edição antes do alinhamento;
  * validação das entradas de `fontes.json` (campos obrigatórios, situação válida, motivo de exclusão).
  *Feito:* 6 testes, incluindo a ligação trecho → linha limpa e a variante pelas quebras da fonte. Um erro achado
  na amostra (cabeçalho antes do primeiro `<pb/>` virava página própria) ganhou teste antes da correção.
- [x] T003 Amostra de cada fonte da lista curta (≤ 20 páginas ou 200 linhas), com manifesto e termos guardados.
  *Feito:* FLY 20 páginas (só cartas com uma imagem por página transcrita); LdoD 19 páginas de 9 documentos
  (download pelo PowerShell, porque o servidor não envia o certificado intermediário; a verificação não foi
  desligada).
- [x] T004 Medidas das amostras: linhas por página, rendimento do alinhamento, CER do leitor atual, conferência
  de 20 recortes por fonte.
  *Feito:* rendimento 39,8 % (FLY) e 27,5 % (LdoD); variante com as quebras da fonte 44,8 % e 31,7 %; CER de
  página 55,6 % e 58,0 %; conferência: FLY 1–2 duvidosos, LdoD 0 errados e 3 datilografados.
- [x] T005 Fechamento:
  * fontes da lista curta no catálogo, com a situação e os termos (`ldod-uc` `APPROVED`, `fly-clul`
    `PENDING_REVIEW`);
  * apagar as amostras de fonte não aprovada (FLY apagado);
  * `report.md` com H1–H3 e a proposta para o EXP-047;
  * `resultados.json` só com números;
  * atualizar `CLAUDE.md`, a estratégia v3 e o roadmap;
  * commit `EXP-046(document-inteligence) …`.
