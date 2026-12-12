# Documentação do Leitorum

Índice dos documentos do produto. O subprojeto de leitura de manuscritos tem a sua própria documentação em
[`document-intelligence/`](../document-intelligence/README.md).

## Comece por aqui

| Documento | Para quê |
| :--- | :--- |
| [README](../README.md) | Visão geral, como rodar, estado atual |
| [contexto/HANDOFF.md](contexto/HANDOFF.md) | Estado vivo: onde estamos, decisões em vigor, armadilhas, pendências |
| [HISTORICO-ROADMAPS.md](HISTORICO-ROADMAPS.md) | Todos os roadmaps, de 0.1 aos planejados, com datas e specs |
| [CHANGELOG](../CHANGELOG.md) | O que entrou em cada versão |
| [CONTRIBUTING](../CONTRIBUTING.md) e [AGENTS](../AGENTS.md) | Como trabalhar; regras para agentes |

## `contexto/` — estado e guias vivos

| Documento | Para quê |
| :--- | :--- |
| [HANDOFF.md](contexto/HANDOFF.md) | Estado do projeto; atualizado ao fim de cada lote |
| [RETOMADA.md](contexto/RETOMADA.md) | Diário das sessões, de 15/09/2026 em diante |
| [PROJETO.md](contexto/PROJETO.md) | Produto e arquitetura |
| [AMBIENTE-E-VALIDACAO.md](contexto/AMBIENTE-E-VALIDACAO.md) | Windows, testes, armazenamento no HD, backups, migração |
| [FLUXO-SPECKIT.md](contexto/FLUXO-SPECKIT.md) | Fluxo do Spec Kit |
| [CONVENCAO-GIT.md](contexto/CONVENCAO-GIT.md) | Commits e versionamento |
| [MAPA-DE-HASHES-2026-12-11.md](contexto/MAPA-DE-HASHES-2026-12-11.md) | Hash antigo → novo da reescrita do histórico (spec 126) |
| [TEMAS-E-SISTEMA-VISUAL.md](contexto/TEMAS-E-SISTEMA-VISUAL.md) | Temas e sistema visual da interface |
| `ROADMAP-0.3.md` a `ROADMAP-0.12.md` | Planejamento de cada roadmap (o 0.10 e o 0.11 estão no HANDOFF) |

Arquitetura por área:
[administração e RBAC](contexto/ADMINISTRACAO-RBAC.md) ·
[compartilhamento e ACL](contexto/COMPARTILHAMENTO-ACL.md) ·
[sincronização e concorrência](contexto/SINCRONIZACAO-E-CONCORRENCIA.md) ·
[perfil e privacidade](contexto/PERFIL-E-PRIVACIDADE.md) ·
[sistema de amizades](contexto/SISTEMA-DE-AMIZADES.md) ·
[notificações e atividade social](contexto/NOTIFICACOES-ATIVIDADE-SOCIAL.md) ·
[configuração do login Google](contexto/GOOGLE-AUTH-SETUP.md).

## `adr/` — decisões transversais

Decisões que não pertencem a uma feature só, no padrão MADR: [índice](adr/README.md).

## `arquivo/` — histórico

Documentos de transição, auditorias, briefings e handoffs de features já entregues: [índice](arquivo/README.md).
Ficam para consulta e não descrevem o estado atual.

## Fora de `docs/`

* [`specs/`](../specs/): uma pasta por feature, com spec, plano e tarefas.
* [`caderno-leitura-0.1/LEIA-ME-0.1.md`](../caderno-leitura-0.1/LEIA-ME-0.1.md): guia de instalação e
  evidências da 0.1 (`ACEITE-0.1.md`, `VALIDACAO-0.1.md`, `MANIFESTO-SHA256.txt`).
* [`caderno-leitura-0.1/motor/README.md`](../caderno-leitura-0.1/motor/README.md): motor de leitura de manuscrito.
