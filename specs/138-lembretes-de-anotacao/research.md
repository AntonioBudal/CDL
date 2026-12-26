# Research — Lembretes de anotação

## 1. Capítulos nos livros guardados (T001, 2026-12-26)

Medido nos 116 pacotes de livros públicos guardados pelo coletor, só com contagens. Nenhum banco foi aberto.

| Medida | Regra inicial | Regra final |
|---|---|---|
| Livros com capítulos marcados | 110 | 110 |
| Livros sem marca (usam páginas) | 6 | 6 |
| Lista fora da ordem do texto | 0 | 0 |
| Livros com nome de capítulo repetido | 11 | 0 |
| Livros com um "capítulo" maior que metade do texto | 17 | 3 |

**Resultado do SC-001:** 107 de 110 livros (97,3 %), acima dos 95 % pedidos.

O que a regra final faz além das marcas do coletor:

- **Trecho grande demais:** acima de 30 % do livro, é dividido pelos títulos de dentro dele, desde que cada pedaço tenha em média 1.200 letras
  ou mais.
- **Nome repetido:** ganha o nome da parte na frente ou um número, para a pessoa saber qual é.
- **Abertura sem marca:** 34 livros ganharam a abertura ou alguma divisão que as marcas não traziam.

Os três que falham (18457, 66452 e 39462, no Projeto Gutenberg) não têm títulos internos: um só trecho passa da metade do texto. Quem os ler
recebe poucos convites por capítulo e pode escolher "A cada tantas páginas".

Preparar os 116 textos leva 74 segundos no total e, no pior livro, 3,2 segundos. Por isso os textos prontos são refeitos na T015, e não na
primeira abertura.

## 2. Execução

- `readingNoteDraft.ts` ficou em `utils/`, e não em `composables/`, porque não guarda estado na memória da tela.
- `useReadingNotes.ts` foi acrescentado ao plano: junta a regra, o cartão e o destino fora da tela do leitor, o que permite testar tudo sem navegador.
- No modo PDF, a página só conta depois de ficar parada meio segundo. O capítulo dela vem da correspondência segura entre o PDF e o texto; na
  dúvida, a página não conta para capítulo nenhum.
- O pacote de exportação da conta passou a levar os dois campos de vínculo.
