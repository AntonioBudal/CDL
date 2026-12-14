# Roadmaps v3 — leitor geral (várias letras)

> **Revisado em 2026-11-20 pela [estratégia de dados v2](./09-estrategia-de-aquisicao-de-dados.md)** (aprovada): os
> dados vêm só da internet, a custo zero; saem o kit de amigos (F-DI-13.03 vira catálogo de procedência), a
> F-DI-13.04 e a Dados-13.G; o teste usa as divisões oficiais por escritor das bases públicas (§10 da estratégia).
>
> **EXP-031P (2026-11-23):** nenhuma fonte aberta liberada (latino moderno, histórico, sintético) melhora o
> português moderno com o orçamento do EXP-014; a E4 (coleta em escala) está suspensa e a estratégia de dados
> será revista ([report](../../experiments/EXP-031P-quais-fontes-ajudam/report.md)).
> Revista em 2026-11-23 ([v3](./10-revisao-da-estrategia-de-dados.md), aprovada): próximo é o EXP-044 (fontes em
> português: TraPrInq, BFL alinhada, treino longo).
> **EXP-044 (2026-11-24):** só a BFL (`EXPERIMENT_ONLY`) ajuda: BRESSAY 29,9 % → 23,0 %, autor 65,8 % → 53,1 %,
> GNHK 15,1 % → 20,5 %; TraPrInq, mistura e treino 4× mais longo não passam na régua
> ([report](../../experiments/EXP-044-portugues-perto-do-dominio/report.md)).
> **EXP-045 (2026-11-25):** a receita BFL 75 % + GNHK de treino 25 % mantém o português (BRESSAY 23,3 %) e o
> inglês em foto (GNHK 15,0 %); autor 58,1 % ([report](../../experiments/EXP-045-bfl-sem-perder-o-ingles/report.md)).
> **EXP-046 (2026-11-28):** nenhuma fonte aberta substitui a BFL; FLY depende de pergunta de licença ao CLUL e
> LdoD é uma pessoa só ([report](../../experiments/EXP-046-busca-portugues-moderno/report.md)).
> **EXP-047 (2026-11-29):** o LdoD (uma mão, `APPROVED`) não ajuda: BFL + LdoD 26,1 %, LdoD + GNHK 33,7 % no
> BRESSAY; a receita segue G1 e a decisão de dados volta ao usuário ([report](../../experiments/EXP-047-ldod-na-receita/report.md)).
> **EXP-048 (2026-11-29):** a receita G1 passa a usar a taxa 2,5e-5: BRESSAY 23,2 %, acentos 32,6 %, GNHK 14,5 %
> (média de duas sementes); autor 57,9 % ([report](../../experiments/EXP-048-g1-taxa-menor/report.md)).
> **EXP-049 (2026-11-30):** treino 2–4× mais longo não melhora o português (BRESSAY 23,3–24,2 % contra 23,2 %)
> nem o autor; a receita fica com 392 passos ([report](../../experiments/EXP-049-treino-longo-taxa-nova/report.md)).
> **EXP-050 (2026-12-02):** o tamanho de 512 px não explica o erro do autor (BRESSAY +4,4 e GNHK +2,0 pontos
> quando reduzidos a 512 px); a distância vem da letra e do conteúdo ([report](../../experiments/EXP-050-medida-em-512-px/report.md)).
> **EXP-051 (2026-12-02):** nem palavras curtas nem números e símbolos explicam o autor; o erro está na palavra
> comum e é sobretudo texto omitido em 20 linhas densas ([report](../../experiments/EXP-051-erro-por-tipo-de-palavra/report.md)).
> **EXP-052 (2026-12-05):** o recorte reto das linhas do autor pegava tinta das vizinhas; com o polígono
> endireitado a receita lê 51,3 % em vez de 57,8 %, e esse passa a ser o recorte da medida do autor ([report](../../experiments/EXP-052-recorte-das-linhas-do-autor/report.md)).
> **EXP-053 (2026-12-05):** folga acima e abaixo do polígono não ajuda; a medida do autor fica no A2, e o que
> resta é a letra ([report](../../experiments/EXP-053-folga-no-poligono/report.md)).
>
> **EXP-055 (2026-12-05):** o gerador Emuru, candidato a fonte `APPROVED` de português manuscrito, não passou no
> piloto (27,5 % de linhas ilegíveis); a falha está na parada da geração
> ([report](../../experiments/EXP-055-linhas-geradas-pelo-emuru/report.md)).
>
> **EXP-056 (2026-12-07):** com a parada corrigida, as linhas do Emuru ensinam mais que fontes (BRESSAY 28,7 %
> contra 32,6 %), mas não substituem o português real (R1: 23,2 %; limite 27,0 %). O caminho gerador fecha
> ([report](../../experiments/EXP-056-emuru-com-parada/report.md)).
>
> **EXP-054 (2026-12-08):** o Qwen3-VL-4B local (o EXP-029 desta lista, medido nas linhas) lê melhor que a
> receita no BRESSAY (19,7 % contra 22,7 %) e no GNHK, mas não na letra do autor (87,6 % contra 51,3 %; inventa
> texto em vez de omitir) e leva 23,7 s por linha. Não há professor local desse tamanho
> ([report](../../experiments/EXP-054-vlm-local-nas-linhas/report.md)).
>
> **EXP-057 (2026-12-08):** decodificar o R1 com busca em feixe e um modelo de língua de caracteres próprio,
> feito de texto aberto, leva o BRESSAY de 23,2 % a 15,4 % e o autor de 51,3 % a 46,5 %, sem treino nem imagem
> nova; o inglês perde 1,3 ponto. É o "decodificador próprio" do roadmap MP, agora com medida
> ([report](../../experiments/EXP-057-modelo-de-lingua-na-decodificacao/report.md)).
>
> **EXP-058 (2026-12-09):** com um segundo modelo, em inglês, e a escolha por linha da leitura de maior
> pontuação, o decodificador vale para as duas línguas: BRESSAY 15,4 %, GNHK 14,6 % → 12,3 %, autor 46,7 %.
> A regra "só para português" sai; a receita é uma só
> ([report](../../experiments/EXP-058-modelo-de-lingua-bilingue/report.md)).
>
> **EXP-059 (2026-12-10):** o decodificador também serve ao leitor do site, sem treino e só com texto em domínio
> público (Wikisource PT e EN): BRESSAY 29,3 % → 21,1 %, GNHK 15,1 % → 12,5 %, autor 57,3 % → 53,4 %, com
> 289 MB e ~1,6 s por página. Decisão: vai ao site por uma spec própria do Leitorum
> ([report](../../experiments/EXP-059-modelo-de-lingua-no-leitor-do-site/report.md)).
>
> **EXP-060 (2026-12-10):** triplicar o português em domínio público (7,1 M de caracteres) rende só 0,47 ponto
> no BRESSAY sem poda e nada dentro do orçamento de memória; o motor fica como está. O modelo de língua chegou
> perto do teto do texto aberto ([report](../../experiments/EXP-060-mais-portugues-em-dominio-publico/report.md)).
>
> **EXP-061 (2026-12-11):** o leitor treinado só com dados `APPROVED` (E1, Emuru + GNHK), com o mesmo modelo de
> língua, fica 0,49 ponto à frente do motor no BRESSAY (a regra pedia 1,0); o motor fica como está. O próximo
> salto depende de manuscrito em português com licença para produto
> ([report](../../experiments/EXP-061-leitor-approved-com-modelo-de-lingua/report.md)).
>
> **EXP-062 (2026-12-11):** manuscrito moderno em português com licença no item, sem transcrição, não existe em
> volume nos canais abertos: 208 linhas úteis no limite de baixo (portão 6.000), 39 pessoas. A coleta na
> internet acaba; o rotulador fica para LdoD, TraPrInq e respostas de licença
> ([report](../../experiments/EXP-062-descoberta-de-manuscrito-moderno/report.md)).
>
> **Licenças (2026-12-12):** os autores da BFL e do BRESSAY autorizaram o uso no Leitorum (não comercial, sem
> redistribuir imagens e transcrições, com citação); as duas fontes passaram a `APPROVED` e o L-01 fechou. A
> receita R1 (BFL + GNHK) e o treino do BRESSAY podem ir a um modelo do produto
> ([respostas](./mensagens-de-licenca.md)).
>
> **EXP-063 (2026-12-13):** com os leitores do site, revisar linhas do LdoD renderia ~186 por hora na metade
> mais fácil da fila (portão 300); o rotulador fica no protótipo (`tools/rotular/`)
> ([report](../../experiments/EXP-063-pre-rotulagem-e-rotulador/report.md)).
>
> **EXP-064 (2026-12-14):** o leitor B1 (G1 + 8 mil linhas do BRESSAY treino, ciclo `produto`), com o modelo de
> língua do site, leva o BRESSAY de 21,1 % para 9,2 %, o autor de 53,4 % para 38,7 % e o LdoD de 38,5 % para
> 31,5 %, com o GNHK em 12,3 % (site 12,5 %). H1–H4 confirmadas: o B1 é candidato ao site por uma feature do
> Leitorum ([report](../../experiments/EXP-064-leitor-do-produto-com-bfl-e-bressay/report.md)).

