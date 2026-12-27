# Feature Specification: Digitalizar Caderno — Leitor Novo (B2)

**Feature Branch**: `140-leitor-novo-no-motor`

**Created**: 2026-12-27

**Status**: Aprovada pelo usuário em 2026-12-27 ("Approve"), com o arquivo do leitor fora do Git, e implementada no mesmo dia
([quickstart](quickstart.md)). Falta o teste do usuário (T016).

**Input**: o EXP-066 do `document-intelligence/` confirmou as hipóteses H1 a H3, e o **B2** passou a ser o candidato ao
site ([relatório](../../document-intelligence/experiments/EXP-066-leitor-com-todos-os-dados-aprovados/report.md)). O
usuário pediu a spec em 2026-12-27 ("Sim, escreva").

---

## 1. Contexto

### O que muda para quem usa

A foto de uma página manuscrita volta com muito menos letras erradas. A tela, os passos e o formato do rascunho
continuam os mesmos.

| Conjunto de teste (erro por caractere, linha a linha) | Site hoje | B2 |
| :--- | ---: | ---: |
| BRESSAY, redações em português (2.000 linhas) | 21,1 % | **7,2 %** |
| GNHK, inglês fotografado (1.918) | 12,5 % | **11,7 %** |
| letra do autor (62, 512 px) | 53,4 % | **36,4 %** |

Média de duas sementes. A que vai ao site é a **1234**, escolhida na validação: 7,05 %, 11,70 % e 37,19 %.

O ganho grande é em redações, o mesmo tipo de texto do treino. Em caderno pessoal, o erro cai, mas continua alto: o
texto segue sendo um rascunho a revisar. O leitor não foi treinado com fórmulas.

### O que é o B2

É o mesmo PP-OCRv6 small do site (Apache-2.0), com a mesma arquitetura, o mesmo alfabeto (18.710 símbolos) e o mesmo
tamanho (21 MB), ajustado com 35.986 linhas de três bases: BFL, BRESSAY (treino) e GNHK (treino).

### O que o motor já permite, e o que falta

O `config.json` já aceita outro leitor, com SHA-256 e licença conferidos. Falta resolver quatro pontos:

1. **α e β.** O motor usa α 0,5 e β 3, escolhidos para o leitor antigo. O B2 foi medido com **α 0,3 e β 2**.
2. **O limiar de "Linhas para conferir".** O 0,75 foi calibrado para a escala de confiança do leitor antigo.
3. **O crédito aos autores.** A BFL e o BRESSAY autorizaram o uso com citação na documentação e na tela "Sobre".
4. **A distribuição do arquivo.** O grupo do BRESSAY pediu para saber quando o aplicativo e os pesos estiverem
   disponíveis. O usuário decidiu avisar os autores só depois da meta de 5 %.

---

## 2. User Scenarios & Testing *(mandatory)*

### User Story 1 — Rascunho com muito menos erros (Priority: P1) [MVP]

Como pessoa leitora, quero que a foto da minha página volte com menos letras erradas, para revisar menos.

**Independent Test**: o código do motor, com o leitor novo, repete linha por linha as leituras do EXP-066.

**Acceptance Scenarios**:

1. **Given** o arquivo do leitor novo no lugar, **When** uma página é lida, **Then** o motor usa o B2 com α 0,3 e β 2, e o
   bloco `engine` informa o nome e o SHA-256 dele.
2. **Given** a mesma página, **When** o resultado chega à tela, **Then** o formato é o de hoje (`leitorum-motor/1`).
3. **Given** uma leitura com o B2, **When** a tela lista "Linhas para conferir", **Then** o limiar é o calibrado para ele.

### User Story 2 — A digitalização não quebra sem o arquivo (Priority: P1)

Como pessoa que instala o Leitorum, quero que a digitalização funcione mesmo sem o leitor novo.

**Acceptance Scenarios**:

1. **Given** uma instalação **sem** o arquivo do B2, **When** roda `check` ou `read`, **Then** o motor usa o leitor de hoje,
   com α 0,5, β 3 e limiar 0,75, e o resultado é igual ao de hoje.
2. **Given** o arquivo do B2 **alterado ou incompleto**, **When** roda `check` ou `read`, **Then** o motor sai com código 3.
   Ele não troca de leitor em silêncio.
3. **Given** um problema com o B2, **When** se tira o bloco dele do `config.json`, **Then** a leitura volta à de hoje.

### User Story 3 — Crédito aos autores (Priority: P1)

Como autora de uma das bases, quero ver meu trabalho citado onde o leitor é usado.

**Acceptance Scenarios**:

1. **Given** a tela "Sobre", **When** é aberta, com ou sem login, **Then** há uma seção com a BFL (Freitas et al., 2008), o
   BRESSAY (Neto et al., ICDAR 2024), o GNHK e o PP-OCR, e a nota de uso sem fins comerciais.
2. **Given** o README do motor, **Then** as mesmas citações estão lá.

### Edge Cases

