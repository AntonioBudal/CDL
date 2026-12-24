# Feature Specification: Levar um livro da biblioteca para os meus estudos

**Feature Branch**: `137-levar-para-estudos`

**Created**: 2026-12-23

**Status**: Aprovada pelo usuário em 2026-12-23, na conversa, como spec curta.

**Input**: "se a pessoa tivesse logada ela poderia importar livros com os metadados corretos diretamente para a parte de estudos".

## Cenários

1. Quem está logado vê, na página do livro da biblioteca, o botão **Levar para meus estudos**. Um clique cria o livro no acervo
   da pessoa e o abre.
2. Se ela já tem um livro com o mesmo título e autor, o botão é **Abrir nos meus estudos** e nada é criado.
3. Quem não está logado não vê nada de diferente. Ler e baixar continuam sem login.

## Requisitos

- **FR-001**: o livro é criado de uma vez no servidor, privado, só com dados do catálogo: título, subtítulo, autores, ano, capa e
  categorias. O navegador manda só o número do livro.
- **FR-002**: ano só quando o catálogo souber. Nada é adivinhado.
- **FR-003**: as áreas da biblioteca viram as categorias equivalentes dos estudos. Sem equivalente claro, fica sem categoria.
- **FR-004**: estado de leitura vazio, para a pessoa escolher.
- **FR-005**: título e autor iguais em qualquer escrita (também grego, russo e chinês) contam como o mesmo livro; livro na lixeira
  não conta. Dois cliques não criam dois livros.
- **FR-006**: livro fora do ar ou biblioteca desligada responde 404. Sem sessão, 401.
- **FR-007**: sem espaço para a capa, o livro é criado sem ela, e a pessoa é avisada.
- **FR-008**: as rotas públicas da biblioteca continuam sem tocar o banco do acervo (SC-007 da spec 130).

## Critérios

- **SC-001**: cada área da biblioteca tem uma decisão de categoria, conferida por teste.
- **SC-002**: o livro levado tem os mesmos dados da página, com a capa, em 375 e 1366 px.
- **SC-003**: uma pessoa nunca vê nem abre o livro levado por outra.

## Fora do escopo

- Link do livro nos estudos de volta para o leitor (pede mudança no banco) e levar trechos marcados para um estudo.
