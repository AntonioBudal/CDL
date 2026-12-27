# Instruções Operacionais para o Claude Code — Leitorum Document Intelligence

Bem-vindo ao subprojeto **`document-intelligence/`** do ecossistema **Leitorum**.

---

## 1. Regra Absoluta de Escopo

Você está atuando com **responsabilidade exclusiva dentro do diretório `document-intelligence/`**.
- **NUNCA** modifique arquivos fora de `document-intelligence/` (especialmente `frontend/`, `backend/`, `caderno-leitura-0.1/` ou o banco de dados `caderno.db`).
- Toda a sua inteligência, código, testes, modelos e dados devem residir dentro desta pasta.
- Leia o arquivo [`AGENTS.md`](./AGENTS.md) na íntegra para compreender a constituição e os princípios inegociáveis.

---

## 2. Gerenciamento do Ambiente com `uv`

Este é um projeto Python independente gerenciado com **`uv`**. O namespace do pacote é **`leitorum_di`**.

Comandos fundamentais a partir de `document-intelligence/`:

```powershell
# Sincronizar o ambiente virtual e dependências
uv sync

# Executar a suíte de testes automatizados
uv run pytest

# Executar com verbosidade
uv run pytest -v

# Verificar formatação e linter
uv run ruff check .

# Executar comandos do módulo
uv run python -m leitorum_di
```

---

## 3. Estado Atual do Projeto e Próxima Tarefa

