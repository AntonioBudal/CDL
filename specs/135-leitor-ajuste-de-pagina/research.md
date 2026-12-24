# Conferência — Leitor: margens, modos de página e avanço por tela

Feita em 2026-12-23, numa biblioteca isolada com os 20 livros do piloto e três PDFs fictícios: margens alternadas, digitalização
com borda escura e conteúdo até a borda (figura, nota na margem, fio fino, página colorida e rodapé baixo).

| Critério | Resultado |
|---|---|
| SC-001 nada cortado | Nenhum ponto de tinta fora da área visível nas páginas amostradas de cada livro (5 ou 6 posições por livro) e nos PDFs fictícios |
| SC-002 texto maior em 375 px | De 85 % para 101 % (+19 %) nos livros A5 do coletor. Exceção: *Sei personaggi* (17), 92 % (+8 %), porque as margens do PDF já são estreitas |
| SC-003 sem atraso nem pulo | A medida só começa depois da primeira página na tela. O corte entra de 0,3 a 0,6 s depois. Ao ligar e desligar, a mesma linha fica no alto, com até 1 px de diferença |
| SC-004 livro de 2.087 páginas | No máximo 8 páginas desenhadas em Duas páginas, 6 em Página inteira e 7 em Largura |
| SC-005 telas e teclado | 320, 375, 768, 1366 e 1920 px sem rolagem lateral; setas, espaço, Shift+espaço, `+` e `0` certos. A área de leitura é escura nos dois temas; o painel segue o tema do site |

Também conferidos: toque embaixo avança, no alto volta e no meio não faz nada; par 5–4 no livro da direita para a esquerda, com a
seta esquerda avançando; duas páginas viram uma abaixo de 900 px e voltam depois; sumário e seleção de texto certos.

## O que mudou durante a conferência

- A medida das margens usava o desenho normal do pdf.js, que espera os quadros da tela. Com o navegador ocupado, o corte entrava
  4 s depois na maioria dos livros e 11 s depois no chinês. Com `intent: 'print'`, passou a menos de 1 s.
- Num dos livros, a medida mais rápida chegou antes da primeira página. Ela agora espera a página aparecer.

## Limites

- A amostra não olhou todas as páginas dos 20 livros. A proteção vale para todas: cada página é medida antes de aparecer.
- Pinça e toque foram conferidos com o mouse e pelos testes, não num celular de verdade.
