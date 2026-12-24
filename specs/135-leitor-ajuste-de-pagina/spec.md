# Feature Specification: Leitor — margens, modos de página e avanço por tela

**Feature Branch**: `135-leitor-ajuste-de-pagina`

**Created**: 2026-12-23

**Status**: Aprovada pelo usuário em 2026-12-23, com as recomendações. Implementada em 2026-12-23 (`0.14.0-alpha.4`).

**Input**: pedido do usuário em 2026-12-23: melhorar o leitor de PDF antes de ligar a coleta semanal, com quatro ideias (corte de
margens, modos de ajuste, navegação por blocos e texto fluido). O texto fluido é a [spec 136](../136-modo-leitura/spec.md).

## 1. Situação de hoje

Já existem: rolagem contínua, ajuste à largura, zoom, sumário, marcadores, tela cheia e retomada da página.

Os PDFs do coletor são A5 (420 × 595 pontos), de uma coluna, com texto de 11 pontos. Em 12 livros do piloto, o texto começa
quase sempre a 10 % da borda. Tamanho do texto na tela, calculado a partir dessas medidas:

| Tela | Hoje | Com esta spec |
|---|---:|---:|
| Celular, 375 px | 9 px | 11 px |
| Computador, 1366 px, ajuste à largura | 25 px (exagerado) | 18 px |
| Computador, 1366 × 768, duas páginas | não existe | 13 a 14 px, livro aberto inteiro |

O corte ajuda no celular, mas 11 px ainda é pouco: quem resolve lá é o modo leitura da spec 136.

## 2. Cenários

1. **Celular (P1).** O leitor abre o livro sem as margens vazias, com o texto maior e nada cortado.
2. **Computador (P1).** O leitor escolhe entre largura, página inteira e duas páginas. Abre já num tamanho confortável.
3. **Avanço por tela (P2).** Um toque, ou a barra de espaço, avança uma tela e repete as últimas linhas, para não perder o fio.
4. **Volta (P2).** Ao reabrir qualquer livro, o modo escolhido continua valendo, sem conta e sem login.

## 3. Requisitos

### Corte de margens

- **FR-001**: o corte usa a área realmente ocupada, medida nos pixels da página, com folga de 2 %. Vale para PDF de qualquer origem.
- **FR-002**: a área é uma só por livro, tirada de até 5 páginas espalhadas, para a largura não mudar durante a leitura.
- **FR-003**: **nada é cortado**. Página com conteúdo fora da área (figura larga, nota na margem) aparece inteira, e capas também.
- **FR-004**: páginas pares e ímpares com margens diferentes têm áreas próprias.
- **FR-005**: o corte vem ligado e pode ser desligado. Seleção de texto e links do sumário continuam certos. O PDF baixado não muda.

### Modos

- **FR-006**: três modos: **Largura** (rolagem contínua, padrão), **Página inteira** e **Duas páginas**.
- **FR-007**: no modo Largura, a ampliação automática para em 160 %. O zoom manual continua indo até 500 %.
- **FR-008**: Duas páginas aparece só em telas de 900 px ou mais. A capa fica sozinha e as seguintes formam pares. Livros em árabe
  e hebraico abrem da direita para a esquerda. Se a janela estreitar, o leitor passa para Página inteira e volta depois.
- **FR-009**: mudar de modo, girar o aparelho ou redimensionar mantém a página atual.
- **FR-010**: o botão da porcentagem abre o painel "Exibição", com os modos e o corte. A barra não ganha botões e tudo tem 44 px.

### Avanço

- **FR-011**: espaço, Page Down e um toque na faixa inferior da página avançam 90 % da tela; Shift+espaço, Page Up e a faixa superior
  voltam. Nos modos de página inteira, passam a página.
- **FR-012**: selecionar texto, rolar ou fazer o gesto de pinça nunca conta como toque. O toque pode ser desligado no painel.
- **FR-013**: quem pede menos movimento no sistema não vê animação.

### Preferências

- **FR-014**: modo, corte e toque valem para todos os livros e ficam só no navegador. O progresso já guardado continua válido.

## 4. Critérios de sucesso

- **SC-001**: nos 20 livros do piloto e em PDFs fictícios (margens alternadas, figura larga, página em branco, digitalização com borda
  escura, A4 e paisagem), nenhum conteúdo é cortado.
- **SC-002**: em 375 px, o texto dos livros do coletor cresce pelo menos 15 %.
- **SC-003**: medir a área atrasa a primeira página em no máximo 300 ms nesta máquina; a página aparece antes e o corte não a faz pular.
- **SC-004**: um livro de 2.087 páginas rola nos três modos com no máximo 12 páginas desenhadas ao mesmo tempo.
- **SC-005**: tudo funciona só com o teclado, nos temas claro e escuro, em 320, 375, 768, 1366 e 1920 px.

## 5. Fora do escopo

- **Coluna por coluna.** Nenhum livro atual tem duas colunas. Volta quando entrarem artigos e livros acadêmicos (etapa 3).
- Anotações, destaques no PDF e busca dentro do livro.

## 6. Decisões para aprovar

- **Q1 — Corte ligado de início.** Recomendo sim, em todas as telas.
- **Q2 — Toque para avançar ligado de início.** Recomendo sim no celular e não no computador.
