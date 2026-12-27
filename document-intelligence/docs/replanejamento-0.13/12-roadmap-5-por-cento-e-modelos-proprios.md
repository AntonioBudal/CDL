# Roadmap: 5 % no BRESSAY, dados de longo prazo e modelos próprios

* **Data:** 2026-12-14
* **Status:** `APROVADO` pelo usuário em 2026-12-14, junto com a spec do EXP-065
* **Origem:** a diretriz do usuário em 2026-12-14, depois do EXP-064:
  * melhorar mais antes de avisar os autores da BFL e do BRESSAY. A meta é **5 % de CER no BRESSAY** com o
    leitor rápido;
  * no longo prazo, um modelo mais robusto, com o rotulador e coleta na web;
  * substituir aos poucos tudo que é de terceiros, **menos as fontes de dados**;
  * a substituição do `llama` (o servidor que rodou o Qwen3-VL) fica para depois.
* **Continua:** o [roadmap v3](./08-roadmaps-v3-leitor-geral.md) (leitor geral, separação por pessoa) e o
  roadmap MP do [v2](./05-roadmaps.md) (modelos próprios), que este documento atualiza.

## 1. Onde estamos

* **Melhor leitor medido:** o B1 do EXP-064 (PP-OCRv6 small ajustado com BFL, GNHK e 8 mil linhas do BRESSAY,
  ciclo `produto`), com o modelo de língua do motor (α 0,3, β 2).
  * BRESSAY: 9,2 % de CER;
  * GNHK: 12,3 %;
  * autor: 38,7 % (A2, 512 px);
  * LdoD: 31,5 %.
* **O site hoje (feature 124):** BRESSAY 21,1 %, GNHK 12,5 %, autor 53,4 %.
* **O que já é nosso:**
  * os pesos ajustados (B1, R1p);
  * os modelos de língua de caracteres (PTPD e ENPD, Python puro);
  * o organizador (`organizer-v2`);
  * o catálogo, o rotulador (protótipo) e as ferramentas de anotação.
* **O que é de terceiros:**
  * a arquitetura e o pré-treino do leitor (PP-OCRv6 small, Apache-2.0);
  * o detector de linhas (PP-OCRv6 pelo `rapidocr`);
  * o Qwen3-VL e o `llama-server`, só como referência e professor, fora do produto.

## 2. As três trilhas

As trilhas disputam a mesma CPU (i5, 7,9 GB). **Um treino por vez:** a ordem abaixo é a ordem de uso da CPU.
Medidas sem treino (decodificar, analisar, medir o rotulador) podem rodar no meio.

### Trilha A — 5 % no BRESSAY com o leitor rápido

**Portão A:** BRESSAY teste (2.000 linhas) **≤ 5,0 %** na média de duas sementes, com:
* GNHK ≤ o site;
* autor ≤ B1d + 0,5;
* LdoD ≤ B1d + 0,5.

O leitor não pode virar "leitor de redação do ENEM": o alvo continua sendo um leitor geral.

* **Escolhas só na validação.** α, β, cópia e receita saem da BRESSAY val 500. O teste é lido uma vez por
  experimento.
* **Quando passar:** avisar os autores, com o rascunho do e-mail feito aqui e enviado pelo usuário. Os números
  vão para a documentação e para a tela "Sobre".

| Passo | O quê | Custo | Depende de |
| :--- | :--- | :--- | :--- |
| **A1 — EXP-065** ✅ | onde o B1 erra (desenvolvimento do BRESSAY, sem treino) e o texto do BRESSAY treino no modelo de língua, com a grade do α estendida para baixo | ~4 h de decodificação, sem treino | — |
| **A2 — EXP-066** ✅ | o B1 com **todas** as 19.565 linhas do BRESSAY treino, de 1 a 3 passadas, com cópias por passada, escolha na validação; a parte do GNHK mantida para proteger o inglês | 25–50 h de CPU por semente | A1 (diz se vale) |
| **A3** | conforme o que o A1 e o A2 mostraram: aumento de dados (com a taxa caindo no fim), altura da linha, margem, ou um leitor maior (PP-OCRv6 medium) | a definir | A1, A2 |

**Resultado do A2 (2026-12-27):** o B2, com todos os dados aprovados e 2 passadas, dá BRESSAY 7,2 %, GNHK 11,7 %,
autor 36,4 % e LdoD 29,7 % ([report](../../experiments/EXP-066-leitor-com-todos-os-dados-aprovados/report.md)). É o
melhor leitor medido e o novo candidato ao site. O portão A não passa: faltam 2,2 pontos, e a 3ª passada não rende.

### Trilha B — dados de longo prazo: rotulador e coleta na web

