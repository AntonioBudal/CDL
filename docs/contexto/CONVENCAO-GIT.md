# Convenção de Versionamento Git — Caderno de Leitura (CDL)

**Repositório Oficial:** [https://github.com/AntonioBudal/CDL](https://github.com/AntonioBudal/CDL)  
**Remote Esperado:** `https://github.com/AntonioBudal/CDL.git`  
**Data:** 19/09/2026  

---

## 1. Regra de Transição dos Roadmaps

O histórico Git do projeto Caderno de Leitura organiza-se em dois modelos temporais complementares:

### Marco Histórico (0.1 a 0.4)
Nos Roadmaps 0.1 a 0.4, o repositório consolida **1 commit por Roadmap**:
- **0.1:** `versão 0.1 — base inicial do acervo e estudos`
- **0.2:** `versão 0.2 — acesso em rede local e personalização`
- **0.3:** `versão 0.3 — gestão, visualização e produtividade`
- **0.4:** `versão 0.4 — navegação espacial, relações e movimento`

Cada um desses commits representa o estado consolidado do projeto ao término do respectivo Roadmap.

---

### Padrão Vigente (a partir da versão 0.5)
A partir do **Roadmap 0.5**, abandona-se o commit único por Roadmap e adota-se rigorosamente:

> **1 Commit = 1 Feature Implementada e Validada**

- **Roadmaps** são marcos de planejamento arquitetural de alto nível.
- **Features** são unidades de especificação e implementação atômica.
- Cada feature é concebida e desenvolvida através do fluxo completo do **GitHub Spec Kit** integrado ao Antigravity:
  ```
  Roadmap
    │
    ▼
  Escolher Feature
    │
    ├─► /speckit-specify
    ├─► /speckit-clarify
    ├─► /speckit-plan
    ├─► /speckit-checklist
    ├─► /speckit-tasks
    ├─► /speckit-analyze
    ├─► /speckit-implement
    ├─► /speckit-converge
    │
    ▼
  Validação das Suítes de Testes (npm test, pytest, npm run build)
    │
    ▼
  Commit Unitário da Feature
  ```

---

## 2. Padrão de Nomenclatura das Mensagens

As mensagens de commit das features devem seguir as seguintes regras:
- **Idioma:** Estritamente em língua portuguesa.
- **Estrutura:** `feature — <nome da feature>`
- **Estilo:** Curto, simples, direto e descritivo.
- **Evitar:** Mensagens vagas (`update`, `fix`, `changes`), jargões em inglês, termos excessivamente técnicos ou rótulos de marketing.

### Exemplos Válidos (Roadmap 0.5):
- `feature — base multiusuário`
- `feature — autenticação local`
- `feature — sincronização em nuvem`
- `feature — perfil do leitor`
- `feature — compartilhamento de anotações`
- `feature — painel de administração`
- `feature — notificações do sistema`

---

## 2.1 Regras em vigor (atualizado em 2026-12-11)

As seções acima registram a convenção da emissão da 0.5. Por decisões posteriores do usuário:

- **Fluxo:** spec, plano e tarefas são escritos juntos e aprovados numa vez só; a execução segue até o aceite
  ([FLUXO-SPECKIT](FLUXO-SPECKIT.md)).
- **Quando commitar:** logo depois de `npm run build` e dos testes novos da feature. As suítes completas (`pytest` e
  `npm test`) rodam a cada 5 features; falha de feature anterior vai em commit próprio.
- **Prefixos:** além de `feature — …`, valem `correção — …`, `docs — …` e `teste — …` (travessão `—`, tipo em
  minúsculas). No subprojeto `document-intelligence/`: `EXP-0NN(document-inteligence) …` (o ID do experimento vem
  primeiro; letra opcional, como `EXP-028A`), `F-DI-NN.NN(document-inteligence) …` e `docs(document-inteligence) …`.
  Um experimento costuma ter dois commits: a spec e o resultado, com o achado depois de dois-pontos.
- **Sem micro-commits:** ajuste pequeno da mesma tarefa ainda local (lint, docstring, status do roadmap,
  complemento de registro) entra no mesmo commit (`git commit --amend` ou um stage só), sem misturar assuntos e sem
  agrupar por data. Depois do push, a correção vai em commit próprio.
- **Hook:** `.githooks/commit-msg` recusa mensagem fora do padrão e coautoria de IA. Ative uma vez por clone:
  `git config core.hooksPath .githooks`. `--no-verify` só em emergência
  ([ADR-004](../adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)).
- **Sem coautoria de IA:** commits e PRs não levam `Co-Authored-By` de assistentes de IA nem a linha "Generated
  with …" ([ADR-001](../adr/ADR-001-commits-sem-coautoria-de-ia.md)). Em 2026-12-11 a `main` foi reescrita para tirar
  a linha dos 248 commits antigos, sem mudar árvores, autores nem datas
  ([ADR-003](../adr/ADR-003-reescrita-do-historico-sem-coautoria.md)). Hash antigo → novo:
  [MAPA-DE-HASHES-2026-12-11](MAPA-DE-HASHES-2026-12-11.md). No mesmo dia as mensagens antigas foram padronizadas e
  15 micro-commits unidos ao anterior (de 332 para 317 commits; [ADR-004](../adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)).
- **Versão:** SemVer 2.0.0 desde a F0.12.01, com fonte única em `caderno-leitura-0.1/VERSION`
  ([ROADMAP-0.12](ROADMAP-0.12.md), [CHANGELOG](../../CHANGELOG.md)).
- **Tags:** cada versão tem uma *tag* anotada `vX.Y.Z` no commit que a fecha, com a seção do `CHANGELOG` como
  mensagem, e a mesma nota em `docs/releases/vX.Y.Z.md`, que vira a *Release* no GitHub. No fecho de uma versão:
  commit de fecho, nota, `git tag -a vX.Y.Z -F docs/releases/vX.Y.Z.md --cleanup=whitespace` e, com o aceite,
  `git push origin vX.Y.Z`. As 12 primeiras (0.1.0 a 0.12.0) foram marcadas depois, em 2026-12-12; as de 0.5 a 0.9
  são aproximadas ([notas](../releases/README.md), [spec 128](../../specs/128-tags-e-releases-das-versoes/spec.md)).
- **Push:** só quando o usuário pedir. Nunca versionar `.claude/`, `.agents/`, `query` nem `stop`.

---

## 3. Segurança e Preservação de Dados
- O banco de dados ativo de produção (`backend/data/caderno.db`), backups (`.db`, `.zip`) e imagens de capa pessoais são estritamente privados e **NUNCA** devem ser adicionados ao versionamento Git.
- Antes de qualquer commit, certifique-se de que o `.gitignore` mantém a blindagem de dados e que `git status` não apresenta artefatos privados em staging.
- Para detalhes da auditoria histórica das versões anteriores, consulte [docs/HISTORICO-ROADMAPS.md](../HISTORICO-ROADMAPS.md).
