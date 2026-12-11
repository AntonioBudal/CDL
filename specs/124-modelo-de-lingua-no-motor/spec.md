# Feature Specification: Digitalizar Caderno — Modelo de Língua na Leitura

**Feature Branch**: `124-modelo-de-lingua-no-motor`

**Created**: 2026-12-10

**Status**: Implementada em 2026-12-10 e validada pelo agente ([quickstart](quickstart.md)). Aprovada pelo usuário em
2026-12-10 ("Aprovo, no Git"): modelos de língua versionados em `motor/models/`. Pendente com o usuário: ler uma
foto pela tela `/digitalizar` depois de reiniciar o `iniciar.py`.

**Input**: decisão do EXP-059 do subprojeto `document-intelligence/` (2026-12-10). A decodificação com modelo de
língua em domínio público passou nas três hipóteses que decidem, e a regra do experimento manda levá-la ao site
por uma spec própria do Leitorum
([relatório](../../document-intelligence/experiments/EXP-059-modelo-de-lingua-no-leitor-do-site/report.md)).
Pedido do usuário: "pode continuar".

---

## 1. Contexto

### O que o motor faz hoje

O motor de leitura (`caderno-leitura-0.1/motor/`, feature 086) roda num processo à parte, aberto pelo backend a
cada página:

1. detecta as linhas;
2. recorta cada uma;
3. lê com o PP-OCRv6 small (Apache-2.0);
4. escolhe, em cada coluna da saída, a letra mais provável (decodificação **gulosa**).

Em manuscrito português, erra cerca de 1 em cada 4 caracteres.

### O que o EXP-059 mediu (sem treino, só a decodificação muda)

O EXP-059 trocou o guloso por uma **busca em feixe (8)** com dois modelos de língua de caracteres (n-gramas de
ordem 6), um em português e outro em inglês. Cada linha é decodificada com os dois, e fica a leitura de maior
pontuação. Os dois modelos são feitos só com texto em **domínio público** do Wikisource:

| Modelo | Texto | Caracteres |
| :--- | :--- | ---: |
| PTPD | 291 páginas do Wikisource em português | 2,2 M |
| ENPD | 495 páginas do Wikisource em inglês | 3,8 M |

| Conjunto | Guloso (hoje) | Com o modelo de língua |
| :--- | ---: | ---: |
| BRESSAY, português (2.000 linhas) | 29,3 % | **21,1 %** |
| GNHK, inglês (1.918 linhas) | 15,1 % | **12,5 %** |
| letra do autor (62 linhas) | 57,3 % | **53,4 %** |

**Custo medido:**
* memória: +289 MB;
* decodificação: +1,64 s por página de 30 linhas;
* carregamento: os dois modelos, num formato de texto compactado, ocupam 5,4 MB e levam ~1,2 s para carregar.

### Por que é uma feature do Leitorum

O motor é parte do produto, e o `document-intelligence/` não o altera. A mudança precisa de:
* arquivos novos conferidos por SHA-256, como os modelos ONNX;
* paridade com o experimento;
* revisão da trava de memória da feature 088.

---

## 2. User Scenarios & Testing *(mandatory)*

### User Story 1 — Rascunho com menos erros (Priority: P1) [MVP]

Como pessoa leitora, quero que a foto da minha página volte com menos letras erradas, para revisar menos.

**Independent Test**: com a configuração nova, o motor lê páginas sintéticas e devolve o mesmo formato
`leitorum-motor/1`. Na conferência local, a decodificação do motor repete o texto do EXP-059 nas 2.000 linhas do
BRESSAY teste.

**Acceptance Scenarios**:

1. **Given** o motor instalado com os dois modelos de língua, **When** uma página é lida, **Then** cada linha
   sai da escolha por linha entre o modelo português e o inglês (feixe 8, α 0,5, β 3).
2. **Given** a mesma página, **When** o resultado é gravado, **Then** o JSON tem o mesmo formato de hoje, e o
   bloco `engine` informa o nome e o SHA-256 dos modelos de língua.
3. **Given** uma página em inglês, **When** é lida, **Then** a leitura não fica pior que a gulosa (critério do
   EXP-059 no GNHK).

### User Story 2 — Integridade e volta ao guloso (Priority: P1)

Como pessoa leitora, quero que o motor só use modelos íntegros e que a digitalização continue funcionando sem
eles.

**Acceptance Scenarios**:

1. **Given** um modelo de língua configurado com SHA-256 diferente do arquivo, **When** roda `check` ou `read`,
   **Then** o motor sai com código 3 (integridade), como faz hoje com os ONNX.
2. **Given** a configuração sem o bloco `language_model`, **When** uma página é lida, **Then** a leitura é a
   gulosa de hoje, igual linha por linha.
