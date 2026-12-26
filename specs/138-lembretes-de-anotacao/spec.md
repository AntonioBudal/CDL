# Feature Specification: Lembretes de anotação durante a leitura

**Feature Branch**: `138-lembretes-de-anotacao`

**Created**: 2026-12-26

**Status**: Aprovada pelo usuário em 2026-12-26, com spec, plano e tarefas. Implementada no mesmo dia; falta o aceite do usuário (T016).

**Input**: pedido do usuário em 2026-12-26: "Quando a pessoa estiver logada e ligar os lembretes no leitor da Biblioteca, o
Leitorum a convida a anotar no fim de cada capítulo ou a cada N páginas, conforme ela configurar. O convite aparece num pop-up,
e ela pode pular aquele capítulo." As recomendações Q1 a Q5 foram aceitas no mesmo dia (seção 7).

É a primeira parte da etapa 4 da [spec 130](../130-biblioteca-publica/spec.md) ("Estudar este livro"). O áudio fica para a spec 139.

---

## 1. Contexto (auditoria de 2026-12-26, código e arquivos públicos da biblioteca)

| Ponto | Situação hoje | Consequência |
|---|---|---|
| Títulos | 116 livros coletados: mediana de 40 títulos por livro, máximo de 385, em vários níveis | Convidar a cada título seria insuportável |
| Capítulos | O coletor já marca os começos de capítulo em 110 dos 116. A marca não chega ao leitor | O índice do texto passa a trazer a lista de capítulos |
| Primeiro capítulo | Quando o livro já abre num capítulo, esse começo não é marcado | A lista precisa incluir a abertura do livro (T001) |
| PDF enviado à mão | Não tem o texto guardado | Só o lembrete por páginas |
| Livro nos estudos | A spec 137 o reconhece por título e autor, sem guardar a origem | Um livro renomeado ganharia uma cópia: é preciso guardar o vínculo |
| Capítulo nos estudos | Só nome e posição | Idem |
| Captura e estudo | A captura já aceita livro e capítulo (spec 104). O estudo exige capítulo e ao menos uma seção | Dá para usar as rotas que existem |
| Digitalizar caderno | A pessoa escolhe livro e capítulo na tela | A tela precisa receber o destino pronto |

## 2. User Scenarios & Testing

### US1 — Ser convidado a anotar na hora certa (P1)

Como leitor, quero um convite discreto no fim do capítulo para registrar o que entendi sem perder o ritmo.

**Teste independente**: num livro fictício de 5 capítulos, ligar os lembretes, ler o capítulo 1 em sequência e ver o cartão ao entrar
no capítulo 2, nos modos PDF e Texto.

**Acceptance**:
1. **Given** alguém logado, **When** abre "Exibição" no leitor, **Then** encontra "Lembretes de anotação": **Desligados** (padrão),
   **No fim de cada capítulo** ou **A cada N páginas** (5, 10, 20 ou 30).
2. **Given** os lembretes por capítulo, **When** a pessoa passa lendo para o capítulo seguinte ou chega ao fim do livro, **Then** aparece
   no rodapé do leitor o cartão "Quer anotar *nome do capítulo*?", com **Anotar**, **Depois** e **Pular**.
3. **Given** o cartão na tela, **Then** ele não cobre o texto, não tira o foco da leitura e não impede rolar, tocar ou usar o teclado.
4. **When** a pessoa toca em **Pular**, **Then** aquele capítulo não gera outro convite.
5. **When** toca em **Depois**, ou lê mais 2 páginas sem responder, **Then** o cartão sai e o capítulo fica pendente. No próximo convite,
   ela escolhe entre o capítulo atual e os pendentes.
6. **Given** três convites seguidos sem anotação, **Then** o próximo cartão oferece também **Desligar neste livro**.
7. **When** a pessoa salta pelo sumário, por um marcador, por um link ou pelo número da página, ou passa as páginas depressa, **Then** nada
   aparece.
8. **Given** os lembretes a cada N páginas, **Then** o cartão diz "Quer anotar o que leu até aqui?" e a anotação vai para o capítulo em
   leitura. **Pular** ou ignorar recomeça a contagem; **Depois** convida de novo em 3 páginas.
9. **Given** um livro sem capítulos reconhecidos, **Then** a opção por capítulo fica indisponível, com o motivo, e vale a opção por páginas.

### US2 — Anotar sem sair do livro (P1)

**Acceptance**:
1. **When** a pessoa toca em **Anotar**, **Then** abre uma janela sobre o leitor com três caminhos: **Pensamento rápido**, **Texto nas 4
   seções** e **Foto do papel**. A janela mostra o livro e o capítulo de destino e abre no último caminho usado.
2. **Given** um pensamento rápido, **When** salva, **Then** ele vai para a Caixa de entrada e para a Bandeja do capítulo certo, com a página
   ou a porcentagem como fonte.
