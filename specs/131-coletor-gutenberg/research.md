# Research — Coletor da Biblioteca (Project Gutenberg)

**Data**: 2026-12-23. Medições no computador do projeto (Windows 11, 7,9 GB de RAM, com um treino rodando ao lado).

## 1. Catálogo da fonte

- Endereço: `https://www.gutenberg.org/cache/epub/feeds/rdf-files.tar.bz2` (127 MB, versão de 2026-11-15).
- 79.828 fichas, lidas em fluxo em uns 2,5 minutos. O índice próprio (`indice.jsonl`, 70 MB) é refeito só quando o
  catálogo muda, no máximo uma vez por semana.

| Situação pela regra da spec 130 | Livros |
|---|---|
| Livres | 47.804 (sem os 166 da seção 3) |
| Precisam de conferência | 29.592 |
| Recusados | 2.432 |

Livres por língua: inglês 35.949, francês 3.383, finlandês 2.504, alemão 1.727, italiano 932, holandês 662, espanhol 606,
húngaro 601, **português 514**, sueco 199, chinês 171.

Português passa do mínimo de 500 combinado na T001, mas por pouco: com 30 por semana, acaba em umas 17 semanas. Depois
disso as vagas passam sozinhas para as outras línguas, até a etapa 3 (OAPEN e Wikisource) trazer mais.

## 2. Downloads da fonte como medida de interesse

Os livros 78005 a 78127 tinham uns 24 mil downloads cada, contra 541 na mediana geral: alguém baixou o bloco inteiro. Na
primeira simulação eles ocupavam quase toda a cota de francês, alemão e finlandês. `burst_corrections` desconta a mediana
dos 21 vizinhos quando ela passa de 20 vezes a geral. Um livro popular sozinho não muda, nem os clássicos de número baixo.

## 3. Conteúdo adulto

166 livros livres trazem assunto "Erotic…"/"Pornography" ou a estante "Sexuality & Erotica". Alguns põem crianças em cena,
e um deles entrava na primeira semana em alemão. O site é aberto e sem idade mínima, então o coletor recusa todos. Obras de
estudo ("Gender & Sexuality Studies") continuam. O administrador pode cadastrar um título à mão.
**Limite:** a regra depende da marcação da fonte; um livro sem essa marca passa.

## 4. Arquivos

- Espelho oficial: `https://gutenberg.pglaf.org/cache/epub/{código}/pg{código}-h.zip`, uns 100 KB/s. A meta de 100 livros
  cabe com folga no horário.
- Alguns pacotes vêm sem as imagens (2 de 20 no piloto: 1 e 163 imagens). Elas ficam soltas ao lado do pacote; o coletor
  busca até 60 por livro, com a pausa de 5 s. Acima disso, o livro vai para conferência com o aviso.
- 555 pacotes passam de 20 MB; o limite é 60 MB.

## 5. Crédito e marca

A licença da fonte aceita referência ao nome, com link, em agradecimentos e colofões, e não a trata como uso da marca. A
página final "Sobre este arquivo" cita a fonte assim. No resto do PDF a marca não aparece.

## 6. Conversão no Edge

- Acentos, grego, cirílico, chinês, hebraico e árabe saem certos; script e imagem externa são bloqueados.
- Memória (pico comprometido): romance comum 0,4 a 0,6 GB; 1,7 milhão de letras 0,95 GB; 2,6 milhões 1,44 GB. Por isso o
  coletor pede `600 MB + 1 MB a cada 2.000 letras` quando isso passa do mínimo configurado.
- FR-011 é medido em **memória comprometível**, como no motor de leitura (feature 088), com piso de 500 MB físicos.

## 7. O que o piloto corrigiu