3. **Given** uma página lida, **When** algo vai para o log ou para o erro padrão, **Then** não sai texto lido.

### Edge Cases

* **Linha vazia** (só branco na saída): fica vazia, como no guloso.
* **Letra fora do alfabeto do modelo de língua:** o modelo dá a ela a probabilidade mínima (uniforme), como no
  experimento; ela nunca some por causa disso.
* **Memória:** o pico do motor sobe com os modelos. A trava da feature 088 (2.304 MB comprometíveis livres) é
  medida de novo e ajustada pela mesma regra (pico + 1 GiB).
* **Tempo:** a página continua abaixo do SC-001 da 086 (≤ 20 s) e do tempo-limite do serviço (120 s).

---

## 3. Requirements *(mandatory)*

### Functional Requirements

* **FR-001** O motor decodifica cada linha com **feixe 8 e escolha por linha** entre o modelo português e o
  inglês, com a pontuação `log P_ctc + α·log P_lm + β·comprimento` (α 0,5, β 3, os escolhidos na validação do
  EXP-059).
* **FR-002** Os modelos de língua ficam em `motor/models/` num formato próprio, `leitorum-lm/1`. É texto UTF-8
  compactado com gzip: um cabeçalho com ordem e tamanho do alfabeto, e linhas `n-grama<TAB>contagem`. Nada de
  pickle nem de código executável.
* **FR-003** `config.json` ganha um bloco opcional `language_model`, com:
  * para cada modelo: arquivo, SHA-256, nome, licença ("domínio público") e `license_status`;
  * α, β e largura do feixe.

  Sem o bloco, o motor lê pelo guloso, como hoje.
* **FR-004** `check` e `read` conferem o SHA-256 e a licença dos modelos de língua junto com os ONNX. Se algo
  falhar, saem com código 3.
* **FR-005** A confiança da linha continua a do caminho guloso (média das probabilidades dos símbolos mantidos).
  Assim, `low_confidence` e "Linhas para conferir" não mudam de calibração. O texto devolvido é o do feixe.
* **FR-006** O bloco `engine` do resultado informa os modelos de língua (nome e SHA-256), α, β e largura.
* **FR-007** A procedência fica junto dos modelos (`motor/models/leitorum-lm-procedencia.json`): título, revisão
  e marca de licença de cada página usada. Não guarda o texto.
* **FR-008** O motor continua sem rede e sem dependência nova. Os modelos de língua e o feixe são Python puro;
  o NumPy, que já é dependência, só poda as colunas.
* **FR-009** O README do motor passa a descrever a decodificação, os números do EXP-059 e como desligar.

### Success Criteria

* **SC-001 (paridade)** Nas 2.000 linhas do BRESSAY teste, o texto do motor é igual ao do Dp do EXP-059. A
  conferência roda localmente no `document-intelligence/` e fica fora do Git, porque o BRESSAY é
  `EXPERIMENT_ONLY`.
* **SC-002 (sem regressão do guloso)** Sem o bloco `language_model`, o motor dá o mesmo texto de hoje nas páginas
  sintéticas do teste do motor real e nas 458 linhas da paridade da 086 (conferência local).
* **SC-003 (tempo)** Uma página sintética de 12 MP e 29 linhas leva no máximo **5 s a mais** que hoje, contando o
  carregamento dos modelos, e fica abaixo de 20 s.
* **SC-004 (memória)** O pico comprometido do motor é medido nas quatro páginas sintéticas da 088. A trava do
  backend é ajustada para pico + 1 GiB, arredondado para cima em múltiplos de 256 MB.
* **SC-005 (privacidade)** Nenhum texto lido vai para log, erro padrão ou Git. Os testes usam só dados fictícios
  e banco em `tmp_path`.
* **SC-006 (suítes)** `pytest` do backend, `npm test` e `npm run build` passam, com os novos testes.

### Fora do escopo

* Treinar o leitor; trocar o detector; mudar API, frontend ou banco.
* Modelos de língua com texto que não seja domínio público (a Wikipédia, CC BY-SA, ficou 1,2 ponto à frente,
  mas a licença dela segue em análise).
* Ajustar α e β depois da entrega. Mudar esses valores pede outra medida no `document-intelligence/`.

## 4. Clarifications

* **Onde ficam os modelos?** Em `motor/models/`, **versionados no Git** (5,4 MB, texto em domínio público).
  * **Recomendação:** Git, porque o `instalar.py --motor` passa a ter tudo sem download.
  * **Alternativa:** fora do Git, gerados por um script a partir do D:. Nesse caso, uma máquina nova fica no
    guloso até alguém copiar os arquivos.
* **Ligado por padrão?** Sim, com os arquivos no lugar. Desligar é tirar o bloco `language_model` do
  `config.json`.