- **Status**: **`EXP-000` aceito pelo usuário em 2026-09-30** (ver [`experiments/EXP-000/RESULTS.md`](./experiments/EXP-000/RESULTS.md)).
- **EXP-001 aceito em 2026-10-02**, com o [ADR-001](./docs/adr/ADR-001-nao-adotar-htr-pronto-sem-portugues.md) aceito: nenhum HTR pronto sem treino em português é adotado.
- **EXP-002 aceito em 2026-10-05**, com o [ADR-002](./docs/adr/ADR-002-segmentacao-de-layout-doc-ufcn-heron.md) aceito: Doc-UFCN `norhand` (linhas), Docling Heron (blocos) e retificação por contorno são a direção de trabalho; nada entra em `src/` sem validação em fotos reais e spec de produto. A exceção de licença do docTR (`NEEDS VALIDATION`) valeu só para o EXP-002.
- **EXP-003 aceito em 2026-10-12**, com o [ADR-003](./docs/adr/ADR-003-ordem-de-leitura-por-ancoragem.md) aceito: ordem de leitura por ancoragem de regiões laterais; a detecção de blocos é o gargalo de ponta a ponta.
- **Contrato LDF 2.0 aceito em 2026-10-12**, com o [ADR-004](./docs/adr/ADR-004-contrato-ldf-2.0.md) aceito (feature [`specs/001-contrato-ldf/`](./specs/001-contrato-ldf/)): fonte normativa em `src/leitorum_di/contracts/ldf/schemas/ldf-2.0.schema.json`, descrição em [`docs/ldf.md`](./docs/ldf.md). O schema 2.0 não é mais editado; mudança entra como versão nova.
- **EXP-007 aceito em 2026-10-13**, com o [ADR-005](./docs/adr/ADR-005-layout-nao-confirmado-em-imagens-reais.md) aceito: a direção de layout do ADR-002 **não se confirma** em imagens reais (F1 de linhas 0,35–0,37 contra 0,78–0,93 no sintético); retificação por contorno suspensa; Heron só como detector da região de texto. **Regra nova:** nenhum componente de layout vira direção de trabalho sem medição em imagens reais; as divisões de teste do GNHK e do BRESSAY são o benchmark de referência para linhas.
- **EXP-008 executado em 2026-10-14** ([RESULTS](./experiments/EXP-008/RESULTS.md), [ADR-006](./docs/adr/ADR-006-deteccao-de-linhas-pp-ocr.md) `ACCEPTED` por delegação em 2026-10-18): o detector de texto do PP-OCRv6 (via `rapidocr`, ambiente `experiments/EXP-008/envs/ppocr`) + fusão de fragmentos dá F1 de linhas 0,812 (GNHK) e 0,982 (BRESSAY); Doc-UFCN fica em 0,428 e 0,675.
- **EXP-009 executado em 2026-10-14 por delegação** ([RESULTS](./experiments/EXP-009/RESULTS.md), [ADR-007](./docs/adr/ADR-007-leitura-pp-ocr-sem-portugues-suficiente.md) `ACCEPTED` por delegação em 2026-10-18): o reconhecedor PP-OCRv6 small lê as linhas do EXP-001 com CER 38,5 % (antes 69,4 %) e inglês fotografado com 14,8 %; acentos com 80 % de erro; ADR-001 mantido.
- **EXP-010 executado em 2026-10-14 por delegação** ([RESULTS](./experiments/EXP-010/RESULTS.md); evidência acrescentada ao ADR-007): melhor leitura em português é o PP-OCRv6 small com recorte ampliado 2× (CER 34,4 %); medium (58,7 %) e latino (42,8 %) não superam. Modelos novos em `models/exp-010/` (fora do Git).
- **Autonomia (usuário, 2026-10-18):** "não precisa me pedir para tomar decisões mais, sempre aceitarei o seu plano e suas permissões". Planos, instalações e aceites passam a ser feitos **por delegação**, registrados como tal; as regras do projeto (escopo, privacidade, licenças, disco, RAM, nada em `src/` sem validação em caderno) continuam valendo.
- **EXP-011 concluído em 2026-10-18 por delegação** ([RESULTS](./experiments/EXP-011/RESULTS.md)): correção lexical depois do small 2× dá WER 67,0 % e CER 33,8 % (antes 74,1 % e 34,4 %); ajuda pouco.
- **EXP-012 concluído em 2026-10-18 por delegação** ([RESULTS](./experiments/EXP-012/RESULTS.md), [ADR-008](./docs/adr/ADR-008-pipeline-de-referencia.md)): pipeline foto → LDF 2.0 de referência; CER de página 27,5 % (fotos, inglês), 36,2 % (português 3×), 45,8 % (português nativo); 100 % LDF válido; texto em português é rascunho.
- **EXP-013 concluído em 2026-10-18 por delegação** ([RESULTS](./experiments/EXP-013/RESULTS.md)): escala automática da página (linhas a ~80 px) incorporada ao ADR-008; redação original 35,9 % de CER (antes 45,8 %), fotos 27,3 %.
- **EXP-014 concluído em 2026-10-22 por delegação** ([RESULTS](./experiments/EXP-014/RESULTS.md), [ADR-009](./docs/adr/ADR-009-margem-de-leitura-e-ajuste-fino.md)): ler o reconhecedor direto pelo ONNX Runtime com 640 px de margem à direita reduz o CER de linha de 41,9 % para 29,7 % (o `rapidocr` piorava o modelo); ajuste fino experimental com o BRESSAY (< 1 época, CPU) leva a 13,6 % (12,4 % com correção lexical). Modelo ajustado só para experimento.
- **EXP-015 concluído em 2026-10-22 por delegação** ([RESULTS](./experiments/EXP-015/RESULTS.md)): pipeline com leitura direta e margem — redações 27,5 % de CER de página (antes 35,9 %), fotos 27,4 %; 7,4 s por página; incorporado ao ADR-008.
- **EXP-016 concluído em 2026-10-22 por delegação** ([RESULTS](./experiments/EXP-016/RESULTS.md)): ler em lote dá o mesmo texto e não acelera; o custo por página é meio detecção na página ampliada, meio margem de leitura. Pipeline do ADR-008 mantido; conjuntos de teste não usados.
- **EXP-017 concluído em 2026-10-22 por delegação** ([RESULTS](./experiments/EXP-017/RESULTS.md)): leitor ajustado do EXP-014 exportado para ONNX (`models/exp-017/`, fora do Git, só experimento) no pipeline do ADR-008 — redações 27,5 % → **11,8 %** de CER de página; inglês 27,4 % → 33,4 %. Registrado no ADR-009.
- **EXP-019 concluído em 2026-10-26 por delegação** ([RESULTS](./experiments/EXP-019/RESULTS.md)): páginas degradadas como foto — leitor ajustado 11,8 % → 21,6 % (leve) e 70,6 % (forte); a perda vem do leitor e do detector diante da degradação.
- **EXP-018 concluído em 2026-10-26 por delegação** ([RESULTS](./experiments/EXP-018/RESULTS.md)): curva de aprendizado — 16 / 50 / 150 páginas de treino dão 19,6 % / 15,8 % / 13,7 % de CER de validação (647 páginas: 13,5 %). Pedido de dados para o produto: mínimo ~50 páginas, alvo ~150, fotos transcritas linha a linha.
- **EXP-020 concluído em 2026-10-26 por delegação** ([RESULTS](./experiments/EXP-020/RESULTS.md)): medir a altura da linha no quadrilátero não reduz o erro em foto (leve 21,6 % → 21,6 %; forte 70,6 % → 74,1 %); não adotado, regra de escala do ADR-008 mantida. Corrige o diagnóstico do EXP-019.
- **EXP-021 concluído em 2026-10-26 por delegação** ([RESULTS](./experiments/EXP-021/RESULTS.md)): treinar o leitor com metade das linhas degradadas como foto quase não muda o erro (digitalizada 11,8 % → 12,1 %, foto leve 21,6 % → 21,4 %, forte 70,6 % → 69,9 %); não adotado. As páginas pedidas para o produto devem ser fotos.
- **EXP-022 concluído com ressalva em 2026-10-27 por delegação** ([RESULTS](./experiments/EXP-022/RESULTS.md)): páginas do BRESSAY impressas e fotografadas pelo usuário, mas entregues já convertidas e recortadas (sem inclinação de câmera) — leitor ajustado 11,0 % contra 10,7 % nas mesmas páginas digitalizadas. Página limpa por software lê como digitalização; o custo da foto crua do celular segue sem medida (pede fotos JPG/HEIC sem conversão).
- **Pipeline promovido ao Leitorum em 2026-10-27** (feature 086 do Leitorum, decisão do usuário; [ADR-008 §5](./docs/adr/ADR-008-pipeline-de-referencia.md)): leitor original (Apache-2.0) em `caderno-leitura-0.1/motor/`, texto como rascunho salvo como Estudo; validação com foto crua dispensada pelo usuário; paridade 458/458 linhas com o EXP-019. A regra de escopo abaixo continua: o trabalho no Leitorum foi autorizado pelo usuário para essa feature, não para os experimentos.
- **EXP-023 concluído em 2026-10-27** ([RESULTS](./experiments/EXP-023/RESULTS.md), [ADR-010](./docs/adr/ADR-010-organizacao-nas-4-secoes.md) `ACCEPTED` pelo usuário): organização do texto nas 4 seções do Estudo em Python puro, < 10 ms por página; páginas fictícias 0,93 / 0,82 de Macro-F1 (limpo / CER 25 %); estudos reais do usuário (N = 3, cópia via backup em modo leitura, só números) 0,50. Proposta: botão revisável no Leitorum, calibração local desligada; implementação no Leitorum pela feature 089 (Spec Kit próprio).
- **EXP-024 concluído em 2026-10-28** ([RESULTS](./experiments/EXP-024/RESULTS.md); revisado pelo usuário, com as
  três recomendações executadas pelo EXP-025 e pela feature 091 do Leitorum):
  melhoria contínua do Organizador e da pós-correção da leitura, em Python puro, com dados fictícios congelados,
  leitor simulado e D-usuário prequencial (banco ativo do D:, só números). **Portão de adoção não atingido;
  H1–H5 refutadas.** Achados:
  - as pistas novas de referência levam o F1 de Referências do perfil de fichamento em lista de 0,00 a 0,78;
  - sem travas, aprender com feedback ruidoso fica abaixo do V4 (0,693 contra 0,704); com elas, 0,739;
  - no regime limpo, só os pesos online com as pistas rendem mais (0,777) que o motor completo (0,758);
  - a pós-correção da leitura tira só 6–7 % do erro a 25 % de CER e estraga palavras certas.

  Recomendação: um `organizer-v2` estático com as pistas novas, e o produto passar a registrar o pacote de
  feedback antes de qualquer aprendizado online.
- **EXP-025 concluído em 2026-10-28 por delegação** ([RESULTS](./experiments/EXP-025/RESULTS.md),
  [ADR-011](./docs/adr/ADR-011-organizer-v2-estatico.md) `ACCEPTED` pelo usuário): `organizer-v2` estático, o v1 congelado
  mais as 4 pistas de referência do EXP-024 aprendidas em lote. Fichamentos fictícios 0,704 → 0,751 (Referências
  do P1 0,00 → 0,55; P4 −1,5 ponto); EXP-023 idêntico ao v1; estudos reais (N = 4) 0,535 = 0,535, as pistas não
  disparam; custo 0,017 ms por página, mas a latência pré-registrada reprova por ruído (até +2,18 ms). Integração no
  Leitorum por feature própria (Spec Kit), com o registro `leitorum-feedback/1`.
  **F05 (adaptador de referência para a feature 091-C):** E1 + E2 + gating sobre o v2, sem `T_user` nem *replay*.
  - no teste do EXP-024, o adaptador sempre ligado dá 0,772 contra 0,751 do v2 (R1 e R3);
  - o P2 perde de 6 a 8 pontos;
  - a regra do produto, com a guarda dos últimos 20, fica em 0,733 no R3, porque a guarda herda o viés da
    sugestão exibida;
  - o usuário escolheu a opção A: o adaptador vai ao produto com a **ativação desligada**, e ligar depende de um
    experimento com os registros reais.
