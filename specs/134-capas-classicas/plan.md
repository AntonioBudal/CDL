# Implementation Plan: Capas clássicas

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-23 | **Status**: Aprovado em 2026-12-23

## Contexto técnico

Python 3.13 e Pillow, que já é dependência. Sem biblioteca nova e sem migração. Testes com pastas temporárias e fichas
fictícias.

## Abordagens

| Abordagem | Prós | Contras | Decisão |
|---|---|---|---|
| **Pillow no servidor, imagem guardada** | Uma imagem só para site e PDF; leve; fonte garantida | Linhas e texto desenhados por código | Recomendada |
| SVG no navegador | Nítido em qualquer tamanho | Textura pesada em listas; o PDF exigiria outro caminho | Recusada |
| SVG convertido pelo Edge | Igual ao protótipo | Centenas de MB de memória por capa | Recusada |

O protótipo era SVG; a versão em Pillow precisa ser comparada com ele antes de seguir (T004).

## Áreas

Ordem fixa para livro com mais de uma área: a desta tabela. As cinco marcadas com * estão no protótipo aprovado.

| Área | Pigmento | Ornamento |
|---|---|---|
| Religião e espiritualidade * | Ardósia | Rosácea gótica |
| Filosofia * | Azul-da-prússia | Esfera armilar e construções de Euclides |
| Ciências e matemática * | Verde | Espirais áureas e círculos graduados |
| Medicina e saúde | Verde | Ramos simétricos de herbário |
| Psicologia | Ardósia | Labirinto circular |
| Artes | Bordô | Arabesco de arcos entrelaçados |
| Literatura * | Bordô | *Guilloché* em faixas |
| História * | Sépia | Carta portulano com rosas dos ventos |
| Geografia e viagens | Azul-da-prússia | Hemisférios com meridianos e paralelos |
| Ciências sociais | Sépia | Grega em molduras concêntricas |
| Línguas e linguagem | Bordô | Traçado de construção de capitulares |
| Técnica e ofícios | Verde | Engrenagens em desenho técnico |
| Referência | Ardósia | Treliça de losangos |

## Fórmulas

- `s`, `q`: hash FNV-1a com mistura final do título e do autor, entre 0 e 1.
- `e = limite((ano − 1500) / 450, 0, 1)`; `d = limite(log2(páginas / 20) / 6,7, 0, 1)`; sem páginas, `d = 0,5`.
- `H = centro da faixa + 16 (q − 0,5)`, preso à faixa; `C = 0,035 + 0,035 e`, ou 0,012 na ardósia.
- `L = 0,225 + 0,095 e + 0,03 (s − 0,5)`, preso entre 0,20 e 0,36.
- Marfim: `L 0,92 C 0,02 H 85`. Latão: `L 0,80 C 0,08 H 85`. `L` sobe de 0,01 em 0,01 até o contraste de 7:1.
- Ornamento: sulco `L − 0,10` e realce `L + 0,20`, com 60 % de opacidade e deslocamento de 0,6 em 200 unidades de largura.

## Estrutura

```text
backend/app/library/covers/
  palette.py    OKLCH, pigmentos, contraste (puro)
  ornaments.py  linhas e curvas de cada área (puro)
  draw.py       Pillow: superamostragem, textura, cartela e texto
  store.py      chave, gravação atômica e limpeza das versões antigas
backend/app/assets/fonts/                      EB Garamond e OFL.txt
frontend/src/components/public-library/WorkCover.vue
```

## Decisões

1. **Chave** = hash da ficha usada e da versão do gerador. Ficha ou gerador mudou, a chave muda. Não precisa de coluna nova.
2. **Arquivos** em `LEITORUM_LIBRARY_DIR/capas/`, contados no limite de 100 GB. Podem ser apagados: são refeitos.
3. **Três tamanhos**: 240 e 600 px de largura em WebP para o site; 1.200 px em JPEG só durante a montagem do PDF.
4. **Rota** `GET /api/biblioteca/obras/{id}/capa/{chave}-{tamanho}.webp`, com cache longo. Gera na primeira visita, uma por
   vez, só para chave atual e tamanho conhecido. A ficha e a lista trazem a chave.
5. **PDF**: `render_pdf.py` troca a capa atual pela imagem, com título e autor também em texto por baixo dela, para busca e leitor de
   tela. O número de páginas não muda, então o progresso de quem já lê continua certo.
6. **Livros do piloto**: refeitos a partir dos pacotes já guardados, com cópia do `catalogo.db` antes e troca só depois de o PDF
   novo passar nas verificações do coletor.

## Riscos

| Risco | Resposta |
|---|---|
| Hebraico, árabe ou chinês fora da EB Garamond | T001 mede as fontes do Windows; sem cobertura, a cartela usa um ornamento e o título fica só na página |
| Miniatura escura no tema escuro | Filete de latão e borda fina; conferir nos dois temas |
| Muitas capas geradas de uma vez | Fila de uma por vez; o coletor já deixa a capa pronta |
