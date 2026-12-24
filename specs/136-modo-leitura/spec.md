# Feature Specification: Modo leitura — texto do livro que se ajusta à tela

**Feature Branch**: `136-modo-leitura`

**Created**: 2026-12-23

**Status**: Aprovada pelo usuário em 2026-12-23, com as recomendações. Implementada em 2026-12-23 (`0.14.0-alpha.5`) e conferida em 2026-12-24. Vem depois das specs [134](../134-capas-classicas/spec.md) e
[135](../135-leitor-ajuste-de-pagina/spec.md).

**Input**: pedido do usuário em 2026-12-23: texto fluido, com fonte e tamanho livres, "igual a um EPUB".

## 1. Por que aqui dá certo

Remontar o texto **a partir do PDF** costuma quebrar notas, tabelas e versos. A biblioteca não precisa disso: o coletor já guarda, para
cada livro, o HTML limpo que deu origem ao PDF, com títulos, notas, tabelas e imagens. O modo leitura usa esse texto.

É também a base de duas etapas futuras: "Estudar este livro" e a voz (TTS).

## 2. Cenários

1. **Celular (P1).** O leitor toca em "Texto" e lê com letra grande, sem dar zoom nem arrastar para os lados.
2. **Conforto (P1).** Muda tamanho, fonte, espaço entre linhas, largura da coluna e cor do fundo, e a escolha fica guardada.
3. **Troca (P1).** Vai do PDF para o texto e volta, sempre no mesmo trecho.
4. **Livro sem texto (P2).** Num PDF enviado à mão, o botão "Texto" não aparece.

## 3. Requisitos

- **FR-001**: o modo existe só para livros com o HTML guardado. Nada é extraído do PDF.
- **FR-002**: o texto vem em partes, por capítulo, e cada parte tem no máximo cerca de 200 KB. Livros sem capítulos são divididos em
  pontos entre parágrafos.
- **FR-003**: notas, versos, falas de teatro, tabelas, fórmulas, imagens e trechos em outra língua são mantidos. Tabela larga rola dentro
  dela mesma; a página nunca rola para o lado.
- **FR-004**: links internos e notas levam ao lugar certo, também em outro capítulo, com volta ao ponto de partida.
- **FR-005**: ajustes: tamanho de 14 a 32 px, fonte com ou sem serifa, espaço entre linhas, largura da coluna e fundo claro, sépia ou
  escuro. Valem para todos os livros e ficam só no navegador.
- **FR-006**: o ponto de leitura é guardado pelo trecho, não pela altura da tela, e sobrevive à mudança de letra e de aparelho girado.
- **FR-007**: trocar de modo abre no mesmo trecho; sem correspondência segura, abre no começo do capítulo.
- **FR-008**: os marcadores valem nos dois modos.
- **FR-009**: nada pede login. Livro fora do ar some também daqui. O limite de livros por hora conta os dois modos como um livro só.
- **FR-010**: segurança: a lista de marcas permitidas é aplicada de novo ao servir. Sem script, estilo do livro, formulário ou endereço
  externo carregado; a CSP não muda.
- **FR-011**: no fim do texto aparecem o crédito à fonte e a situação de direitos, como na última página do PDF.
- **FR-012**: buscadores não indexam o texto, para não competir com a página do livro.

## 4. Critérios de sucesso

- **SC-001**: nos 20 livros do piloto, o texto servido tem as mesmas palavras do HTML guardado, em todas as partes somadas.
- **SC-002**: em 320 e 375 px, nenhum dos 20 rola para o lado, com a letra em 14 e em 32 px.
- **SC-003**: a primeira parte abre em até 1 s nesta máquina, também em *War and Peace*.
- **SC-004**: em 50 trocas sorteadas entre PDF e texto, pelo menos 45 abrem no mesmo trecho e as outras no capítulo certo.
- **SC-005**: HTML malicioso de teste não executa nada nem faz pedido externo.
- **SC-006**: o usuário confere cinco livros (romance, teatro, poesia, ilustrado e chinês) antes do aceite.

## 5. Fora do escopo

EPUB para baixar, destaques e anotações, dicionário, tradução, voz e texto de PDFs digitalizados.

## 6. Decisões para aprovar

- **Q1 — Modo inicial.** Recomendo abrir em Texto no celular e em PDF no computador, só na primeira vez. Depois vale a última escolha.