**Data:** 2026-11-20 · **Status:** `APROVADO` pelo usuário em 2026-11-20 · **Substitui:** as partes
do [roadmap v2](./05-roadmaps.md) que ajustam o leitor à letra do autor. O que não é citado aqui continua como no v2.

---

## 1. O que mudou

**Decisões do usuário (2026-11-20):**

1. "Não quero ajustar a minha letra … quero fazer um **leitor geral**." O leitor deve funcionar para pessoas
   cuja letra ele nunca viu.
2. Os amigos do usuário podem mandar fotos de cadernos.
3. As fotos originais do usuário foram perdidas; as 20 páginas de teste existem só em 512 px.

**O que os experimentos já mostraram e continua valendo:**

* **O leitor é o problema** (EXP-028B, 512 px): com as caixas certas, o leitor do produto ainda erra 50,9 %;
  ele responde por ~4/5 do erro. A detecção vale até ~11 pontos; a ordem, 2,5.
* **Ajuste fino com muitas letras generaliza** (EXP-014, H2 confirmada): o leitor ajustado com o BRESSAY
  (redações em português de muitas pessoas) caiu para **13,6 %** de CER em pessoas **fora do treino**. É a
  evidência de que um leitor geral em português é alcançável em CPU — com duas ressalvas: eram redações
  **digitalizadas**, não fotos (em foto, o mesmo leitor foi a 21,6 %, EXP-019), e o BRESSAY tem licença só de
  pesquisa (`NEEDS VALIDATION`), então não pode ir ao produto.
