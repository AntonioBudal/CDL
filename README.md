# Leitorum

Caderno de leitura e estudos que roda no próprio computador. Você cadastra livros e capítulos, escreve estudos em
quatro partes (resumo, explicação, conceitos e referências), revisa o que aprendeu e pode usar pelo celular na
rede de casa. É um projeto pessoal, local e **nunca comercial**.

O nome antigo era **Caderno de Leitura** (CDL), e é por isso que a pasta da aplicação se chama
`caderno-leitura-0.1/`.

## Estado

* **Versão:** `0.14.0-alpha.8` (fonte única: [`caderno-leitura-0.1/VERSION`](caderno-leitura-0.1/VERSION)).
* **Último roadmap fechado:** 0.12, "Comunidade, ecossistema e versões", em 2026-11-16.
* **Roadmap em andamento:** 0.14, "Biblioteca aberta" (specs 130, 131, 134, 135, 136, 137 e 138). O número 0.13 foi pulado.
* **Leitor de manuscritos:** planejado à parte, com a numeração antiga 0.13 a 0.16, no [`document-intelligence/`](document-intelligence/docs/replanejamento-0.13/08-roadmaps-v3-leitor-geral.md).

Onde acompanhar:

* [CHANGELOG.md](CHANGELOG.md): o que entrou em cada versão;
* [docs/HISTORICO-ROADMAPS.md](docs/HISTORICO-ROADMAPS.md): todos os roadmaps, com datas e specs;
* [docs/contexto/HANDOFF.md](docs/contexto/HANDOFF.md): estado vivo, pendências e armadilhas conhecidas.

## Estrutura

| Pasta | O que tem |
| :--- | :--- |
| [`caderno-leitura-0.1/`](caderno-leitura-0.1/) | A aplicação: backend FastAPI, frontend Vue 3, motor de leitura de manuscrito (`motor/`), instaladores |
| [`document-intelligence/`](document-intelligence/README.md) | Subprojeto de leitura de manuscritos: experimentos (`EXP-0xx`), ADRs e roadmaps próprios |
| [`specs/`](specs/) | Uma pasta por feature (`NNN-nome/`), com spec, plano e tarefas do Spec Kit |
| [`docs/`](docs/README.md) | Histórico, contexto do projeto, decisões (ADRs) e arquivo |

## Tecnologia

Python 3.13 (FastAPI, SQLAlchemy 2, Alembic, Uvicorn), Vue 3 com TypeScript e Vite, SQLite local em modo WAL. Roda
em Windows, num processo único aberto pelo `iniciar.py`, que atende o PC e os aparelhos da rede local ou do
Tailscale.

## Como rodar (Windows)

Pré-requisitos: [Python 3.13](https://www.python.org/downloads/) e, para gerar a interface, Node.js 24.

Dentro de `caderno-leitura-0.1/`:

1. **Gerar a interface.** O build não fica no Git, e o instalador exige `frontend/dist/index.html`:

   ```powershell
   Set-Location .\frontend
   npm.cmd ci
   npm.cmd run build
   Set-Location ..
   ```

2. **Instalar:** `INSTALAR.cmd` (ou `py -3.13 instalar.py`). Cria o ambiente do backend e aplica as migrações
   do banco.
3. **Iniciar:** `INICIAR.cmd` e abrir `http://localhost:8000`. Para usar pelo celular na rede de casa:
   `INICIAR-REDE.cmd`, que mostra o endereço e um QR Code.
4. **Parar e conferir:** `PARAR.cmd` e `STATUS.cmd`.

Opcionais:

* `py -3.13 instalar.py --motor`: motor de leitura da tela "Digitalizar caderno" (ver
  [motor/README.md](caderno-leitura-0.1/motor/README.md));
* `py -3.13 instalar.py --dev`: dependências dos testes Python.

O guia de instalação completo, inclusive como trazer estudos existentes, está no
[LEIA-ME-0.1.md](caderno-leitura-0.1/LEIA-ME-0.1.md). Ambiente, armazenamento no HD e validação:
[docs/contexto/AMBIENTE-E-VALIDACAO.md](docs/contexto/AMBIENTE-E-VALIDACAO.md).

## Testes

```powershell
Set-Location .\caderno-leitura-0.1\backend
.\.venv\Scripts\python.exe -m pytest -q
Set-Location ..\frontend
npm.cmd test
npm.cmd run build
```

Os testes usam só dados fictícios e bancos temporários. Nunca tocam o banco ativo.

## Privacidade

O banco (`backend/data/caderno.db`), os backups, as capas, os avatares e as imagens digitalizadas são dados
pessoais e **nunca vão para o Git** (ver [`.gitignore`](.gitignore)). Nenhum documento deste repositório traz
texto do acervo.

## Documentação

| Documento | Para quê |
| :--- | :--- |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Como trabalhar: Spec Kit, testes, commits, push |
| [AGENTS.md](AGENTS.md) | Regras para agentes de IA neste repositório |
| [docs/README.md](docs/README.md) | Índice de toda a documentação |
| [docs/contexto/PROJETO.md](docs/contexto/PROJETO.md) | Produto e arquitetura |
| [docs/adr/](docs/adr/README.md) | Decisões transversais do Leitorum |
| [document-intelligence/README.md](document-intelligence/README.md) | Subprojeto de leitura de manuscritos |
