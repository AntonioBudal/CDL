# Feature Specification: Coletor da Biblioteca — Project Gutenberg

**Feature Branch**: `131-coletor-gutenberg`

**Created**: 2026-12-23

**Status**: Aprovada pelo usuário em 2026-12-23. Implementada na `0.14.0-alpha.2`; piloto aceito e
coleta semanal ligada em 2026-12-24. Depende da [spec 130](../130-biblioteca-publica/spec.md).

**Input**: pedido do usuário em 2026-12-23: "podemos fazer uma meta semanal, e desenvolver um webscraping de pdf com
acesso liberado, aí ele poderia ir atualizando o catálogo aos poucos respeitando os limites de cada site de
repositório"; catálogo grande, em várias línguas, em até 100 GB do HD.

Etapa 2 de 7. O usuário aceitou a ordem das etapas; **um conector por fonte** foi a opção recomendada.

---

## 1. Contexto (páginas oficiais lidas em 2026-12-23)

| Ponto | O que a fonte diz | Consequência |
|---|---|---|
| Acesso | O site é para pessoas; robôs são bloqueados fora das exceções: [catálogo, coleta com `wget -w 2` e espelhos](https://www.gutenberg.org/policy/robot_access.html) | O coletor nunca navega pelas páginas do site |
| Catálogo | [RDF atualizado todo dia](https://www.gutenberg.org/ebooks/offline_catalogs.html) | É a única origem dos dados |
| Pessoas | Nas 3 fichas conferidas, há nascimento e morte do autor; na obra traduzida, também do **tradutor** | A regra de direitos pode ser automática |
| Direitos | "Public domain in the USA."; [nada garantido fora dos EUA](https://www.gutenberg.org/policy/license.html) | Vale sempre a regra brasileira da spec 130 |
| Formatos | HTML, EPUB, Kindle e texto; **nenhum PDF** nas 3 fichas | O PDF é gerado aqui |
| Marca | Dá para redistribuir sem as condições da marca se a licença e **todas** as referências ao Project Gutenberg forem retiradas do livro | O livro sai limpo; a página credita a fonte com link |
| Assuntos | Cabeçalhos da Biblioteca do Congresso (LCSH), classes (LCC) e estantes | São traduzidos para os nossos temas |

**Teste de viabilidade feito aqui** com um livro fictício: o Edge instalado gerou um PDF A5 de 521 páginas e 1,4 MB em
10 s, ou 21 s com sumário. Acentos, grego, cirílico e chinês estavam no texto, mas o resultado visual ainda não foi
conferido (T001).

---

## 2. User Scenarios & Testing

### US1 — O catálogo cresce sozinho (P1)

**Acceptance**:
1. **Given** a meta de 100 livros por semana, **When** o coletor roda de madrugada, **Then** publica livros até atingir a
   meta e para até a segunda-feira seguinte.
2. **Given** a divisão por língua, **Then** as vagas seguem os pesos; se uma língua não tiver candidatos, as vagas
   passam para as outras.
3. **Given** temas com poucos livros, **Then** até um terço das vagas vai para eles, para o catálogo não ficar só com
   os clássicos mais baixados.
4. **Given** queda de energia ou reinício, **When** o coletor volta, **Then** continua de onde parou, sem repetir
   download nem duplicar livro.

### US2 — Só entra o que pode (P1)

**Acceptance**:
1. **Given** autor morto em 1908 e nenhuma outra pessoa, **Then** o livro pode ser publicado sozinho.
2. **Given** autor livre, mas tradutor morto em 1960 ou sem ano de morte, **Then** o livro vai para conferência.
3. **Given** ficha que não diz "Public domain in the USA.", **Then** o livro é recusado.
4. **Given** 1º de janeiro, **Then** livros em espera só pelo ano da morte são reavaliados.
5. **Given** um livro que retirei, **Then** o coletor nunca o traz de volta.

### US3 — Livro limpo e bom de ler (P1)

**Acceptance**:
1. O PDF tem capa tipográfica, sumário, capítulos em página nova e uma página final com fonte, data e situação de
   direitos.
2. O texto do autor não é alterado. Só saem o cabeçalho, o rodapé, a licença e as referências à marca.
3. Se sobrar "Project Gutenberg" no texto, se faltar imagem ou se o resultado for curto demais em relação ao original, o
   livro vai para conferência.
4. O HTML limpo é guardado junto, para a voz e a leitura adaptada das próximas etapas.

### US4 — Classificação automática (P1)

**Acceptance**:
1. **Given** o assunto "Genealogy" ou a classe CS, **Then** o livro recebe o tema Genealogia.
2. **Given** "Portugal -- History -- 19th century", **Then** recebe lugar Portugal, categoria História e época
   Século XIX.
3. **Given** assuntos sem correspondência, **Then** entram na fila, do mais frequente ao menos, e a minha decisão vale
   para todos os livros já coletados e futuros com aquele assunto.
4. **Given** nenhuma categoria encontrada, **Then** o livro espera na fila em vez de aparecer sem classificação.

### US5 — Controle (P1, só administrador)

**Acceptance**:
1. A administração mostra a meta e o andamento por língua, publicados, em conferência, recusados e falhas com motivo,
   espaço usado e a última execução.
2. Posso pausar, mudar meta, pesos e horário, e rodar uma **simulação** que não baixa livros nem publica.
3. Os livros em conferência mostram o motivo em linguagem clara, com "Publicar com justificativa" e "Recusar".

### US6 — Bom vizinho (P1)

**Acceptance**:
1. Um pedido por vez, com pausa mínima de 5 s entre arquivos, mais lenta que os 2 s do exemplo oficial.
2. **Given** resposta 429, **Then** respeita o prazo pedido, ou espera até o dia seguinte. **Given** 403, **Then** para a
   fonte e só volta quando eu religar.
3. O catálogo é baixado no máximo uma vez por semana, e só se mudou.
4. O coletor se identifica com nome, versão e o endereço da página que o explica. **Nunca** envia nome, e-mail ou dado do
   acervo.

### Edge Cases

- Memória livre abaixo do mínimo (treino da IA ou jogo aberto): espera e tenta depois; não fecha nada.
- HD ausente, limite de 100 GB ou margem mínima: para antes de baixar e avisa na administração.
- Edge ausente, atualizado ou travado: de 3 a 30 minutos por livro, conforme o tamanho; encerra só o processo que ele abriu e
  registra a falha.
- Memória curta no meio da conversão de um livro grande: encerra só o Edge que ele abriu e tenta na noite seguinte, sem gastar
  tentativa. Livro comum segue: ali quem aperta a memória é outro programa.
- Livro que pediria mais da metade da memória do computador: recusado com motivo, sem começar a conversão.
- Livro muito grande (HTML acima de 60 MB) ou só de áudio: recusado com motivo.
- Mesmo título, autor, língua e tradutor já no catálogo: vai para conferência como possível duplicata.
- A fonte corrige um livro: fica registrado; a atualização automática está fora do escopo.
- Duas execuções ao mesmo tempo: a segunda sai sem fazer nada.

---

## 3. Requirements

- **FR-001 Processo separado**: `python -m app.library.collector`, com prioridade baixa, trava de execução única e sem
  abrir o `caderno.db`. O site funciona igual com ele parado.
- **FR-002 Agendamento**: script que cria uma tarefa do Windows, das 2h às 6h. O usuário roda o script.
- **FR-003 Conector**: interface comum (`listar_candidatos`, `baixar`, `limites`), para o OAPEN e o Wikisource entrarem
  depois sem mexer no resto.
- **FR-004 Rede**: só HTTPS, só domínios de uma lista fixa por conector (também após redirecionamento), com tamanho e
  tempo máximos.
- **FR-005 Etapas gravadas**: `candidata → baixada → limpa → convertida → classificada → publicada`, ou `conferencia`,
  `recusada`, `falhou`. Até 3 tentativas, com espera crescente.
- **FR-006 Direitos**: usa só `avaliar_direitos` da spec 130; todo papel informado na ficha conta.
- **FR-007 Limpeza**: retira scripts, formulários, elementos ativos e endereços externos; mantém o estilo interno sem
  `url()` nem `@import`; usa só imagens do próprio pacote. Extração protegida contra caminhos maliciosos e pacotes que
  se expandem demais.
- **FR-008 PDF**: Edge sem janela, perfil temporário, rede bloqueada e política que impede scripts na página; depois,
  passa pela mesma validação da spec 130.
- **FR-009 Tradução de assuntos**: arquivo inicial versionado (classes LCC e os assuntos mais comuns) e tabela editável.
  Cabeçalhos são separados em " -- " e cada parte é traduzida para o seu filtro.
- **FR-010 Escolha da semana**: função pura e repetível, com meta, pesos, temas carentes e, depois, downloads na fonte.
- **FR-011 Memória**: só começa um livro com pelo menos 1,5 GB livre (configurável).
- **FR-012 Registro**: relatório por execução, sem texto de livro; mantém 90 dias.
- **FR-013 Página pública** `/biblioteca/sobre`: explica o robô, as fontes, os limites e como pedir remoção.

### Valores iniciais (todos ajustáveis)

| Item | Valor |
|---|---|
| Meta semanal | 100 livros |
| Línguas | português 30, inglês 25, espanhol 15, francês 15, italiano 5, alemão 5, outras 5 |
| Horário | 2h às 6h |
| Pausa entre arquivos | 5 s |

## 4. Success Criteria

- **SC-001**: numa fonte falsa com 300 livros, a meta e os pesos são cumpridos, e interromper em cada etapa nunca repete
  nem perde livro.
- **SC-002**: em 40 fichas fictícias de direitos (viradas de ano, tradutor, ilustrador, anônimo, dado ausente), nenhum
  livro protegido ou duvidoso é publicado.
- **SC-003**: testes provam que o coletor respeita pausa, 429, 403, domínios permitidos e redirecionamentos.
- **SC-004**: piloto com **20 livros reais** em pelo menos 4 línguas: todos abrem no leitor, sem referência à marca no
  texto, e o usuário confere a aparência antes de ligar a meta semanal.
- **SC-005**: no piloto, pelo menos 90 % dos livros recebem categoria e um tema ou gênero sem ajuda.
- **SC-006**: o pico de memória da conversão fica registrado e cabe no limite do FR-011.
- **SC-007**: um teste confirma que o coletor não abre o `caderno.db`.

## 5. Fora do escopo

- OAPEN, Wikisource e SciELO (etapa 3); Internet Archive e Gallica, até os termos serem lidos.
- Robô genérico que procura PDFs pela web: não dá para saber o que é livre.
- Resumos automáticos, tradução, OCR e voz; EPUB para baixar.

## 6. Clarifications (recomendações já adotadas no texto; a aprovação da spec as confirma)

- **Q1 — O robô pode se identificar com o endereço do site?** **Recomendação:** sim, `LeitorumBot/<versão>
  (+https://leitorum.com/biblioteca/sobre)`. É a prática esperada, e o administrador da fonte sabe a quem recorrer. Sem
  a sua aprovação, usaria só um nome genérico.
- **Q2 — A meta e os pesos por língua estão bons?** **Recomendação:** começar assim e ajustar depois do piloto. Se
  faltarem livros em português no Gutenberg, as vagas passam para outras línguas.
- **Q3 — Publicar sem você olhar?** **Recomendação:** sim, para os que passam em todas as regras, depois que você aprovar
  os 20 do piloto. Os duvidosos sempre esperam você.
- **Q4 — Downloads desta spec:** o catálogo do Gutenberg e os 20 livros do piloto; depois, os da meta semanal. Tudo vai
  para a pasta da biblioteca no HD.