- **Registros reais de feedback (contagem de 2026-10-29, só números):** 1 registro revisado, de 30 necessários para
  o EXP-026 que decide ligar o adaptador ([STATE do EXP-024](./experiments/EXP-024/STATE.md), "Revisão do usuário").
- **EXP-027 concluído com ressalvas em 2026-11-16** ([report](./experiments/EXP-027-analise-50-paginas/report.md);
  diretriz nova do usuário: [modelos próprios](./docs/objetivo-modelos-proprios.md)): 51 páginas reais do caderno
  do usuário, lidas pelo motor do produto; 20 de teste congeladas (`splits/test-manifest.json` v2), referência de
  um professor externo (Gemini) declarada "praticamente perfeita" pelo usuário, medida em nível de página.
  **CER 56 %, WER 90 %**; fórmulas respondem por 12–16 % do erro (H1 refutada); cursiva 50 % contra mista 63 %
  (H2 refutada); palavras a 1–2 letras são 18 % das erradas, dicionário corrige 4 % (H3 refutada); 28 % das
  palavras não aparecem na saída (H4 com apoio parcial). Pendente, por falta das fotos no projeto: quebra por
  origem com caixas, exemplos e baseline Qwen3-VL local (cópia exata em `models/exp-027/`, hashes conferidos).
- **Replanejamento a partir do Roadmap 0.13 (2026-11-16):** quatro etapas entregues em
  [`docs/replanejamento-0.13/`](./docs/replanejamento-0.13/) — prompt de pesquisa, resultado trazido pelo usuário,
  [plano](./docs/replanejamento-0.13/04-plano.md) (aprovado pelo usuário) e
  [roadmaps](./docs/replanejamento-0.13/05-roadmaps.md), ambos em **v2** após a
  [revisão crítica externa](./docs/replanejamento-0.13/07-plano-revisado.md) (0.13 com épico 0 bloqueante de régua
  limpa e `dev-val` → 0.14 leitor ajustado v1 → 0.14.5 consolidação → 0.15 leitor v2, léxico e ordem → 0.16
  fórmulas 2D; roadmap MP paralelo só para leitor e decodificador próprios). Próximo passo: specs da F-DI-13.01
  (ferramenta de caixas e linhas) e do EXP-028A (caixas + 2ª passada nas 20 de teste e 10 de `dev-val`). O
  `ROADMAP-0.13.md` da raiz é change request do usuário.
- **F-DI-13.01 implementada em 2026-11-20** ([spec 002](./specs/002-ferramenta-caixas-linhas/spec.md),
  [`tools/anotar/`](./tools/anotar/README.md)): ferramenta local de caixas e linhas (caixas de 4 cantos criáveis e
  ajustáveis, texto por `line_id` estável, `$…$`, 1ª e 2ª passada revisão/cega, `di-annotation/1` validado com hash
  da foto e do conteúdo). Conferida com páginas fictícias. **Fotos (2026-11-20):** as 20 do teste congelado
  vieram como PNG de até 512 px (originais indisponíveis); por decisão do usuário, registradas com
  `low_resolution` (`register.py`, pela ordem de horário informada) e usadas só para treinar a anotação e medir
  tempo — não como referência nem treino. O registro antigo do EXP-027 não tinha fotos reais (2 entradas
  sintéticas, retiradas). **SC-001 (p14, 512 px): 12,1 min** (caixas 5,2 + 1ª passada 6,9), acima da meta de 10;
  as 20 caixas do motor precisaram de ajuste e 19 de 20 linhas do rascunho foram corrigidas.
- **EXP-028A em andamento (aprovado em 2026-11-20)** ([spec](./experiments/EXP-028A-referencia-v3/spec.md)):
  redesenhado sem as fotos originais — referência v3 linha a linha conferida no caderno (rascunho do Gemini
  alinhado às caixas), piso de ruído humano (2ª passada cega em 5 páginas, ≥ 2 dias depois) e o CER do produto
  refeito com a régua nova; nada sobre detecção. A referência do Gemini não tem quebras (50 linhas contra 389
  caixas do motor). Fase 1 pronta: sorteios (2ª cega `p14 p22 p27 p36 p38`; `dev-val` com 10 páginas, anotação
  pendente até haver imagens) e rascunho em 19 páginas. **Resultado parcial** ([report](./experiments/EXP-028A-referencia-v3/report.md),
  4 páginas, sem 2ª passada por decisão do usuário; p16 excluída por ser uma faixa da página): a referência do
  Gemini difere 8,9 % da do autor e não tem nenhuma quebra de linha; o CER do produto quase não muda (69,8 % ×
  69,3 % nas mesmas páginas) — o diagnóstico do EXP-027 vale, mas treino e decomposição precisam de texto por
  linha. Sem imagens de verdade, EXP-028B e EXP-029 não medem o que o produto lê.
- **Fotos originais perdidas (usuário, 2026-11-20):** seguir com as imagens de 512 px; todo resultado leva a
  marca "512 px". F-DI-13.02 adiada para antes do primeiro treino (EXP-033A), aprovado pelo usuário.
- **EXP-028B concluído em 2026-11-20** ([report](./experiments/EXP-028B-decomposicao-512/report.md), 4 páginas,
  62 linhas, 512 px): o mesmo leitor do produto com as caixas do autor erra **50,9 %**; o produto inteiro, 64,3 %.
  Leitor ≈ 4/5 do erro, detecção 10,9 pontos (5 a 23 por página), ordem 2,5. Só 1 de 62 linhas sai quase certa
  (mediana 45,7 % por linha). Surpresa: em 512 px o produto errou menos que nas fotos originais (69,8 %), cuja
  leitura exportada tem bem menos texto — causa não verificável sem as fotos. Prioridade: o leitor.
- **Roadmap v3 — leitor geral (aprovado em 2026-11-20)** ([doc](./docs/replanejamento-0.13/08-roadmaps-v3-leitor-geral.md)):
  o usuário não quer o leitor ajustado à própria letra; o alvo é um leitor geral, com fotos de amigos (termo de
  consentimento, ids anônimos `w01`…, separação treino/validação/teste **por pessoa**, CER da pior pessoa). Saem
  EXP-033A/B e o léxico do autor; entram F-DI-13.03 (kit de coleta), F-DI-13.04 (transcrição pela pessoa),
  Dados-13.G (≥ 8 pessoas × 8–10 páginas) e EXP-033G.
