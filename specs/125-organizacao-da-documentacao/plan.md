# Implementation Plan: Organização da Documentação do Repositório

**Branch**: `125-organizacao-da-documentacao` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

## Summary

Feature só de documentação e de índice do Git:

* quatro arquivos novos na raiz e em `docs/` (README, CHANGELOG, CONTRIBUTING, índice) e dois ADRs;
* regras de estado atualizadas (`AGENTS.md`, constituição, HANDOFF, avisos nos roadmaps 0.5–0.9);
* duplicatas fundidas ou removidas, e documentos históricos em `docs/arquivo/`, com os links corrigidos;
* `.agents/` fora do Git (no disco, nada muda);
* regra "sem coautoria de IA" escrita nos lugares onde as instruções de commit vivem.

Código, API, banco, versão e histórico do Git não mudam. Muda uma linha de comentário no `versionHistory.ts` (os
caminhos das fontes).

---

## Technical Context

* **Ferramentas:** `git mv` (preserva o histórico de cada arquivo), `git rm --cached` (tira do índice sem apagar),
  Python 3.13 para o verificador de links (script no diretório temporário da sessão, fora do Git).
* **Dependências novas:** nenhuma.
* **Testing:** verificador de links; `git grep` das frases vencidas; suítes completas (`pytest`, `npm test`,
  `npm run build`), porque os testes 076 e 081 leem `specs/` e porque o `versionHistory.ts` muda.
* **Constraints:** Windows, caminhos com acentos, CRLF/LF preservados (sem normalizar finais de linha nos arquivos
  movidos).

## Constitution Check

| Princípio | Situação |
| :--- | :--- |
| Proteção do acervo | OK: só documentos do projeto; nenhum dado do banco, backup ou acervo é lido |
| Banco ativo | Não tocado; sem migração |
| Spec-driven | Esta spec, com plano e tarefas, aprovada antes de qualquer mudança |
| Escopo do `document-intelligence/` | Só uma linha no `CLAUDE.md`; experimentos e EXP-062 intocados |
| 1 feature = 1 commit | Commit único `docs — organização da documentação`, depois das suítes; sem `Co-Authored-By` |
| Push | Só com aprovação do usuário |

## Design

### Ordem das operações

1. **Conferir antes de apagar.** Para cada par de cópias, `cmp`. As idênticas saem com `git rm`. As divergentes
   (`AMBIENTE-E-VALIDACAO.md`, `RETOMADA.md`, `ROADMAP-0.9.md`, spec `004`) são comparadas com `diff`, e o conteúdo
   exclusivo vai para o destino antes de a cópia sair.
2. **Mover com `git mv`** para manter o histórico de cada arquivo (`git log --follow`).
3. **Corrigir os links** com um script que lê o mapa `caminho antigo → caminho novo` e reescreve os links
   relativos em todos os `.md` versionados, exceto `document-intelligence/experiments/`. A reescrita calcula o
   caminho relativo de cada arquivo que cita.
4. **Verificar os links:** o script lista todo link relativo `](…)` cujo alvo não existe, ignorando blocos de código. O critério é zero, fora de
   `document-intelligence/experiments/`.
5. **Escrever os novos** (README, CHANGELOG, CONTRIBUTING, `docs/README.md`, `docs/arquivo/README.md`, ADRs).
6. **Atualizar as regras** (AGENTS, constituição, HANDOFF, FLUXO, CONVENÇÃO, avisos nos roadmaps, `CLAUDE.md` do DI).
7. **`.gitignore` e `git rm -r --cached`** de `.agents/` (e de `caderno-leitura-0.1/.specify/`, se confirmado).
8. **Suítes e commit.**

### Conteúdo dos arquivos novos

**`README.md`** (raiz), em português, no máximo ~120 linhas:

```
# Leitorum
Caderno de leitura e estudos, local e nunca comercial. (uma frase sobre o que faz)

## Estado
Versão 0.12.0 (Roadmap 0.12 fechado em 2026-11-16). Próximo roadmap: a definir.
Histórico: CHANGELOG.md · docs/HISTORICO-ROADMAPS.md · estado vivo: docs/contexto/HANDOFF.md

## Estrutura
caderno-leitura-0.1/ · document-intelligence/ · specs/ · docs/

## Como rodar (Windows)
INSTALAR.cmd → INICIAR.cmd (ou python iniciar.py); rede local: INICIAR-REDE.cmd; motor: instalar.py --motor

## Privacidade
O banco (backend/data/caderno.db), os backups e as imagens nunca vão para o Git.

## Documentação
tabela: documento → para quê

## Como contribuir
CONTRIBUTING.md · AGENTS.md (regras para agentes)
```

Os comandos de instalação são conferidos no `LEIA-ME-0.1.md`, no `iniciar.py` e no `instalar.py` antes de
escritos, e nada é rodado.

**`CHANGELOG.md`:** cabeçalho padrão do Keep a Changelog em português. Seções `## [0.12.0] - 2026-11-16` até
`## [0.1.0] - 2026-09-10`, com subtítulos `### Adicionado`, `### Alterado`, `### Corrigido` e `### Segurança`, só os
que tiverem itens. Os itens saem dos `highlights` do `versionHistory.ts` e das tabelas do HANDOFF, cada um com link
para a spec. As versões anteriores à F0.12.01 recebem a nota "versão atribuída depois, na F0.12.01 (spec 114)". A
seção `## [Não lançado]` traz a spec 124. Sem links de comparação de tags: o repositório não tem tags (**a
confirmar** se o usuário quer criá-las; criar e enviar tags fica fora desta feature).

**`CONTRIBUTING.md`:** fluxo, testes, commits, push, privacidade e Antigravity, cada tópico em 3 a 6 linhas, com
link para o documento que detalha.

**`docs/adr/`:** `README.md` e `template-madr.md` copiados do DI (adaptados ao Leitorum), mais:

* `ADR-001-commits-sem-coautoria-de-ia.md`: contexto (248 commits), opções A e B, decisão A, consequências;
* `ADR-002-agents-fora-do-git.md`: contexto, opções, decisão, consequências.

### Avisos nos roadmaps 0.5–0.9

```markdown
> **Situação real (2026-12-11):** roadmap fechado (versão `0.N.0`, atribuída na F0.12.01). As linhas
> "NÃO INICIADA" abaixo são do planejamento original. Estado e entregas: [histórico](../HISTORICO-ROADMAPS.md).
```

No 0.9, o aviso diz também que a F05 está **a confirmar com o usuário**.

### Regra nova de commits (texto único, repetido nos cinco lugares)

> Commits e PRs não levam `Co-Authored-By` de assistentes de IA nem a linha "Generated with …". Decisão do usuário
> em 2026-12-11 (ADR-001, em `docs/adr/`; o link relativo é ajustado em cada arquivo). O histórico anterior não é reescrito.

### Memória do agente (fora do repositório)

* nova memória de feedback `commits-sem-coautoria`, com o motivo e como aplicar;
* a memória `tests-every-5-features` é corrigida: o 0.12 foi fechado em 2026-11-16;
* uma linha nova no `MEMORY.md`.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Link quebrado em spec antiga | Mapa de movimentos e verificador com critério zero, antes do commit |
| Conteúdo perdido ao remover cópia | `cmp` em cada par; as divergentes só saem depois do `diff` fundido e conferido |
| Agente continua pondo `Co-Authored-By` | A regra fica no `AGENTS.md` e na memória, que valem acima do padrão do Claude Code; a configuração `attribution` reforça. O commit desta feature é a primeira prova (SC-005) |
| `git rm --cached` apagar arquivo do disco | Sempre com `--cached`; conferir com `ls` depois (SC-004) |
| Finais de linha alterados | `git mv` não reescreve conteúdo; edição só nos arquivos que mudam de fato |
| Diff grande difícil de revisar | Movimentos com `git mv` aparecem como renomeação; o resumo do commit lista grupos |
