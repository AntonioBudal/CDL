# Implementation Plan: Coletor da Biblioteca — Project Gutenberg

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-23 | **Status**: Aprovado em 2026-12-23

## Technical Context

Python 3.13, `httpx` (já usado nas capas e no ISBN), SQLite (`catalogo.db` da spec 130), Pillow e `pypdf`. Conversão pelo
Microsoft Edge já instalado no Windows. Nenhuma dependência nova. Testes com fonte falsa (`httpx.MockTransport`) e livros
fictícios; a rede real só é usada na T001 e no piloto.

## Constitution Check

| Regra | Situação |
|---|---|
| Dados do usuário nunca lidos | OK: processo separado, sem acesso ao `caderno.db` (SC-007) |
| Nada enviado para fora | Só pedidos de download, com a identificação aprovada na Q1 |
| Testes isolados | Pasta e banco temporários; rede bloqueada nos testes |
| Pouca memória | Espera por memória livre, prioridade baixa e um livro por vez |

## Abordagens consideradas

| Abordagem | Prós | Contras | Decisão |
|---|---|---|---|
| **Um conector por fonte, canais oficiais** | Direitos e autoria vêm da fonte; estável | Trabalho por fonte | Adotada (recomendada ao usuário) |
| Robô genérico atrás de PDFs | Mais arquivos | Não sabe o que é livre; bloqueios | Recusada |
| Só links para outros sites | Sem espaço usado | Não permite ler no site | Recusada |

| Conversão para PDF | Prós | Contras | Decisão |
|---|---|---|---|
| **Edge sem janela** | Já instalado; muitas escritas; testado aqui | Depende do Edge e gasta memória | Adotada |
| WeasyPrint | Bom CSS para impressão | Exige bibliotecas GTK no Windows | Reserva |
| Calibre | Maduro, feito para livros | Instalação grande e separada | Reserva |

## Estrutura

```text
backend/
  migrations_biblioteca/0002_coletor.py
  app/data/library_subject_map.json     classes LCC e assuntos comuns -> termos
  app/library/collector/
    __main__.py      comandos: rodar, simular, estado, reavaliar
    connector.py     interface comum
    gutenberg.py     catálogo RDF, endereços dos arquivos, limites
    http.py          pausa, tentativas, domínios, 429 e 403
    selection.py     meta, pesos e temas carentes (puro)
    clean.py         extração segura, limpeza, marca, relatório de fidelidade
    render_pdf.py    Edge: perfil temporário, tempo máximo, encerramento
    subjects.py      assuntos -> termos; fila dos sem correspondência
    pipeline.py      etapas gravadas e retomada
    resources.py     memória livre, espaço e trava
scripts/agendar-coletor.ps1             cria ou remove a tarefa do Windows
frontend/src/components/library/admin/  CollectorPanel, ReviewQueue, SubjectQueue
```

Tabelas novas no `catalogo.db`: `coleta_item` (fonte, código, etapa, motivo, tentativas, próxima tentativa),
`coleta_execucao`, `coleta_config` e `mapa_assunto`.

## Decisões

1. **Catálogo**: ler o pacote RDF em fluxo, uma ficha por vez, recusando DOCTYPE. Atualizar só o que mudou.
2. **Arquivos**: preferir o pacote HTML com imagens listado na ficha, baixado do espelho oficial que traz os arquivos
   gerados. O endereço exato no espelho é confirmado na T001; se não servir, usa-se a coleta oficial com pausa.
3. **Marca**: remover por marcadores e pelos blocos conhecidos de cabeçalho e rodapé. Qualquer sobra manda o livro para
   conferência; nunca se apaga trecho do autor por palpite. O crédito com link fica na página da obra e na página final
   do PDF, escrito como agradecimento de fonte. A T001 confere se essa redação é aceita pela licença; na dúvida, o
   crédito fica só na página da obra.
4. **Scripts bloqueados em duas camadas**: a limpeza os retira e a página leva uma política que os impede. A opção do
   Edge que desliga JavaScript não serve: no teste, nenhum PDF saiu.
5. **Escolha da semana**: `peso da língua → um terço para temas com menos de 5 livros → downloads na fonte → código`.
6. **Assuntos**: o original fica guardado; mudar o mapa reclassifica o catálogo sem baixar nada. Classificação manual
   nunca é sobrescrita.
7. **Publicação automática** exige todos os itens: direitos `livre`, limpeza sem alerta, PDF válido, ao menos uma
   categoria e nenhuma duplicata provável.
8. **Primeira execução sempre é simulação**; a meta semanal só liga depois do piloto aprovado.

## Riscos

| Risco | Mitigação |
|---|---|
| Dado errado na fonte (ano da morte, tradutor omitido) | Obra com sinal de tradução e sem tradutor vai para conferência; pedido de remoção |
| Bloqueio pela fonte | Canais oficiais, pausa, parada no 403 |
| Formatação ruim (poesia, tabelas, partituras) | Mantém o estilo do livro; piloto variado; relatório de fidelidade |
| Edge mudar numa atualização | Teste de conversão no início de cada execução; WeasyPrint ou Calibre como reserva |
| Memória disputada com o treino | Espera por 1,5 GB livre; medição na T001 |
| Poucos livros em português | Simulação mostra a contagem por língua antes do piloto; etapa 3 traz outras fontes |
