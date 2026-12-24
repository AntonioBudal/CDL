# Provas e conferência — Modo leitura

Feitas em 2026-12-23, numa biblioteca isolada com os 20 livros do piloto. Os testes automáticos usam só livros fictícios.

## O que os 20 livros mostraram (T001)

- HTML guardado de 32 KB a 3,7 MB. O maior trecho entre dois títulos tem 1.098 KB (*Don Quijote*): dividir só por capítulo não basta.
- *Fuente Ovejuna* não tem parágrafos, só linhas separadas por quebra. O livro chinês tem parágrafos de 17 mil caracteres. Por isso
  a posição guarda o trecho **e** a fração dentro dele.
- Notas em 7 livros, tabelas em 11, nenhuma fórmula. Dois livros não têm nenhum título.
- Os nomes das classes de estilo mudam de livro para livro. O servidor lê o CSS do livro e o traduz para poucas classes próprias
  (`lt-*`), sem repassar CSS algum.

## Resultados

| Critério | Resultado |
|---|---|
| SC-001 mesmas palavras | Iguais nos 20 livros, com todas as partes somadas. A maior parte tem 138 KB |
| SC-002 sem rolagem lateral | Nenhum estouro em 320 e 375 px, com letra 14 e 32, em todas as partes dos 20 livros |
| SC-003 primeira parte em até 1 s | De 0,13 a 0,48 s com o texto já preparado; *War and Peace* em 0,22 s. O preparo leva até 1,6 s (2,8 s em *War and Peace*) e acontece uma vez por livro: o coletor o faz antes de publicar |
| SC-004 trocas de modo | 79 de 80 trocas sorteadas, 40 em cada sentido, no mesmo trecho. A outra partiu do índice que só o PDF tem e abriu no começo do livro. Mediana de 0,3 s, máximo de 1 s |
| SC-005 HTML malicioso | Nada executa nem pede endereço externo (`tests/test_feature_136_leitura.py`) |
| SC-006 cinco livros | Com o usuário (T010) |

Contraste do texto: de 11 a 16 para 1 nos três fundos (textos secundários e ligações, 5,4 ou mais).

Também conferidos no navegador: mudar a letra mantém o trecho no alto da tela; 240 passos de rolagem em *War and Peace* sem salto, com
no máximo 4 partes na página; ligações e volta em 6 livros; capítulo anterior e próximo; marcador feito no texto e aberto no PDF;
espaço, Page Up e `+`; crédito e direitos no fim; 768 e 1366 px; texto fora do ar abre o livro em PDF.

## O que mudou durante a conferência

- No PDF do Edge, o número da página vem antes do texto, e não depois. Sem isso, nenhuma página era encontrada.
- Quando só a continuação do trecho aparecia numa página, a troca parava nela, uma adiante da certa (6 casos em 80).
- Uma parte carregada acima da tela interrompia a rolagem suave. Ela agora recomeça até o mesmo ponto.
- No site no ar, o fundo inicial saía escuro no tema claro: a cor era lida de um elemento transparente. Agora segue o tema do site
  até a pessoa escolher outro.

## Limites

- Toque e pinça foram conferidos pelos testes, não num celular de verdade.
- Os 3 livros em conferência preparam o texto na primeira abertura; os 17 publicados já estão prontos.
- No livro chinês, os poemas vêm corridos porque a fonte os traz assim.