**Portão B:** o rotulador rende **≥ 300 linhas por hora** (o portão do EXP-063) com o melhor leitor do momento.

| Passo | O quê | Custo | Depende de |
| :--- | :--- | :--- | :--- |
| **B1 — EXP-067** | o ritmo do rotulador medido de novo, com o harness do EXP-063 e o melhor leitor da trilha A (o EXP-063 deu ~186 por hora com o site; o custo vinha dos acentos, e o B1 erra muito menos) | ~2 h, sem treino | A1 |
| **B2** | se passar: o rotulador vira ferramenta (F-DI própria), e o LdoD e o TraPrInq viram linhas rotuladas no catálogo, com a licença da origem | horas do usuário | B1 |
| **B3** | o coletor contínuo: fontes com licença no item, revisão mensal (`PENDING_REVIEW`), outras línguas além do português (leitor geral), a fila do rotulador no fim | a definir | B2 |

**Pontos para ter claro:**
* O EXP-062 achou pouco manuscrito moderno em português com licença: um limite de baixo de 208 linhas úteis.
  A coleta na web é para o longo prazo e não deve ser a alavanca da meta de 5 %.
* Nada de contornar paywall, CAPTCHA, login ou limite de taxa. Custo zero e teto de 100 GB no D:.

### Trilha C — modelos próprios (substituir o que é de terceiros, menos as fontes)

Critério de troca, o mesmo do M5 do roadmap MP: o modelo próprio entra quando, no teste congelado, o CER dele
fica ≤ o do ajustado + 0,5 ponto e nada piora na deriva.

| Passo | O quê | Custo | Depende de |
| :--- | :--- | :--- | :--- |
| **C1 — EXP-068 (MP-2)** | **leitor próprio do zero:** CRNN/CTC compacto (3–6 M parâmetros) em PyTorch puro, no repositório; alfabeto de ~150 caracteres (o do PP-OCR tem 18.710 colunas); dados `APPROVED`: BRESSAY treino, BFL, GNHK treino, Emuru (EXP-056) | 80–150 h de CPU, retomável, em vários dias | A2 (a CPU) |
| **C2** | o B1 (ou o melhor ajustado) como professor: rotula linhas sem transcrição para o pré-treino do leitor próprio (a diretriz permite modelo aberto como professor) | horas de decodificação | C1 |
| **C3** | **detector próprio do zero** (rede de segmentação pequena), com as caixas de linha do BRESSAY e do GNHK; régua: o F1 de linhas do EXP-008 (0,812 no GNHK, 0,982 no BRESSAY) | 30–80 h de CPU | C1 |
| **C4** | o que hoje o Qwen3-VL e o `llama` fariam (ler página inteira, professor). Um modelo de visão e linguagem do zero **não cabe** nesta máquina (bilhões de parâmetros). A rota é cobrir cada função com um modelo pequeno e específico; boa parte já está coberta (leitor, modelo de língua, organizador) | — | depois de C1–C3 |

**Expectativa honesta para o C1:** no começo, o leitor próprio deve ler pior que o B1, sobretudo no GNHK e no
autor, porque o PP-OCR foi pré-treinado com milhões de linhas. No BRESSAY, que tem treino do mesmo tipo, pode
chegar perto. Se ficar a mais de 0,5 ponto, os passos seguintes são mais dados (trilha B), o professor (C2) e o
sintético, nessa ordem.

## 3. Ordem

```
A1 (EXP-065) → A2 (EXP-066) → A3 se preciso ─┐
     └→ B1 (EXP-067, sem treino) → B2 → B3    ├→ C1 (EXP-068) → C2 → C3 → C4
                                               ┘
```

* A1 e B1 não treinam e podem andar juntos.
* A2 e C1 são as duas grandes ocupações da CPU: A2 antes, porque leva à meta de 5 %.
* **Site:** a troca do leitor do motor (feature do Leitorum) não depende do portão A; é decisão do usuário
  quando quiser o melhor leitor do momento no site. **Os autores só são avisados depois do portão A.**

## 4. Regras que continuam

* Treino só pelo catálogo, em ciclos `produto` quando o modelo puder ir ao site.
* Congelados intocados: BRESSAY teste 2.000, GNHK 1.918, autor 62, `splits/validacao-v1.json`. O resto da
  validação oficial do BRESSAY pode servir de desenvolvimento, nunca de treino.
* Nenhuma imagem, recorte ou transcrição vai para o Git, para relatórios ou para o chat.
* Teto de 20 GB no C: e 100 GB no D:; espera de ≥ 1,5 GB de RAM livre; treinos retomáveis.
* Cada passo é um experimento com spec, plano e tarefas aprovados juntos.