- **Estratégia de dados v2 (aprovada em 2026-11-20)** ([doc](./docs/replanejamento-0.13/09-estrategia-de-aquisicao-de-dados.md)):
  dados só da internet, custo zero, até **100 GB no D:** (`D:\Leitorum-DI\`); o Leitorum nunca será comercial
  (licenças NC avaliadas uma a uma; "só pesquisa" = `EXPERIMENT_ONLY`); status `APPROVED`, `EXPERIMENT_ONLY`,
  `PENDING_REVIEW` (só metadados, fora do treino, revisão mensal), `REJECTED` (apagado com derivados e
  bloqueado), `BLOCKED`; manifesto por ciclo de treino e retreino quando um item é rejeitado. Ordem: E1
  amostragem das fontes → E2 catálogo mínimo → E3 EXP-031P (quais fontes ajudam) → E4 coletor.
- **EXP-043 concluído em 2026-11-22** (E1; [report](./experiments/EXP-043-amostragem-de-fontes/report.md)):
  ~350 mil linhas transcritas `APPROVED` nas fontes amostradas (Teklia no Hugging Face pela API de linhas +
  8 conjuntos do HTR-United; catálogo com ~1,5 milhão de linhas de manuscrito); ~7 KB por linha no formato com
  perda leve (espaço sobra). Falta o domínio: quase tudo é histórico e em francês/latim/norueguês; português
  manuscrito só o iForal (medieval). Library of Congress bloqueia automação (403, Cloudflare). O leitor do
  produto erra 8,3 % no IAM (contaminado, fora da medida) e 8,7 % no sintético (fácil demais). Próximo: E2
  catálogo mínimo, depois EXP-031P com grupos A (latino moderno, ~216 mil linhas), B (histórico, ~109 mil) e C
  (sintético PT), medido no teste do BRESSAY, do GNHK e nas 4 páginas do autor.
- **F-DI-13.03 catálogo de procedência implementado em 2026-11-22** (E2; [spec 004](./specs/004-catalogo-de-procedencia/spec.md),
  [`tools/catalogo/`](./tools/catalogo/README.md)): SQLite + objetos por SHA-256 em `D:\Leitorum-DI\`; situações,
  revisão por fonte, rejeição que apaga/bloqueia/contamina ciclos, ciclos de treino com lista exata e portão de
  promoção, resumo do conteúdo de treino, tetos. Linha padrão: PNG cinza 64 px (~51 KB/linha na prática). As
  7.709 linhas aprovadas do EXP-043 já estão no catálogo. Dependência nova: Pillow. Próximo: E3 (EXP-031P).
- **EXP-031P concluído em 2026-11-23** (E3; [report](./experiments/EXP-031P-quais-fontes-ajudam/report.md)):
  ajuste do leitor com 8 mil linhas por condição, orçamento do EXP-014, medido no BRESSAY teste (2.000 linhas),
  GNHK teste e 62 linhas do autor (512 px). **Nenhuma fonte aberta ajuda:** sem treino 29,9 %; latino moderno
  28,9 % e 30,3 % (duas sementes); histórico 46,9 %; sintético 38,1 %; moderno + sintético 29,4 %; os três 32,1 %
  (referência BRESSAY treino: 13,6 %). O sintético ensina acentos (76 % → 59–61 %); todo treino piora o GNHK.
  H1 e H4 refutadas, H2 e H3 confirmadas. **E4 suspensa**; a estratégia de dados será revista (domínio pesa mais
  que volume). Catálogo: `timeout` de 600 s, gravação por tempo e ciclos com lista explícita de itens.
- **Estratégia de dados v3 (aprovada em 2026-11-23)** ([doc](./docs/replanejamento-0.13/10-revisao-da-estrategia-de-dados.md)):
  sai a E4 genérica; entra a busca dirigida ao português. Fontes achadas: TraPrInq (6.417 páginas em português,
  séc. XVI–XIX, CC BY 4.0 → `APPROVED`), BFL (315 pessoas copiando a mesma carta, licença conflitante →
  `EXPERIMENT_ONLY`, texto conhecido → alinhamento forçado), BRESSAY segue `EXPERIMENT_ONLY`. Pergunta de licença
  aos autores do BRESSAY e da BFL fica com o usuário (rascunho no Apêndice A). Próximo: spec do EXP-044 (D1
  TraPrInq, D2 BFL, D3 mistura, D4 treino 4× mais longo), mesma régua do EXP-031P.
- **EXP-044 concluído em 2026-11-24** (E3.1; [report](./experiments/EXP-044-portugues-perto-do-dominio/report.md)):
  mesma régua do EXP-031P. **A BFL alinhada (8 mil linhas, `EXPERIMENT_ONLY`) leva o BRESSAY de 29,9 % a 23,0 %**
  (acentos 76 % → 32 %, autor 65,8 % → 53,1 %), mas piora o GNHK de 15,1 % para 20,5 %. TraPrInq 32,8 % (português
  histórico não ajuda); mistura 26,6 %; latino moderno + sintético com 4× os passos 29,4 % (= C4, H4 refutada, latino
  moderno sai). H2 confirmada; H1, H3, H4 refutadas. **E4' não disparada** (regra do GNHK). Catálogo: 9.234 linhas
  TraPrInq (`APPROVED`) e 11.923 BFL de 309 pessoas (alinhamento forçado; linhas com palavra partida descartadas;
  ~2 % de rótulos errados na conferência). Próximo proposto: BFL misturada com inglês e foto para proteger o GNHK;
  licença da BFL depende da resposta dos autores (mensagem com o usuário).
- **EXP-045 concluído em 2026-11-25** (E3.1b; [report](./experiments/EXP-045-bfl-sem-perder-o-ingles/report.md)):
  GNHK de treino no catálogo (`APPROVED`, CC BY 4.0, 5.917 linhas de 515 fotos, nenhuma em comum com o teste).
  **BFL 6 mil + GNHK 2 mil (G1) passa na regra: BRESSAY 23,3 %, GNHK 15,0 %** (= leitor sem treino); metade de
  inglês (G2) 23,9 % / 14,0 %; a lista do D2 com metade da taxa (G3) 22,8 % / 18,3 %, não passa. Autor 58,1 % no
  G1 contra 53,1 % no D2 (H4 refutada), acentos 32 % → 37 %. H1 e H2 confirmadas, H3 e H4 refutadas; sem repetição
  (margens de 3,6 e 2,1 pontos). G1 é a receita de dados do leitor geral, `EXPERIMENT_ONLY` por causa da BFL;
  escalar pede outra fonte de português moderno à mão.
- **EXP-046 concluído em 2026-11-28** (E3.2b; [report](./experiments/EXP-046-busca-portugues-moderno/report.md)):
  busca de manuscrito moderno em português em 12 fontes e seis canais. **Nenhuma substitui a BFL.** FLY (CLUL,
  cartas 1900–1974, 351 públicas) rende ~3.200 linhas, mas CC BY-NC-ND → `PENDING_REVIEW` (pergunta ao CLUL com
  o usuário); LdoD (autógrafos de Pessoa, CC BY-NC → `APPROVED`) ~3.200 linhas, uma pessoa só, com páginas
  datilografadas no meio. Rendimento do alinhamento 40 % e 28 % (BFL 65 %); H1 com ressalva, H2 confirmada, H3
  refutada. PorTEXTO (manuscrito atual de Portugal, CC BY-NC) proposto como régua. CE-DOHS (cartas brasileiras)
  sem resposta do servidor. Catálogo: `ldod-uc` e `fly-clul`, só fontes.
- **EXP-047 concluído em 2026-11-29** (E3.2c; [report](./experiments/EXP-047-ldod-na-receita/report.md)):
  o LdoD rende só 1.165 linhas (8,5 % das detectadas; rascunhos com riscados e palavras partidas; 35 páginas
  datilografadas tiradas pelo CER e 20 a olho, porque o CER não separa sozinho). **O LdoD não entra na receita.**
  L1 (BFL 4.836 + LdoD 1.164 + GNHK 2 mil) passa na regra pela média de duas sementes (BRESSAY 26,1 %, GNHK
  15,2 %), mas fica 2,8 pontos atrás do G1; L2 (só `APPROVED`: LdoD + GNHK) dá BRESSAY 33,7 %, pior que sem
  treino. H1, H2 e H3 refutadas (6 % de rótulos com problema). Ruído entre sementes de 2,0 pontos. Receita segue
  G1, `EXPERIMENT_ONLY`; a decisão de dados volta ao usuário (CLUL/FLY, autores da BFL e do BRESSAY, coleta).
- **EXP-048 concluído em 2026-11-29** (E3.1c; [report](./experiments/EXP-048-g1-taxa-menor/report.md)):
  a lista do G1 com taxa 2,5e-5 (R1), média de duas sementes, é melhor em tudo: BRESSAY 23,2 % (G1: 24,2 %),
  acentos 32,6 % (37,3 %), GNHK 14,5 % (15,2 %), autor 57,9 % (58,4 %). H1, H2 e H4 confirmadas, H3 refutada (o
  autor não volta). R1 também é mais estável entre sementes (0,04 contra 1,8 ponto no BRESSAY). **Receita do
  leitor geral: lista G1, taxa 2,5e-5**, ainda `EXPERIMENT_ONLY` por causa da BFL.
- **EXP-049 concluído em 2026-11-30** (E3.1d; [report](./experiments/EXP-049-treino-longo-taxa-nova/report.md)):
  um treino de 1.568 passos por semente com a receita, com cópias a cada 392 (a do passo 392 repete o R1
  exatamente). **Treinar mais não ajuda:** BRESSAY 23,2 % (392) → 23,3 % (784), 24,2 % (1.176), 23,9 % (1.568),
  média de duas sementes; acentos 32,6 % → 38,4 % no pior caso; GNHK 14,5 % → 14,1 % (H2 confirmada); autor
  parado em ~58 %. H1 e H3 refutadas. A perda de treino cai enquanto a medida piora. **Receita mantida: lista
  G1, taxa 2,5e-5, 392 passos.** O gargalo é a lista; a decisão de dados segue com o usuário.
- **EXP-050 concluído em 2026-12-02** ([report](./experiments/EXP-050-medida-em-512-px/report.md)): sem treino,
  C0 e R1 com as linhas do BRESSAY e do GNHK reduzidas pelo fator que leva a página a 512 e 384 px. **O tamanho
  não explica o autor:** a 512 px o R1 piora 4,4 pontos no BRESSAY (23,2 → 27,5 %; linhas de 18 px) e 2,0 no GNHK
  (linhas de 23 px), contra 34,6 pontos de distância do autor (linhas de 33 px); o autor reduzido a 384 px perde
  4,3. H1–H3 refutadas. A medida do autor segue como medida da letra, com a marca "512 px".
- **EXP-051 concluído em 2026-12-02** ([report](./experiments/EXP-051-erro-por-tipo-de-palavra/report.md)): sem
  treino, o erro do R1 repartido por classe de palavra da referência. **Nenhum tipo de palavra explica o autor:**
  acertar todas as de 1–2 letras tiraria 4,1 pontos, números e símbolos 2,1 (as 4 páginas não têm fórmulas), e a
  mistura do BRESSAY 0,1. Na palavra comum o leitor erra 62,0 % no autor e 26,3 % no BRESSAY (H4 confirmada,
  H1–H3 refutadas). 56 % do erro do autor é omissão (24 % no BRESSAY). Fora das hipóteses: as 20 linhas mais
  densas (p11 e p14, caixas mais altas) têm 60 % do erro; sem elas o autor fica em 44,7 %. Conferir essas caixas
  é um passo possível.
- **EXP-052 concluído em 2026-12-05** ([report](./experiments/EXP-052-recorte-das-linhas-do-autor/report.md)):
  sem treino, as 62 linhas do autor recortadas de três jeitos. **O recorte pesava:** o retângulo reto em volta
  do polígono (A0, o do EXP-031P) pegava 28 % de tinta de fora da linha (44 % nas densas). Com o polígono
  endireitado (A2), o R1 vai de 57,8 % para **51,3 %** e o C0 de 65,8 % para 58,9 %; nas densas, 72,1 % → 61,1 %.
  H1 e H2 confirmadas, H3 refutada (omissões ainda 51 % do erro). **A medida do autor passa a usar o A2**
  (`D:\Leitorum-DI\trabalho\exp-052\A2\autor.json`); os números anteriores valem como "A0". A distância ao
  BRESSAY cai de 34,6 para 28,1 pontos.
- **EXP-053 concluído em 2026-12-05** ([report](./experiments/EXP-053-folga-no-poligono/report.md)): sem
  treino, folga de 15, 30 e 50 % acima e abaixo do polígono antes de endireitar. **A folga não ajuda:** o melhor
  caso (15 %) tira só 0,9 ponto do R1 (51,3 → 50,4 %) e as linhas densas pioram (61,1 → 62,3 %); com 30 e 50 %
  a tinta das vizinhas volta (55,2 e 63,9 %). H1–H3 refutadas. **A medida do autor fica no A2 sem folga.** As
  medições sem treino sobre o autor (tamanho, tipo de palavra, recorte, folga) estão fechadas; o que separa o
  autor do BRESSAY é a letra, e a alavanca é a decisão de dados, com o usuário.
- **EXP-055 encerrado no piloto em 2026-12-05** ([report](./experiments/EXP-055-linhas-geradas-pelo-emuru/report.md);
  e-mails aos autores sem resposta e coleta descartada pelo usuário: a busca de dados é só na internet): o
  gerador de escrita à mão **Emuru** (MIT, treinado só com sintético; cópia exata em `D:\Leitorum-DI\modelos\emuru`)
  desenha frases de Dom Casmurro com estilos do GNHK de treino, para uma receita só `APPROVED`. Piloto de 40
  linhas: memória 3,3 GB e 15,4 s por linha passam (com o laço com cache do `fast.py`, igual ao original e ~10×
  mais rápido), mas **27,5 % saem ilegíveis** para o C0 (limite 20 %): P3 reprovado, sem treino, H1–H3 não
  medidas. Quando para sozinho, o gerador escreve bem (CER mediano 15,0 %); as 7 linhas que não pararam falharam
  todas, e as frases com acento erram mais (62,7 % contra 23,1 %). Próximo proposto: EXP-056 com estilos longos,
  teto pelo texto e nova tentativa.
- **EXP-056 concluído em 2026-12-07** ([report](./experiments/EXP-056-emuru-com-parada/report.md)): o Emuru
  com estilos longos (384–768 px), teto de fatias pelo tamanho da frase e até 2 tentativas a mais. **A parada foi
  corrigida:** piloto com 16,3 % de linhas ilegíveis (era 27,5 %) e 2,3 % sem parada nas 6.000; o efeito dos
  acentos vinha dos estilos curtos. Com a receita R1 (5.120 linhas do Emuru + 2 mil GNHK), média de duas sementes:
  **E1 28,7 % no BRESSAY contra 32,6 % das fontes (F1)**, acentos 67,6 %, GNHK 13,9 %, autor 55,5 %. H1
  confirmada (ganho de 3,9 pontos), H2 refutada (limite 27,0 %; R1 com português real: 23,2 %), H3 refutada.
  **O caminho gerador fecha:** o sintético não substitui o português real; as linhas do Emuru valem mais que
  fontes, se o sintético voltar a ser usado.
- **EXP-054 concluído em 2026-12-08** ([report](./experiments/EXP-054-vlm-local-nas-linhas/report.md)): sem
  treino, o Qwen3-VL-4B local (cópia do EXP-027, só 127.0.0.1) lendo as mesmas linhas que o R1, para saber se
  serve de professor que rotula imagens de manuscrito da internet. **Não serve:** no autor erra 87,6 % contra
  51,3 % do R1 (escreve texto a mais em vez de omitir; sem as 8 respostas disparadas, 43,4 % contra 45,7 %); no
  BRESSAY lê melhor que a receita (19,7 % contra 22,7 %) e no GNHK também (12,7 % contra 13,9 %). Custo 23,7 s
  por linha (limite 15 s) e pico de 4,08 GB. H1 e H3 refutadas, H2 confirmada. A busca do `llama-server` no
  `vlm_lines.py` foi corrigida (o servidor é neto do processo que o sobe).
- **EXP-057 concluído em 2026-12-08** ([report](./experiments/EXP-057-modelo-de-lingua-na-decodificacao/report.md)):
  sem treino, o R1 decodificado com busca em feixe e um **modelo de língua de caracteres próprio** (n-gramas de
  ordem 6, Witten-Bell, Python puro) sobre texto aberto baixado por API: L1 Wikisource (domínio público) e L2
  introduções da Wikipédia (CC BY-SA 4.0), 5 milhões de caracteres cada. α e β escolhidos em 500 linhas do
  BRESSAY validação (vence L2, α 0,5, β 2, na borda da grade). **BRESSAY 23,2 % → 15,4 %** (WER 63 % → 37 %,
  acentos 31 % → 23 %), **autor 51,3 % → 46,5 %**, GNHK 14,6 % → 15,9 %. O feixe sem modelo de língua não muda
  nada. H1 e H2 confirmadas, H3 refutada (+1,26 ponto no inglês): **entra na receita só para português** (R1 +
  feixe 8 + L2). Nas 300 linhas do EXP-054, 14,7 % contra 19,7 % do VLM, a ~0,03 s por linha. Licença do L2
  (CC BY-SA) a analisar antes do produto; L1 fica 0,5 ponto atrás.
- **EXP-058 concluído em 2026-12-09** ([report](./experiments/EXP-058-modelo-de-lingua-bilingue/report.md)):
  sem treino, um segundo modelo de língua, em inglês (5 milhões de caracteres de introduções da Wikipédia em
  inglês, CC BY-SA 4.0), e duas formas de juntar as línguas: **S**, cada linha decodificada com o modelo
  português e com o inglês, ficando a leitura de maior pontuação; **M**, um modelo só com os dois textos. Grade
  maior (β até 5): o melhor segue α 0,5, β 2, agora no meio. **S: BRESSAY 15,4 % (= P), GNHK 14,6 % → 12,3 %,
  autor 46,7 % (P 46,5 %)**; M passa também (15,5 / 12,5 / 47,3 %), mas perde acentos (autor 61 % → 70 %). H1–H3
  confirmadas para os dois; vence S. **Receita única: R1 + feixe 8 + escolha por linha entre L2 e EN, α 0,5,
  β 2** (substitui o "só para português" do EXP-057), a ~0,055 s por linha. A escolha fica com o inglês em
  0,75 % das linhas do BRESSAY, 85,6 % do GNHK e 14,5 % do autor. Licença CC BY-SA a analisar antes do produto.
- **EXP-059 concluído em 2026-12-10** ([report](./experiments/EXP-059-modelo-de-lingua-no-leitor-do-site/report.md)):
  sem treino, o **leitor do site** (PP-OCRv6 small, o ONNX do motor, conferido pelo SHA-256) decodificado com a
  escolha por linha do EXP-058, mas com texto **só em domínio público**: PTPD (as 291 de 614 páginas do L1 com
  predefinição de domínio público, 2,2 M de caracteres) e ENPD (Wikisource em inglês, 495 páginas, 3,8 M).
  Validação em BRESSAY val 500 + GNHK val 500 (nova: linhas do GNHK treino fora da G1; as fotos são todas
  compartilhadas com a G1). α 0,5, β 3 (borda); nenhuma poda passa na tolerância de 0,3 ponto. **BRESSAY 29,3 %
  → 21,1 %, GNHK 15,1 % → 12,5 %, autor 57,3 % → 53,4 %**; 289 MB a mais e 1,64 s por página (limites 300 MB e
  2 s, margem curta). H1–H3 confirmadas: **o Dp vai ao site por uma spec própria do Leitorum** (este experimento
  não mexeu no motor). A Wikipédia (W) fica 1,2 ponto à frente no BRESSAY e 2,6 no autor. O guloso do ONNX lê
  0,6 ponto melhor que o C0 em PyTorch no BRESSAY e 1,6 no autor; os números do site são os do ONNX.
- **Feature 124 do Leitorum implementada em 2026-12-10** ([spec](../specs/124-modelo-de-lingua-no-motor/spec.md),
  aprovada pelo usuário: "Aprovo, no Git"): o Dp do EXP-059 entrou no motor (`leitorum_motor/lm.py`, formato
  `leitorum-lm/1` em `motor/models/`, exportado por `EXP-059/harness/exportar.py`). Paridade com o experimento
  em 3.980 de 3.980 linhas (`paridade.py`); +4,6 s e pico 1.518 MB na página sintética de 29 linhas / pior
  caso; trava de memória do backend 2.304 → 2.560 MB.
- **EXP-060 concluído em 2026-12-10** ([report](./experiments/EXP-060-mais-portugues-em-dominio-publico/report.md)):
  mais 4,9 M de caracteres de português em domínio público (878 páginas novas do Wikisource; PTPD2 com 7,1 M) e
  β até 5, sobre o leitor do site. **O motor fica como está:** o candidato que cabe em 300 MB (D2-k2, poda
  k = 2, α 0,3, β 2) dá BRESSAY 21,3 % (Dp 21,1 %, H1 refutada), GNHK 11,6 % (12,5 %), autor 52,0 % (53,4 %),
  com 192 MB e 1,7 s de carga (Dp: 289 MB, 2,5 s). Sem poda, o texto triplicado rende só 0,47 ponto no BRESSAY
  e passa da memória (368 MB); β 4–5 pioram tudo. O modelo de língua está perto do teto do texto aberto; o
  que separa o site do R1 é o leitor.
- **EXP-061 concluído em 2026-12-11** ([report](./experiments/EXP-061-leitor-approved-com-modelo-de-lingua/report.md)):
  o E1 do EXP-056 (só `APPROVED`: Emuru + GNHK) exportado para ONNX (diferença 8e-6) e lido como o site, com o
  modelo de língua do motor (α 0,3, β 2, na borda). **O motor fica como está:** E1d dá BRESSAY 20,6 % contra
  21,1 % do Dp (−0,49; a regra pedia −1,0; nenhuma semente passa sozinha), GNHK 11,5 % (12,5 %), autor 51,2 %
  (53,4 %). Os ganhos do Emuru e do modelo de língua se sobrepõem (1,2 ponto no guloso, 0,5 com o feixe). Com
  dados abertos e licença limpa, o site está perto do teto; falta manuscrito em português com licença.
- **EXP-062 concluído em 2026-12-11** ([report](./experiments/EXP-062-descoberta-de-manuscrito-moderno/report.md)):
  frente de coleta web, benchmark 1 de 3. Validações congeladas em `splits/validacao-v1.json` (BRESSAY val 500 +
  GNHK val 500, ids e SHA-256; teste em `tests/splits/`). Levantamento de manuscrito em português de 1900 em
  diante com licença no item (Internet Archive, Commons, Zenodo, BBM, CE-DOHS) e triagem de 60 páginas com o
  motor. **Coleta na internet encerrada:** limite de baixo de 208 linhas úteis (portão 6.000) e 39 pessoas
  (50); o IA é quase todo impresso (27 de 30 páginas) e o Commons pequeno (250 arquivos). A regra de impresso
  por linha não separava (38 %); passou a ser por página (mediana ≥ 0,9838). O EXP-063 (rotulador) fica só com
  LdoD, TraPrInq e eventuais respostas de licença.
- **Licenças da BFL e do BRESSAY autorizadas pelos autores em 2026-12-12**
  ([mensagens e respostas](./docs/replanejamento-0.13/mensagens-de-licenca.md)): os dois grupos responderam sim
  ao uso pedido pelo usuário (treinar o leitor e distribuir o modelo de graça no Leitorum, sem fins comerciais,
  sem redistribuir imagens e transcrições, com citação na documentação e na tela "Sobre"). No catálogo,
  `ufpr-bfl` (11.923 linhas) e `upe-bressay` (fonte nova, ainda sem itens) passaram a `APPROVED`, com os
  e-mails como evidência em `D:\Leitorum-DI\evidencias\licencas\` (fora do Git). A receita R1 (BFL + GNHK) e o
  treino do BRESSAY podem ir a um modelo do produto; o teste e a validação congelados continuam fora de
  qualquer treino. **Compromisso:** o grupo do BRESSAY pediu para saber quando o aplicativo e os pesos saírem,
  com as taxas obtidas no BRESSAY. FLY (CLUL) segue sem resposta.
- **EXP-063 concluído em 2026-12-13** ([report](./experiments/EXP-063-pre-rotulagem-e-rotulador/report.md)):
  pré-rotulagem local e protótipo do rotulador (`tools/rotular/`: página em 127.0.0.1, `Enter` aprova, fila pela
  confiança, aprovação vira item do catálogo com a licença da origem). Ritmo pelo modelo de tempo (KLM) na 1ª
  metade da fila do LdoD: P0 (site, guloso) 152, **P1 (site + modelo de língua) 186**, P2 (E1) 182 linhas por
  hora, contra o portão de 300: **H1 refutada**, o rotulador fica no protótipo. O modelo de língua ajuda (H2
  confirmada: +22 % no LdoD, +35 % no BRESSAY val); H3 (sessão do usuário) não medida. O custo vem dos trechos
  errados, sobretudo acentos (98,5 % de erro no LdoD); no inglês a revisão já passaria (GNHK val 529 por hora).
  Com um leitor de português melhor, o mesmo harness mede o ritmo de novo.
- **EXP-064 concluído em 2026-12-14** ([report](./experiments/EXP-064-leitor-do-produto-com-bfl-e-bressay/report.md)):
  o R1 treinado de novo em ciclos `produto` (R1p, pesos idênticos ao R1) e o **B1** (G1 + 8 mil linhas do BRESSAY
  treino, cota igual pelas 647 pessoas, 784 passos), duas sementes, lidos como o site e com o modelo de língua do
  motor (α 0,3, β 2). BRESSAY treino no catálogo (`upe-bressay`, 19.565 linhas, nenhum choque com os
  congelados); portão de promoção passa nos quatro ciclos (run-0026 a run-0029). **B1d: BRESSAY 21,1 % → 9,2 %,
  autor 53,4 % → 38,7 %, LdoD 38,5 % → 31,5 %, GNHK 12,5 % → 12,3 %**; R1pd 16,1 / 11,5 / 47,1 / 32,2 %. H1–H4
  confirmadas (a semente 1234 passa no GNHK por 0,04 ponto). **Candidato ao site: B1, semente 1234,** por uma
  feature do Leitorum (citações da BFL e do BRESSAY no "Sobre"; avisar o grupo do BRESSAY depois).
- **EXP-065 concluído em 2026-12-14** ([report](./experiments/EXP-065-onde-erra-o-b1-e-texto-do-bressay/report.md)):
  passo A1 do roadmap dos 5 %, sem treino. Desenvolvimento = validação oficial do BRESSAY menos a val 500 (4.109
  linhas, 154 páginas). O texto do BRESSAY treino (19.456 linhas depois da contaminação) no modelo de língua do
  português (K2 = PTPD + 3× BRESSAY, k 2, α 0,5, β 2): **BRESSAY 9,15 % → 6,94 %** (H1), mas GNHK +0,97, autor
  +1,17 e LdoD +0,70 pontos: **H2 refutada, o modelo de língua fica o PTPD.** H3 e H4 confirmadas (184 MB,
  1,23 s por página). Erro do B1 com D* no desenvolvimento: 10,1 %, dois terços trocas de letra; tetos por classe
  pequenos (pontuação 1,1 ponto); linhas perdidas 15 % do erro; 10 % piores páginas 31 %; nada fora do alfabeto.
  O erro que resta é do leitor: o A2 (EXP-066) segue; um α por língua fica como variante barata para medir junto.
- **EXP-066 concluído em 2026-12-27** ([report](./experiments/EXP-066-leitor-com-todos-os-dados-aprovados/report.md)):
  passo A2 do roadmap dos 5 %. **B2** = todos os dados aprovados (BFL 11.923 + BRESSAY treino 19.565 + GNHK 4.498 =
  35.986 linhas), 2 passadas (a 3ª não rende), duas sementes, ciclos `produto` run-0030 e run-0031, com o modelo de
  língua do motor (α 0,3, β 2). **B2d: BRESSAY 9,2 % → 7,2 %, GNHK 12,3 % → 11,7 %, autor 38,7 % → 36,4 %, LdoD
  31,5 % → 29,7 %.** H1–H3 confirmadas: **candidato ao site: B2, semente 1234.** A variante L (texto do BRESSAY só
  nas linhas em português) dá BRESSAY 5,6 %, mas piora autor (+1,1) e LdoD (+0,9): H4 refutada, o texto do BRESSAY
  sai do modelo de língua. **Portão A (5 %) não atingido,** faltam 2,2 pontos e os dados aprovados acabaram. O
  próximo da trilha A é o A3; o EXP-067 (ritmo do rotulador com o B2) não treina.
- **Feature 140 do Leitorum implementada em 2026-12-27** ([spec](../specs/140-leitor-novo-no-motor/spec.md), aprovada pelo
  usuário): o B2 (semente 1234, passada 2) entra no motor com α 0,3, β 2 e limiar de confiança 0,80. O ONNX fica fora do
  Git; sem ele, o motor usa o leitor antigo. Os pesos não são distribuídos e os autores só são avisados depois dos 5 %.
- **Tarefa Atual (histórico)**: o caminho para o português está medido de ponta a ponta; falta manuscrito em português **com licença para produto** para repetir o ajuste. Pedido recomendado: mínimo ~50 páginas, alvo ~150 (EXP-018), **fotos de caderno com celular** transcritas linha a linha (EXP-021: digitalizações degradadas artificialmente não substituem fotos). Próximo passo: com essas fotos, repetir o ajuste e validar o pipeline em caderno; sem elas, o trabalho de leitura está bloqueado em dados.
  - **Dados do EXP-007:** GNHK em `dataset/raw/exp-007/gnhk/` e imagens de trabalho em `dataset/processed/exp-007/`, fora do Git. Nenhuma imagem, recorte ou transcrição desses datasets vai para o Git, para relatórios ou para o chat.
  - **Congelados:** `docs/schemas/ldf-1.0.schema.json` e os diretórios `experiments/EXP-001` a `EXP-003` não podem ser alterados (`tests/ldf/test_frozen.py` confere). Saídas novas usam `leitorum_di.contracts.ldf.build_document`. Ao rodar algo nos ambientes dos EXP-001/002, use `uv run --frozen --project …` (sem `--frozen` o `uv` reescreve o `uv.lock` do ambiente).
  - **Regra de workflow (usuário, 2026-09-30):** todo experimento segue o ciclo Spec Kit adaptado — Specify → Plan → Tasks — e a especificação/plano é apresentada **antes** de qualquer código de avaliação, script de inferência ou download de pesos.
  - **Ritmo fatiado (usuário, 2026-09-30):** nos próximos experimentos e features, produza **um artefato por vez** e aguarde a revisão antes do seguinte (Specify → aprovação → Plan → aprovação → Tasks → aprovação). Na execução, desde 2026-10-07 **não é preciso parar a cada checkpoint**: siga pelas fases com o próprio julgamento e pare só no aceite final ou em bloqueio real (licença em aberto, disco acima do teto, RAM insuficiente, decisão do usuário).
  - Commits: `EXP-0NN(document-inteligence) …`, `F-DI-NN.NN(document-inteligence) …` ou `docs(document-inteligence) …`, sem micro-commits; o hook `.githooks/commit-msg` confere. Regra completa no [AGENTS.md do Leitorum](../AGENTS.md) §6 ([ADR-004](../docs/adr/ADR-004-padrao-de-commits-e-historico-padronizado.md)). O padrão antigo `FNN(document-inteligence) [EXP-0NN] …` (2026-09-30) foi convertido no histórico em 2026-12-11.
  - **Sem coautoria de IA (usuário, 2026-12-11):** commits e PRs não levam `Co-Authored-By` de assistentes de IA nem a linha "Generated with …". O histórico foi limpo em 2026-12-11 ([ADR-003 do Leitorum](../docs/adr/ADR-003-reescrita-do-historico-sem-coautoria.md)).
  - Exceções de licença em vigor (só uso experimental local, nunca produto): pesos do TrOCR small e dataset BRESSAY, ambos `LICENSE STATUS: NEEDS VALIDATION`. A exceção do BRESSAY foi estendida ao EXP-007 em 2026-10-12 e ao EXP-008 e seguintes (por delegação do usuário) em 2026-10-13. Conteúdo do BRESSAY nunca vai para o Git. Desde 2026-12-12 o BRESSAY não depende mais da exceção: os autores autorizaram o uso no Leitorum (`APPROVED` no catálogo); a regra de não versionar o conteúdo continua.
  - **Armazenamento local (usuário, 2026-10-02):** ambientes, pesos e datasets de experimentos podem ocupar no
    máximo **20 GB** em `document-intelligence/` (unidade C:). Antes de ultrapassar, **pergunte ao usuário**; o plano é
    passar a armazenar no HD (unidade D:, ~880 GB livres). Meça o uso antes de cada download grande. Uso em
    2026-10-07: 8,2 GB.
  - Normalização do WER (pontuação de borda removida; acentos e caixa preservados) foi **aprovada** e deve ser mantida.

---

## 4. Princípios Técnicos Imediatos

1. **Local-first**: Proibido o uso de APIs externas proprietárias ou pagas (nem por imagem, caractere ou token).
2. **Sem modelos prematuros**: Nenhuma biblioteca pesada de OCR/HTR (ex.: Tesseract, EasyOCR, TrOCR, PaddleOCR, Surya, Florence-2) deve ser adicionada a `pyproject.toml` sem experimento prévio documentado.
3. **LDF como Contrato**: A interface com o Leitorum ocorre estritamente através do Leitorum Document Format (consulte [`docs/ldf.md`](./docs/ldf.md)).
4. **Human-in-the-loop**: Antecipe correções humanas como RFC 6902 JSON Patch.