* **Poucas páginas já rendem muito** (EXP-018, cada página de uma pessoa diferente, validação em pessoas fora do
  treino): 50 páginas dão 88 % do ganho, 150 páginas chegam a 13,7 %.
* **Fotos reais não se substituem por degradação artificial** (EXP-021), e a régua precisa ser **por linha**
  (EXP-028A).

## 2. Princípios novos

| Princípio | Regra |
| :--- | :--- |
| **Separação por pessoa** | Cada pessoa fica inteira em **um só** conjunto (treino, validação ou teste). O teste mede letras nunca vistas. A trava é por pessoa, além do hash da página. |
| **A medida principal** | CER e WER **nas pessoas do teste**, mais o CER da **pior pessoa** (um leitor geral não pode ser ótimo para uns e inútil para outros). |
| **Consentimento** | Ninguém entra sem termo assinado: uso local, nunca Git nem serviço externo, finalidade (treinar e medir o leitor), direito de retirar a qualquer momento (o retirado sai de todos os conjuntos e o próximo modelo é treinado sem ele). |
| **Anonimato** | Pessoas viram `w01`, `w02`…; nomes e termos assinados ficam fora do Git; no repositório, só o id, a data do termo e o hash do arquivo do termo. |
| **Fotos originais** | Arquivo do celular em tamanho cheio, sem passar por mensageiro (que comprime). Páginas de estudo que a pessoa aceita mostrar. |
| **Quem transcreve** | De preferência, a própria pessoa (é quem lê a própria letra), num arquivo de texto com **uma linha do papel por linha**. |