| Defeito | Correção |
|---|---|
| Primeira letra das falas cortada (recuo negativo caía na margem da folha) | Margem lateral no texto, não na folha |
| Livro inteiro em letra miúda (figura de 800 pontos) | Largura máxima em tudo o que tem largura fixa |
| Estilo do livro mudava a capa | Estilo do livro isolado com `@scope` |
| Crédito da transcrição partido em dois parágrafos | O primeiro pedaço sai junto |
| Folha em branco depois da capa | O primeiro capítulo não força página nova |
| "Emperor of Rome Marcus Aurelius", "-428" | Nomes com título e anos antes de Cristo |
| "Ópera" em *Guerra e Paz*, "romance" numa peça | Duas estantes amplas saíram do mapa |
| Sócrates e Pinóquio na fila de assuntos | Pessoas e personagens não pedem decisão de tema |

Resultado na biblioteca isolada: 20 de 20 livros convertidos, em 9 línguas; todos abriram no leitor; 19 de 20 (95 %) com
categoria e tema ou gênero sem ajuda (falta a *Apologia de Sócrates* em grego, só com categoria).

Os dois primeiros não geravam aviso. Agora `layout_alerts` confere cada PDF e manda o livro para conferência se eles
voltarem.

## 8. Títulos em português na busca

`backend/app/data/library_titles_pt.json` liga o código do livro aos títulos em português, só para a busca; a ficha não muda.

- **Fonte:** Wikidata (CC0), consultado uma vez em 2026-12-23. O autor é ligado pelo código do Gutenberg (P1938) e a obra pelo
  título igual na língua do livro; o código do próprio livro (P2034) completa. Mais de duas obras possíveis: fica sem título.
- **Alcance:** 1.675 livros, mais 5 do piloto escritos à mão na seção `gutenberg/manual`.
- **Limites:** livro novo na fonte depois dessa data não entra sozinho; a fonte tem alguns erros (o 14693 recebeu o nome de
  outro conto do mesmo autor). Por isso o título não aparece na tela.

## 9. Traduções sem tradutor na ficha (2026-12-24)

Achado na simulação antes de ligar a coleta: *Fiebre de amor* (Fromentin, em espanhol) e *Meditations* (Marco Aurélio, em inglês)
passavam por livres, porque a classe PQ junta quatro línguas e a classe B não diz a origem. Três sinais novos, todos levando à
conferência: a estante da fonte ("French Literature" e outras), autor morto antes do ano 1000 em língua moderna, e autor com pelo
menos três livros sem tradutor, e o dobro, em outra língua. No catálogo real, 704 dos 47.694 livres passaram a esperar; nenhum dos
17 publicados mudou. Continua escapando a tradução de um autor sem outros livros na fonte, se a folha de rosto também calar.

## 10. Livros enormes (2026-12-26)

Na primeira noite, 5 livros passaram dos 180 segundos de conversão. Medido depois, em cópias:

| Livro | HTML | Links internos | Tempo | Conta nova de memória |
|---|---|---|---|---|
| Shakespeare, Cambridge, vol. 5 | 3,3 milhões | 10.770 | 48 s | 1,6 GB |
| Dicionário Chambers, A-D | 3,1 milhões | 0 | 31 s | 1,5 GB |
| Shakespeare, obras completas | 7,2 milhões | 842 | 190 s | 2,7 GB |
| Bíblia de Figueiredo | 15,6 milhões | 95.126 | parada após 437 s | 7,1 GB |
| Novo dicionário da língua portuguesa | 20,2 milhões | 0 | parada após 37 s | 5,5 GB |

- **Limite da medição:** o treino da IA começou na mesma hora e reservou 4,8 GB, então o consumo de memória medido não é só do
  Edge. O peso dos links (50 KB cada) é uma estimativa a partir desses números.
- **O que mudou:** o tempo cresce com o HTML, até 30 minutos; a conta de memória inclui os links; quem pediria mais da metade da
  memória do computador é recusado antes de começar; e a conversão de livro grande (1,2 GB ou mais) para se a memória livre ficar
  abaixo de 400 MB por 5 segundos, sem gastar tentativa.
- **O que fica de fora:** a Bíblia e o Novo dicionário não cabem neste computador (7,9 GB) em um PDF só.
- **Cuidado ao medir:** durante essa medição a memória livre chegou a zero e o serviço do site caiu. Livro grande só se mede com a
  máquina livre e com o vigia ligado.
