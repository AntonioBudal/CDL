# Registros de decisão (ADR) — Leitorum

Decisões transversais do Leitorum que não pertencem a uma feature só (organização do repositório, convenções,
ferramentas). As decisões de cada feature ficam na própria spec, em `specs/NNN-*/`. As decisões técnicas do leitor
de manuscritos ficam nos [ADRs do document-intelligence](../../document-intelligence/docs/adr/README.md).

## Padrão

O mesmo do subprojeto: **MADR** (Markdown Architectural Decision Records). Cada registro se chama
`ADR-NNN-titulo-curto.md`, numerado em sequência, e parte do [modelo](template-madr.md).

Status possíveis: `PROPOSED`, `ACCEPTED`, `REJECTED`, `DEPRECATED`, `SUPERSEDED por ADR-MMM`.

## Índice

| ID | Título | Status | Origem | Data |
| :--- | :--- | :--- | :--- | :--- |
| [ADR-001](ADR-001-commits-sem-coautoria-de-ia.md) | Commits e PRs sem coautoria de IA; o histórico anterior não é reescrito | ACCEPTED (histórico: SUPERSEDED por ADR-003) | [spec 125](../../specs/125-organizacao-da-documentacao/spec.md) | 2026-12-11 |
| [ADR-002](ADR-002-agents-fora-do-git.md) | Pasta `.agents/` fora do Git | ACCEPTED | [spec 125](../../specs/125-organizacao-da-documentacao/spec.md) | 2026-12-11 |
| [ADR-003](ADR-003-reescrita-do-historico-sem-coautoria.md) | Histórico reescrito sem a coautoria de IA | ACCEPTED | [spec 126](../../specs/126-reescrita-do-historico-sem-coautoria/spec.md) | 2026-12-11 |
| [ADR-004](ADR-004-padrao-de-commits-e-historico-padronizado.md) | Padrão de commits conferido por hook e histórico padronizado | ACCEPTED | [spec 127](../../specs/127-padronizar-historico-de-commits/spec.md) | 2026-12-11 |
