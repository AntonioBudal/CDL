# Implementation Plan: Modo leitura

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-23 | **Status**: Aprovado em 2026-12-23

## Contexto técnico

FastAPI, SQLite e Vue 3, já em uso. Sem dependência nova e sem migração. Exige reiniciar o serviço no fim. Os 20 livros do piloto já têm
o HTML guardado (35,5 MB no total); os próximos também terão, então a coleta não precisa ser refeita.

## Abordagens

| Abordagem | Prós | Contras | Decisão |
|---|---|---|---|
| **HTML guardado, servido em partes** | Fiel; leve; serve ao estudo e à voz | Só para livros do coletor | Recomendada |
| Texto extraído do PDF no navegador | Vale para todos | Quebra notas, versos e tabelas; sem imagens | Recusada |
| Gerar EPUB e abrir com um leitor pronto | Formato padrão | Dependência nova e outro sistema de posição | Recusada |

## Estrutura

```text
backend/app/library/reading.py      partes, links, limpeza final e cache
backend/app/routers/library_public.py  índice, parte e imagem
frontend/src/components/public-library/BookText.vue   texto, posição e notas
frontend/src/utils/readingPosition.ts                 trecho <-> página
frontend/src/composables/useReaderSettings.ts         (da spec 135) letra e fundo
backend/tests/test_feature_136_leitura.py, frontend/tests/feature-136-texto.test.mjs
```

## Decisões

1. **Rotas**, todas com 404 para livro não publicado: `GET /api/biblioteca/obras/{id}/texto` (partes e títulos), `…/texto/{parte}` e
   `…/texto/imagens/{nome}`, esta só com nomes que constam no pacote.
2. **Cache** em `LEITORUM_LIBRARY_DIR/leitura/`, preparado na primeira abertura, um livro por vez, e contado nos 100 GB. Pode ser apagado.
3. **Estilo:** o CSS do livro não é usado. Classes comuns da fonte (verso, fala, recuo, centralizado) viram poucas classes nossas.
4. **Âncoras** ganham prefixo próprio, para não colidir com o site.
5. **Posição** = parte e número do parágrafo. Na troca, as primeiras palavras da página são procuradas no texto, e o contrário ao voltar.
6. **Progresso** novo tem campos opcionais. O que já está guardado continua sendo lido.

## Riscos

| Risco | Resposta |
|---|---|
| Livro com estrutura estranha | Divisão por tamanho entre parágrafos e teste de palavras iguais (SC-001) |
| Trecho repetido (refrão, título corrido) | Procurar perto da posição proporcional; na dúvida, começo do capítulo |
| Capas (134) mexem nas mesmas rotas | Começar só depois de a 134 chegar ao `main` |
