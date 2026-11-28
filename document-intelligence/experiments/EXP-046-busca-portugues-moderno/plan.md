# Plano: EXP-046 — Busca de manuscrito moderno em português

**Spec:** [spec.md](./spec.md) · **Data:** 2026-11-28 · **Status:** `DONE`

## Contexto técnico

* **Reaproveitado sem alteração:**
  * `common.py` do EXP-043 (`fetch` com User-Agent próprio e pausa) e `reader_cer.py` (CER do leitor atual,
    ambiente do motor);
  * detecção de linhas e alinhamento forçado do EXP-044 (`bfl_detect.py`, `align.align_detail`), com o texto da
    página no lugar da carta;
  * o catálogo (`tools.catalogo`), só para registrar as fontes da lista curta (`add_source` com os termos).
* **Novo:** um registro da busca e um amostrador por tipo de fonte, só se a lista curta pedir.

## Etapas

### 1. Busca (sem download)

* Busca na web e leitura das páginas de cada canal da spec (§2). Cada candidato vira uma entrada em `fontes.json`:
  nome, endereço, canal, língua, época, manuscrito ou não, tipo de transcrição, licença declarada e onde ela está,
  acesso, estimativa de volume e decisão (lista curta ou motivo da exclusão).
* Quando a licença se contradiz entre páginas, valem os mesmos critérios da estratégia v3: a mais restritiva, com
  as evidências anotadas.
* Corpora com transcrição em formato de edição (marcas de abreviatura, quebras, rasuras): anotar se as quebras de
  linha do original estão marcadas. Isso decide entre linha e página no passo 2.

### 2. Amostra da lista curta

Para cada fonte, até 20 páginas ou 200 linhas, em `D:\Leitorum-DI\amostras\exp-046\<fonte>\`, com manifesto
JSONL: endereço, data, licença, SHA-256 dos termos e de cada arquivo.

* **Transcrição por linha:** recorte pelas coordenadas da fonte e CER do leitor atual.
* **Transcrição por página:** detecção de linhas do produto, alinhamento forçado com a regra de palavra partida e
  os filtros da BFL (CER ≤ 0,45 contra o trecho, ≥ 3 palavras). Mede o rendimento e o CER nas linhas aceitas.
  Limpeza do texto de edição antes de alinhar (marcas editoriais fora; caractere fora do dicionário do leitor
  conta como descarte).
* **Conferência a olho** de 20 recortes por fonte, como no EXP-044, contando os rótulos errados. Nada sai da
  máquina.

### 3. Fechamento

* Classificar cada fonte da lista curta e registrá-la no catálogo com os termos.
* Estimar o total de linhas aproveitáveis: volume × rendimento da amostra.
* Apagar as amostras de fonte não aprovada.

## Orçamento

| Item | Custo estimado |
| :--- | :--- |
| Busca e leitura de páginas | algumas horas de trabalho do agente; custo zero |
| Amostras | ≤ 2 GB no D: |
| Detecção e alinhamento | ~5 s por página; ≤ 20 páginas por fonte |

## Riscos

| Risco | Mitigação |
| :--- | :--- |
| O mais promissor está na Wikimedia, que pede contato no User-Agent | estimar pelas páginas avulsas; a amostra espera a decisão do usuário |
| Corpora de linguística sem licença declarada | `PENDING_REVIEW`, só metadados; entra na pergunta aos autores |
| Transcrição de edição que não segue a linha do original | o alinhamento por página resolve, e o rendimento mostra o custo |
| Imagens de baixa resolução (miniaturas) | anotar a resolução; abaixo de ~1.000 px de largura por página, fora |
| Nada achado | o resultado vale. A busca fica registrada e a decisão volta ao usuário (spec §4) |
