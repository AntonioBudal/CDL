# Feature Specification: Capas clássicas geradas pelos dados do livro

**Feature Branch**: `134-capas-classicas`

**Created**: 2026-12-23

**Status**: Aprovada pelo usuário em 2026-12-23, com Q1 e Q2 como recomendadas. Capas das 13 áreas aprovadas em 2026-12-23. Concluída e no ar em 2026-12-23. O estilo foi aprovado por protótipo em 2026-12-23 ("Está na medida").

**Input**: pedidos do usuário em 2026-12-23: a página do livro "é tudo div sem nenhuma imagem"; um padrão geométrico que use
"a categoria do livro, o ano que ele vem e outros detalhes", com cores definidas pela matemática; e estética "clássica,
antiga e renomada", inspirada em encadernações históricas.

## 1. Cenários

1. **Página do livro (P1).** O visitante abre um livro e vê a capa ao lado dos detalhes; no celular, acima do título. Clicar
   nela abre o leitor. Nada pede login.
2. **Lista da biblioteca (P1).** Cada livro aparece com a sua capa em miniatura, legível e leve.
3. **PDF (P2).** Os livros montados pelo coletor têm no PDF a mesma capa do site.
4. **Correção de ficha (P2).** O administrador corrige título, autor, ano ou categoria, e a capa do site se refaz sozinha.

## 2. Requisitos

### Geração

- **FR-001**: a capa é determinística: a mesma ficha e a mesma versão do gerador dão sempre a mesma imagem.
- **FR-002**: entram na conta só dados da ficha: área, ano, páginas, língua, autor e título.
- **FR-003**: sem ano, usar nascimento do autor + 40, sem passar da morte; só com a morte, morte − 20; sem datas, 1800.
- **FR-004**: sem área, usar o pigmento e o ornamento de Referência. Com mais de uma, vale a primeira pela ordem fixa do plano.

### Cor (OKLCH)

- **FR-005**: cada área tem um pigmento de faixa restrita: bordô (H 15–30), sépia (55–75), verde (140–160), azul-da-prússia
  (240–260) ou ardósia.
- **FR-006**: `L` entre 0,20 e 0,36. `C` entre 0,03 e 0,08, exceto ardósia, com `C` 0,012.
- **FR-007**: o ano modula `L` e `C`; livros antigos são mais escuros e sóbrios. O autor desvia o matiz em até 8°, sem sair da
  faixa. O título muda `L` em no máximo 0,015.
- **FR-008**: título em marfim e autor e filetes em latão, nunca branco puro, com contraste mínimo de 7:1 sobre a cartela.

### Composição

- **FR-009**: ornamento em tom sobre tom, com traço fino e simetria. Páginas controlam a densidade; língua, o ritmo; título,
  detalhes finos. A intensidade é a do protótipo aprovado.
- **FR-010**: moldura dupla, lombada, textura de linho a 5 % e cartela central sólida. Ornamento e textura não passam por
  baixo do texto.
- **FR-011**: EB Garamond, guardada no projeto com a licença OFL. Autor em caixa alta espaçada. Escritas que ela não cobre
  usam uma fonte de reserva; nunca aparecem quadrados no lugar das letras.
- **FR-012**: título longo reduz o corpo e quebra em linhas; no limite, é cortado com reticências. Nunca sai da cartela.
- **FR-013**: a miniatura tem ornamento simplificado, não a imagem grande reduzida.

### Site e PDF

- **FR-014**: a imagem é gerada uma vez e guardada. A página reserva o espaço dela, para o conteúdo não pular.
- **FR-015**: se a capa falhar, a página, a leitura e o download continuam funcionando, e o erro vai para o registro.
- **FR-016**: capa de livro não publicado só é vista pelo administrador.
- **FR-017**: a capa é decorativa quando o título está ao lado (`alt=""`); o link para o leitor tem nome acessível.
- **FR-018**: PDFs enviados à mão não são alterados. Neles, a capa gerada aparece só no site.

## 3. Critérios de sucesso

- **SC-001**: em 1.000 fichas fictícias, com extremos de cada campo, todas cumprem as faixas de cor e o contraste de 7:1.
- **SC-002**: nas escritas latina, grega, cirílica, chinesa, hebraica e árabe, nenhum caractere vira quadrado e nada sai da
  cartela.
- **SC-003**: miniatura de até 25 KB e capa da página de até 120 KB; geração em até 2 s por livro nesta máquina.
- **SC-004**: a lista com 24 livros não ganha deslocamento de layout nem rolagem horizontal em 375 e 1366 px.
- **SC-005**: os 20 livros do piloto ganham capa sem baixar nada de novo.
- **SC-006**: o usuário confere uma folha com uma capa de cada área antes de os PDFs existentes serem refeitos.

## 4. Fora do escopo

Ilustração do próprio livro como capa, capa enviada pelo administrador, 3D (Three.js), capas para o acervo pessoal dos usuários
e variação de ornamento por categoria interna (Ética, Lógica).

## 5. Decisões para aprovar

- **Q1 — Áreas que não estavam no protótipo.** Recomendo as oito combinações da tabela do plano; o usuário as confere no SC-006.
- **Q2 — Quando fazer.** Recomendo antes da meta semanal, para os próximos PDFs já nascerem com a capa nova.