3. **Given** o texto nas 4 seções, **When** preenche ao menos uma e salva, **Then** nasce um Estudo naquele capítulo, com status "rascunho" e
   as páginas lidas como localização.
4. **When** salva, **Then** a janela fecha, um aviso curto confirma e a leitura continua no mesmo ponto.
5. **When** fecha a janela sem salvar, a sessão expira ou a rede cai, **Then** o que foi digitado continua lá ao reabrir, nesta aba.
6. **When** abre "Sumário e marcadores", **Then** encontra **Anotar agora**, que abre a mesma janela sem esperar o convite.

### US3 — Cada anotação no livro e no capítulo certos (P1)

**Acceptance**:
1. **Given** um livro que ainda não está nos estudos, **When** a primeira anotação é salva, **Then** o livro é levado como na spec 137 e o
   capítulo é criado com o nome que tem no livro. Antes de salvar, nada é criado.
2. **When** salva anotações dos capítulos 5 e depois 2, **Then** os dois capítulos aparecem na ordem do livro.
3. **Given** que a pessoa renomeou o livro ou o capítulo nos estudos, **When** anota de novo, **Then** a anotação vai para os mesmos, sem cópia.
4. **Given** que ela já tinha o livro, com um capítulo de mesmo nome criado à mão, **Then** esse capítulo é aproveitado.
5. **Given** um livro sem capítulos reconhecidos, **Then** as anotações ficam num só capítulo, "Anotações de leitura".

### US4 — Foto do papel (P2)

**Acceptance**:
1. **When** escolhe **Foto do papel**, **Then** abre "Digitalizar caderno" com livro e capítulo já definidos e a opção de trocar.
2. **When** salva o estudo ou desiste, **Then** o botão **Voltar à leitura** reabre o livro no mesmo ponto.
3. **Given** o motor de leitura ausente, **Then** o caminho aparece indisponível, com o motivo, e os outros dois funcionam.

### US5 — Voltar dos estudos ao livro (P3)

**Acceptance**: na página do livro nos estudos, **Ler na biblioteca** abre o leitor no último ponto. Em cada capítulo vinculado, **Ler este
capítulo** abre no começo dele.

### Edge Cases

- **Sem login:** nenhuma opção, cartão ou consulta de estudos. A leitura continua livre (FR-018 da spec 130).
- **Capítulos curtos:** com menos de 3 páginas lidas desde o último convite, ele espera o fim do capítulo seguinte.
- **Livro ou capítulo na lixeira ou excluído:** não conta. A próxima anotação cria outro, como na spec 137.
- **Livro retirado da biblioteca:** as anotações ficam. Uma anotação nova recebe aviso, e o texto digitado não se perde.
- **Duas edições com o mesmo título e autor:** cada uma fica ligada ao próprio livro nos estudos.
- **Texto do livro coletado de novo:** o capítulo é procurado pela posição e, se ela mudou, pelo nome.
- **Dois cliques ou dois aparelhos:** não criam livro nem capítulo repetido.
- **Falha depois de criar o capítulo:** ele pode ficar vazio. A nova tentativa o reaproveita.
- **Troca entre PDF e Texto:** conta como salto. O capítulo em leitura continua valendo.
- **Navegador sem armazenamento:** os lembretes valem até fechar a página.

## 3. Requirements

- **FR-001 Capítulos do livro**: o índice público do texto passa a trazer a lista de capítulos (âncora, nome e trecho inicial), feita com as
  marcas do coletor mais a abertura do livro. Títulos seguidos, sem texto entre eles, formam um só nome ("CAPÍTULO I — O começo").
- **FR-002 Configuração**: desligado por padrão. A escolha vale para todos os livros e fica no navegador, como os outros ajustes do leitor.
  "Desligar neste livro" vale só para aquele, e pode ser desfeito no mesmo painel.
- **FR-003 Quando convidar**: só em leitura em sequência, com pelo menos 3 páginas desde o último convite ou anotação e média de 15 segundos
  ou mais por página. No modo Texto, as páginas são estimadas pelo avanço no livro. Capítulo já anotado neste aparelho não gera convite.
- **FR-004 Cartão**: ocupa espaço próprio acima da barra do leitor. É anunciado por leitor de tela sem mudar o foco e alcançável por teclado.
- **FR-005 Pendências**: capítulos pulados, pendentes e anotados ficam só no navegador, por livro, no limite de 50 livros.
- **FR-006 Vínculo**: o livro dos estudos guarda o número do livro na biblioteca, e o capítulo guarda a âncora. Os dois campos são opcionais.
  Nada muda no que já existe.
- **FR-007 Destino**: uma operação do servidor recebe o número do livro e a âncora e devolve livro e capítulo dos estudos, criando o que faltar.
  O navegador nunca envia título nem nome. Âncora desconhecida é recusada.