## 3. De onde vêm os dados

| Fonte | O que é | Pode ir ao produto? | Papel |
| :--- | :--- | :---: | :--- |
| **Amigos** | fotos + transcrição por linha, com termo | sim, com o termo | treino, validação e o **teste geral** |
| **Páginas do usuário** | 20 de teste em 512 px (4 com referência por linha); 31 sem imagem | sim | uma pessoa entre as outras; o teste em 512 px vira **teste do autor (legado)**, acompanhado mas não decisivo |
| **Texto sintético em português** | linhas geradas com fontes manuscritas livres (OFL) sobre papel | sim | pré-treino e variedade (EXP-035) |
| **GNHK** | manuscrito fotografado, **inglês**, CC-BY-4.0 | sim, com atribuição | detecção e pré-treino de traço; não ensina português |
| **BRESSAY** | redações em português, muitas pessoas | **sim** desde 2026-12-12 (autorização dos autores; antes, só pesquisa) | a maior fonte em português (item **L-01** ✅); o teste e a validação congelados ficam fora do treino |

## 4. Conjuntos

* **`test-geral`** — 3 pessoas inteiras (≈ 30 páginas), sorteadas entre as primeiras a entregar, congeladas antes de
  qualquer medida.
* **`dev-val`** — 2 pessoas inteiras (≈ 20 páginas), para escolher modelos, limiares e épocas.
* **`dev-train`** — todas as outras pessoas (o usuário incluído, quando houver imagens).
* **`test-autor-512`** — as 20 páginas do usuário em 512 px: acompanhada em todo relatório, com a marca "512 px".
* O `dev-val` antigo (10 páginas do usuário, sem imagem) é aposentado: uma validação de uma pessoa só não mede
  generalização.

## 5. Versões revisadas

### 0.13 — Régua e coleta multi-pessoa

| Item | O quê | Aceite | Depende de |
| :--- | :--- | :--- | :--- |
| **F-DI-13.03** (novo) | **Kit de coleta**: modelo de termo de consentimento, guia de foto de 1 página, registro anônimo de pessoas (`w01`…, fora do Git o que identifica), `register.py` com `writer_id`, pasta por pessoa | termo e guia aprovados pelo usuário; registro de 2 pessoas fictícias de ponta a ponta | — |
| **F-DI-13.04** (novo) | **Transcrição pela própria pessoa**: importar um `.txt` por página (uma linha do papel por linha) e alinhá-lo às caixas (generaliza o rascunho alinhado do EXP-028A); `writer_id` na ferramenta | página fictícia importada com 100 % das linhas no lugar certo quando o motor acha todas as caixas | F-DI-13.03 |
| **F-DI-13.02** (trazido de volta) | Harness com **trava por pessoa e por hash** entre treino, validação e teste; relatório com CER por pessoa e da pior pessoa | teste automatizado do bloqueio; relatório reproduzível | F-DI-13.03 |
| **Dados-13.G** (novo) | **Coleta, fase 1**: ≥ 8 pessoas além do usuário × 8–10 páginas (≈ 80 páginas, ≈ 1.500 linhas) [estimativa a calibrar] | 3 pessoas no `test-geral`, 2 no `dev-val`, o resto no treino, tudo com termo | F-DI-13.03/04 |
| **EXP-029** (medido no EXP-054: sem professor) | Professores locais (VLM) para rascunho, agora no `dev-val` de 2 pessoas | escolher o professor com menor CER no `dev-val` em ≤ 5 GB de RAM | Dados-13.G |
| **EXP-030A/B** (mantidos) | Calibrar detecção e escala, agora em fotos de várias pessoas | recall de linhas ≥ 92 % no `dev-val` | Dados-13.G |
| **L-01** ✅ (novo, do usuário) | Pedir aos autores do BRESSAY autorização de uso no Leitorum | resposta registrada: **sim** (2026-12-12), `APPROVED` no catálogo | — |

