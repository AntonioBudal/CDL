# Plano: EXP-062 — Descoberta e viabilidade de coleta de manuscrito moderno sem transcrição

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-11 · **Status:** `APPROVED` (2026-12-11)

## Contexto técnico

* **Reaproveitado:**
  * `corpus_pd.Client` (EXP-059): cliente HTTP com `User-Agent` genérico, `Retry-After` e retomada;
  * a busca do EXP-046, como lista de partida de canais;
  * o catálogo (`tools/catalogo`): fontes, itens, situações e objetos por SHA-256;
  * o motor do Leitorum (feature 124), para detecção e leitura na triagem, sem mudar nada nele;
  * as probabilidades do EXP-059 nas duas validações, para o limite de impresso.
* **Ambientes:**
  * levantamento e decisão no ambiente do subprojeto;
  * triagem no ambiente do motor (detector e leitor).
* **Pasta:** `D:\Leitorum-DI\trabalho\exp-062\`, com `fontes.json`, `amostra\` e `triagem.json`. As imagens
  ficam em `D:\Leitorum-DI\amostras\exp-062\`, pelo catálogo.

## Etapas

1. **Congelar as validações:** `splits/validacao-v1.json` (ids e SHA-256), mais um teste no subprojeto que
   confere o hash do manifesto e a ausência de sobreposição com os testes congelados.
2. **Levantamento (`harness/levantar.py`):** um adaptador por canal (Commons, Internet Archive, acervos, Zenodo,
   CE-DOHS).
   * Cada adaptador devolve fontes com licença por item, contagens, época e o mínimo seguro de pessoas.
   * Fontes sem licença por item viram `PENDING_REVIEW` no catálogo, só com metadados.
3. **Limite de impresso (`harness/limite.py`):** o percentil 99 da confiança gulosa das linhas da BRESSAY val e
   da GNHK val, nas probabilidades do EXP-059.
4. **Amostra (`harness/amostrar.py`):** 30 páginas por fonte `APPROVED` com mais de 100 páginas, até 12 fontes
   e 2 GB, pelo catálogo.
5. **Triagem (`harness/triar.py`):** detecção do motor, filtros do §3 da spec e linhas úteis por página.
6. **Decisão (`harness/decide.py`):**
   * estimativa com intervalo de 90 % (*bootstrap* das páginas, semente `exp-062`);
   * G1–G3;
   * `resultados.json` só com números.
7. **Fechamento:**
   * `report.md`, com a tabela de fontes candidatas;
   * apagar as amostras de fontes `PENDING_REVIEW`;
   * `CLAUDE.md` e os docs 08 e 10;
   * commit e merge. Push só com aprovação.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Licença só na coleção, não no item | Não conta para o portão (§3 da spec); registrada como `PENDING_REVIEW`. |
| Confiança alta não separa impresso de manuscrito | O limite vem de linhas manuscritas reais; o rotulador do EXP-063 mostra cada linha, e o relatório diz que a fração útil é uma estimativa. |
| Mínimo de pessoas mal estimado | Usa só autores ou remetentes distintos dos metadados; sem eles, documentos ÷ 10. Nunca conta páginas como pessoas. |
| Bloqueio a acesso automatizado (como a LoC no EXP-043) | O canal fica fora e o relatório registra; nada contorna o bloqueio. |