- **FR-008 Reconhecer o livro**: primeiro pelo número; depois por título e autor, só entre livros sem vínculo. "Levar para meus estudos" passa
  a gravar o número. Isto ajusta o FR-005 da spec 137 só no caso de duas edições com o mesmo título e autor.
- **FR-009 Salvar**: captura e estudo usam as rotas que já existem. Rascunhos ficam só na aba e são apagados ao salvar ou sair da conta.
- **FR-010 Digitalizar caderno**: aceita o destino vindo do leitor e só cria livro e capítulo ao salvar o estudo.
- **FR-011 Separação**: as rotas públicas da biblioteca continuam sem abrir o banco do acervo (SC-007 da spec 130). As novas operações exigem conta.
- **FR-012 Privacidade**: nada vai a serviço externo. Os campos de vínculo só aparecem para o dono do livro. "Seus dados" passa a descrever o que
  fica no navegador.
- **FR-013 Visual**: 10 temas, três fundos do modo Texto, contraste ≥ 4,5:1, alvos de 44 px, sem emojis e tela a partir de 320 px.

### Entidades

- **Livro** (existente): ganha `library_work_id`, opcional.
- **Capítulo** (existente): ganha `library_anchor`, opcional e único dentro do livro.
- **Capítulo da biblioteca** (calculado, não vai a banco nenhum): âncora, nome e trecho inicial.

## 4. Success Criteria

- **SC-001**: em pelo menos 95 % dos livros com capítulos marcados, a lista cobre o livro do primeiro ao último capítulo, sem repetição. Medido em
  todos os livros guardados na T001; os que falharem usam páginas.
- **SC-002**: em roteiros fictícios de leitura (seguida, folheada, com saltos, capítulos curtos), o convite aparece em 100 % dos casos devidos e em
  nenhum dos outros, nos dois modos.
- **SC-003**: com o cartão aberto, o texto visível não fica coberto, e as teclas e os toques de leitura funcionam como antes.
- **SC-004**: do convite ao pensamento salvo, bastam no máximo 3 ações além de digitar: Anotar, Pensamento rápido, Salvar.
- **SC-005**: 20 pedidos simultâneos de destino para o mesmo capítulo criam um livro e um capítulo.
- **SC-006**: a migração sobe e desce com dados fictícios sem alterar os demais campos, e uma pessoa nunca alcança livro ou capítulo de outra.
- **SC-007**: sem sessão, um teste confirma que o leitor não consulta rotas com conta nem mostra algo sobre anotações.
- **SC-008**: fluxo completo em 320, 375 e 1366 px, por teclado e por toque.
- **SC-009**: o usuário lê dois capítulos com a própria conta e aprova o ritmo dos convites.

## 5. Fora do escopo

- **Áudio e transcrição** (spec 139, abaixo), avaliação ou perguntas por IA e notificações fora do leitor.
- Anotar trechos marcados no texto, e posição de leitura na conta (resto da etapa 4).
- Organizar automaticamente o texto digitado nas 4 seções: aqui a pessoa já escreve na seção certa.
- Lembretes em livros que não são da Biblioteca.
- Usar o sumário de PDFs enviados à mão.

## 6. Direção para a spec 139 (áudio)

Registrada aqui para a janela de anotação já prever um quarto caminho. **Não faz parte desta aprovação.**

- Começa com um **modelo aberto**, rodando no servidor do Leitorum: Parakeet v3 primeiro, com o Whisper small de reserva. A 139 abre medindo os dois
  nesta máquina, com áudio fictício ou público.
- A transcrição será um **componente substituível**, como o leitor de manuscritos (FR-013 da spec 086). Depois de concluir o leitor de manuscritos, o
  objetivo do usuário é ter um **modelo próprio** de transcrição, sem mudar as telas.
- Gravação de até 5 minutos, apagada ao salvar o texto revisado ou em 7 dias. Usa a mesma fila do "Digitalizar caderno", um pedido por vez.
- Exige HTTPS no celular e liberar o microfone só no leitor.

## 7. Decisões

Aceitas pelo usuário em 2026-12-26:

- **Q1**: spec separada, como primeira parte de "Estudar este livro", feita antes da 132 e da 133.
- **Q2**: livro e capítulo só são criados quando a primeira anotação é salva.
- **Q3**: migração pequena, com dois campos opcionais.
- **Q4**: convite num cartão de rodapé; a janela só abre ao tocar em Anotar.
- **Q5**: áudio guardado até a revisão ou por 7 dias (vale para a 139).

Escolhas da redação, confirmadas pela aprovação desta spec:

- **Nome**: "Lembretes de anotação", simples e descritivo como pede a spec 121. "Modo Estudo" não é usado (spec 043).
- **Números**: mínimo de 3 páginas entre convites, 15 segundos por página, retirada do cartão após 2 páginas e 10 páginas como valor inicial.
- **Anotar agora**: acréscimo ao pedido. Sem ele, quem perdesse o convite teria de esperar o próximo.