**Saída do 0.13:** coleta fase 1 completa e congelada, detecção calibrada (M1) no `test-geral`.

### 0.14 — Leitor geral v1

| Item | O quê | Aceite |
| :--- | :--- | :--- |
| **EXP-A2** (mantido) | dicionário de caracteres do leitor × português do `dev-val` | cobertura 100 % ou plano de expansão |
| **EXP-033G** (substitui 033A/B) | ajuste fino do PP-OCRv6 small com o `dev-train` de várias pessoas (+ sintético; + BRESSAY só se L-01 autorizar), melhor época pelo `dev-val`; curva por **número de pessoas** (4 → 6 → todas) | CER no `test-geral` ≤ 30 % e pior pessoa ≤ 40 % [hipóteses a calibrar com a fase 1] |
| **EXP-035** (mantido) | sintético PT-BR: quanto ajuda com poucas pessoas reais | ganho líquido no `dev-val` |
| **EXP-034** (mantido) | disputa de arquitetura leve | só troca com ≥ 2,5 pontos no `dev-val` |
| **EXP-A6/A7** (mantidos) | sementes, congelamento de camadas; INT8 × FP32 | receita e exportação fixadas |
| **DG-3 / CR-F14.x** | promoção ao motor | CER no `test-geral` ≤ 30 %, ≤ 10 s e ≤ 1,5 GB por página |

### 0.14.5 — Coleta pelo próprio Leitorum

Os CR-F13.1/13.2 do v2 ganham peso: o Leitorum já tem várias contas; com **conferência linha a linha** e
**exportador com consentimento por conta**, amigos que usarem o Leitorum passam a contribuir pelo próprio uso
(opt-in, desligável, com o mesmo termo). Isso substitui a coleta manual como fonte principal a partir do 0.15.

### 0.15 — Leitor geral v2, léxico e ordem

* **Dados-15.G:** 15–25 pessoas; um **teste de deriva por pessoas novas** (pessoas que chegaram depois) em vez
  de páginas novas do mesmo autor.
* **EXP-037:** léxico **geral** de português (corpus livre); sai o léxico das notas do autor.
* **EXP-038:** ordem e zonas (inalterado).

### 0.16 — Fórmulas, zonas e LDF 2.1

Inalterado, com uma ressalva: os recortes de fórmula vêm de várias pessoas.

### MP — Modelo próprio geral

Inalterado na forma (pré-treino sintético + ajuste fino), mas o alvo passa a ser **o leitor geral**: comparação
no `test-geral` e na deriva por pessoas novas.

## 6. O que sai ou muda

| Item do v2 | No v3 |
| :--- | :--- |
| EXP-033A/033B (ajuste à letra do autor) | **sai** → EXP-033G (várias pessoas) |
| Dados-13.1, 14.1 (páginas do autor) | **sai** → Dados-13.G, 15.G (várias pessoas) |
| MP-0 léxico do autor | **sai** → léxico geral (EXP-037) |
| MP-6 "outros autores" (adiado) | **vira o objetivo central** |
| `frozen-test-v3` (20 páginas do autor) | vira `test-autor-512` (legado); o portão passa a ser o `test-geral` |
| EXP-028A (referência do autor) | mantido como está (resultado parcial); a régua por linha vale para todos |

## 7. Primeiro passo

**F-DI-13.03, o kit de coleta** — sem ele não dá para pedir nada aos amigos com segurança. Spec, plano e tarefas
apresentados para aprovação antes de qualquer código, como sempre.

## 8. O que depende do usuário

1. **Aprovar este v3** (ou ajustar).
2. **Quantas pessoas dá para chamar** e se elas topariam transcrever as próprias páginas (≈ 10 min por página).
3. **L-01:** se quer pedir aos autores do BRESSAY autorização de uso (posso escrever o texto do pedido).