* **Limiar do leitor errado:** o limiar acompanha o leitor que leu a página, e não o que está configurado como preferido.
* **Alfabeto diferente:** o motor já recusa a leitura quando o alfabeto não bate com o dos modelos de língua.
* **Memória e tempo:** a rede é a mesma; os dois são medidos de novo e comparados com a spec 124.

---

## 3. Requirements *(mandatory)*

### Functional Requirements

* **FR-001** O motor lê com o B2, semente 1234, passada 2, no ONNX conferido no EXP-066 (SHA-256 `1b593fea…2b4e2e`).
* **FR-002** Cada leitor do `config.json` traz os próprios `alpha`, `beta` e `low_confidence`. B2: α 0,3 e β 2. Leitor
  atual: α 0,5, β 3 e 0,75.
* **FR-003** O `config.json` ganha o bloco opcional `reader_fallback`, com o leitor atual. Ele só é usado quando o arquivo do
  leitor preferido **não existe**. SHA-256 diferente ou licença não verificada dá código 3.
* **FR-004** O resultado do motor informa o limiar do leitor usado, e o backend passa a usar esse valor. Sem o campo, vale o
  do `config.json`, como hoje.
* **FR-005** O limiar do B2 é escolhido **só na validação** (BRESSAY val 500 e GNHK val 500), pela regra da spec 086: o maior
  valor, em passos de 0,05, que marca no máximo 1 em cada 4 linhas nas duas.
* **FR-006** O arquivo ONNX fica em `motor/models/`, **fora do Git**, e o `.gitignore` o exclui (ver §4). Um script no
  `document-intelligence/` copia o arquivo do D: e confere o SHA-256.
* **FR-007** A licença do B2 no `config.json` descreve a base (PP-OCRv6, Apache-2.0) e a autorização dos autores para uso
  não comercial, com `license_status: VERIFIED`. O README explica por que ele não é mais recusado.
* **FR-008** A tela "Sobre" ganha a seção de crédito, em texto simples, sem prometer taxa de acerto em caderno pessoal.
* **FR-009** A linha do tempo da leitura (`readingHistory.ts`, Leitura 0.6) passa a dizer que o leitor novo está no site, com
  os números do EXP-066, e que a meta de 5 % continua aberta. Hoje ela diz que a troca espera os 5 %.
* **FR-010** API, banco e tela `/digitalizar` não mudam. Sem migração.

### Success Criteria

* **SC-001 (paridade)** Nas 3.980 linhas de teste (BRESSAY, GNHK e autor), o texto do motor é igual ao do EXP-066
  (`B2-s1234/d`): zero diferenças. A conferência é local e imprime só contagens.
* **SC-002 (sem o arquivo, nada muda)** Sem o ONNX do B2, as quatro páginas sintéticas da 088 dão o mesmo texto, a mesma
  confiança e as mesmas caixas de hoje.
* **SC-003 (tempo)** A página sintética de 29 linhas leva no máximo 1 s a mais que hoje, medida na mesma sessão, e fica
  abaixo de 20 s.
* **SC-004 (memória)** O pico comprometido é medido nas quatro páginas. Se passar de 1.536 MB, a trava do backend (2.560 MB)
  é ajustada pela regra da 088.
* **SC-005 (página inteira)** Nas 15 páginas impressas e fotografadas do EXP-022, o erro de página é menor que o do motor de
  hoje. Nenhuma delas está no treino do B2 (conferido em 2026-12-27).
* **SC-006 (privacidade)** Nenhum texto lido vai para log, erro padrão, Git ou chat. Testes só com dados fictícios e banco em
  `tmp_path`.
* **SC-007 (suítes)** `pytest` do backend, `npm test` e `npm run build` passam, com os testes novos.

### Fora do escopo

* Treinar de novo, trocar o detector ou perseguir os 5 % (passo A3 do roadmap 12).
* A variante com o texto do BRESSAY no modelo de língua, refutada no EXP-066.
* Publicar os pesos e avisar os autores: os dois esperam a meta de 5 %.

## 4. Clarifications

* **Onde fica o arquivo do leitor?** **Recomendação: fora do Git.** O leitor roda no seu computador e atende o site, mas os
  pesos não são distribuídos.
  * **Por quê:** enviar o arquivo ao GitHub pode deixar os pesos disponíveis para outras pessoas, o que adianta o aviso ao
    grupo do BRESSAY. Tirar um arquivo do histórico depois é trabalhoso.
  * **Custo:** uma instalação nova usa o leitor antigo até alguém copiar o arquivo.
  * **Alternativa:** versionar os 21 MB no Git e avisar os autores já, com 7,2 %.
* **Usar o B2 no site antes dos 5 % contraria o combinado?** Não. O roadmap 12, aprovado pelo usuário, separa as duas coisas:
  a troca do leitor é decisão do usuário, e o aviso aos autores espera os 5 %. **Ponto para o usuário pesar:** o grupo pediu
  para saber quando *o aplicativo* também estiver disponível, e com esta feature quem usa a digitalização do site já se
  beneficia do leitor. Um aviso curto antes dos 5 % seria uma cortesia, e continua sendo escolha do usuário.
