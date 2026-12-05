# EXP-055 — Linhas em português geradas pelo Emuru

* **Criado em:** 2026-12-05
* **Status:** `DONE` (aprovado pelo usuário em 2026-12-05: "Aprovo, executar", com os downloads da §6;
  encerrado no piloto em 2026-12-05, portão P3 reprovado, [report](./report.md))
* **Origem:** busca de fontes de 2026-12-05. Os caminhos de dados que dependem de terceiros se esgotaram:
  e-mails sem resposta, coleta descartada. O usuário quer um **modelo próprio**, e o Emuru gera dados sem
  problema de licença.
* **Depende de:** EXP-031P (sintético por fontes, régua de medida), EXP-045/048 (receita R1 e as 2 mil linhas do
  GNHK de treino), EXP-052 (recorte A2 do autor) · **Decide:** se linhas geradas por um modelo de escrita à mão
  substituem o português real na receita, com licença `APPROVED`

---

## 1. Pergunta

O leitor geral só melhora em português com a BFL (receita R1: BRESSAY 29,9 % → 23,2 %, acentos 76 % → 32,6 %).
A BFL é `EXPERIMENT_ONLY`, e nenhuma fonte `APPROVED` de português moderno à mão existe (EXP-046, EXP-047; L2,
só `APPROVED`, deu 33,7 %, pior que sem treino).

O sintético por fontes do EXP-031P ensinou acentos (76 % → 59–61 %), mas piorou o erro geral (38,1 %). As fontes
manuscritas são poucas e regulares demais.

O **Emuru** (aimagelab, CVPR 2025) desenha uma linha manuscrita a partir de um texto qualquer, imitando o estilo
de uma linha de exemplo. Ele foi treinado só com dados sintéticos (font-square-v2), com código e pesos MIT.

**Linhas em português desenhadas pelo Emuru, com estilos de pessoas reais, ensinam o leitor melhor que as
fontes, a ponto de uma receita só `APPROVED` chegar perto da R1?**

## 2. Papel do Emuru

* O Emuru é **fábrica de dados**, nunca componente do produto, como na regra de
  [modelos próprios](../../docs/objetivo-modelos-proprios.md). O leitor treinado continua sendo o nosso.
* Cópia exata guardada: revisão do Hugging Face fixada e SHA-256 de cada arquivo num `MODEL.json`.
* O código dele exige `trust_remote_code`. Os dois arquivos de código são lidos e conferidos antes do primeiro
  uso, e o modelo só é carregado da cópia local, com os hashes conferidos e sem acesso à rede.

**Licença das linhas geradas (proposta):** `APPROVED`.
* Pesos e código do Emuru: MIT.
* Texto: Dom Casmurro (1899), domínio público, o mesmo corpus do EXP-031P.
* Estilos: linhas do GNHK de treino, CC BY 4.0, `APPROVED` no catálogo, com atribuição.

## 3. Condições

Mesma receita da R1: 392 passos × 16, taxa 2,5e-5, margem 640, semente 1234. Muda só a lista. As mesmas 2 mil
linhas do GNHK de treino da lista R1 entram nas duas condições.

| Condição | Lista | Licença |
| :--- | :--- | :--- |
| **E1** | N linhas do Emuru + 2 mil GNHK | `APPROVED` |
| **F1** | as mesmas N frases, desenhadas com as fontes OFL do EXP-031P + 2 mil GNHK | `APPROVED` |

* **Frases:** sorteadas (semente `exp-055`) do corpus do EXP-031P, de 3 a 10 palavras, só com caracteres que o
  leitor conhece.
* **Estilos do E1:** uma linha do GNHK de treino por foto (até ~515 estilos), com altura de 64 px e no máximo
  768 px de largura. Cada frase recebe um estilo sorteado.
* **A mesma degradação nas duas condições:** inclinação, cisalhamento, ondulação, pauta, ruído, desfoque, perda
  de resolução e JPEG, como no `synth.py` do EXP-031P. Os parâmetros são sorteados pela semente da frase. A
  frase *i* do E1 e a do F1 recebem a mesma degradação; muda só o traço.
* **Falha do gerador:** linha do Emuru que o leitor sem treino (C0) lê com CER > 80 %, antes da degradação, é
  tirada (gerador que não parou ou desenhou outra coisa). A taxa é registrada. O F1 não é filtrado.
* **N:** 6.000 se a projeção do piloto (§4) couber em 30 h de CPU; senão 3.000; senão o experimento para.

**Medida:** a régua do EXP-031P (2.000 linhas de teste do BRESSAY, CER, WER e acentos; GNHK teste) e as 62
linhas do autor no recorte A2.

**Referências:**

| Condição | BRESSAY | Acentos | GNHK | Autor (A2) |
| :--- | ---: | ---: | ---: | ---: |
| C0 (sem treino) | 29,9 % | 76 % | 15,1 % | 58,9 % |
| R1 (BFL + GNHK, `EXPERIMENT_ONLY`) | 23,2 % | 32,6 % | 14,5 % | 51,3 % |

## 4. Piloto (antes de gerar as N linhas)

O Emuru foi feito para GPU; nada se sabe dele em CPU. São geradas 40 linhas do E1, sem degradação.

| # | Portão | Critério |
| :--- | :--- | :--- |
| **P1** | cabe na máquina | pico de memória do processo ≤ 5 GB |
| **P2** | tempo | mediana × N ≤ 30 h (decide N = 6.000 ou 3.000; acima disso, para) |
| **P3** | escreve o texto pedido | CER do C0 nas 40 linhas ≤ 50 %, e taxa de falha (CER > 80 %) ≤ 20 % |

Se um portão falhar, o experimento termina no piloto com os números e o motivo, sem treino.

## 5. Hipóteses

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o traço do Emuru ensina mais que as fontes | BRESSAY do E1 ≤ BRESSAY do F1 − 2,0 pontos |
| **H2** | uma receita só `APPROVED` ajuda de verdade | BRESSAY do E1 ≤ 27,0 % **e** GNHK do E1 ≤ 15,1 % |
| **H3** | os acentos aprendidos se mantêm | acentos do E1 ≤ 50 % |

* O autor só descreve: o leitor geral não é ajustado à letra dele.
* **Semente:** se alguma decisão ficar a menos de 1,0 ponto do limite, E1 e F1 são repetidos com a semente 4321
  e vale a média.

**Regra de decisão:**
* **H1 e H2 confirmadas:** as linhas do Emuru viram a primeira fonte `APPROVED` de português manuscrito. O
  próximo passo é escalar: mais linhas, mais estilos e a mistura com a lista R1.
* **H2 confirmada e H1 refutada:** o sintético ajuda nesta receita, mas o Emuru não paga o custo; vale ampliar
  o sintético por fontes.
* **H2 refutada:** sintético não substitui português real nesta receita; o caminho gerador fecha, salvo falha
  visível do gerador registrada no relatório.
* **H3 só descreve** o que acontece com os acentos.

## 6. Downloads (pedem a permissão do usuário)

| O quê | Fonte | Tamanho |
| :--- | :--- | ---: |
| `blowing-up-groundhogs/emuru` (`model.safetensors` + 4 arquivos de código e configuração) | Hugging Face | 2,88 GB |
| `blowing-up-groundhogs/emuru_vae` | Hugging Face | ~0,06 GB |
| tokenizador `google/byt5-small` e o `config.json` do `google-t5/t5-large` (sem pesos) | Hugging Face | < 0,01 GB |
| pacotes Python fixados (torch 2.7.1 CPU, transformers 4.54.0, diffusers 0.34.0 e dependências) | PyPI | ~0,5 GB (≈ 1,5 GB instalados) |

Tudo vai para o D: (`D:\Leitorum-DI\envs\emuru` e `D:\Leitorum-DI\modelos\emuru`), fora do teto de 20 GB do C:.
Com as linhas geradas e os dois modelos treinados, o total fica abaixo de 6 GB.

## 7. Regras

* Nenhuma imagem, recorte ou transcrição do BRESSAY, do GNHK, do autor ou das linhas geradas vai para o Git,
  para relatórios ou para o chat. Só números.
* A letra do autor nunca é usada como estilo.
* **Memória:**
  * o gerador espera ≥ 2 GB livres por linha;
  * cada treino espera memória livre como no EXP-048;
  * tudo é retomável (cache por linha);
  * o gerador roda um processo por vez e é encerrado no fim.
* Os treinos abrem ciclos `experimento` no catálogo com as linhas do GNHK. As linhas geradas ficam fora do
  catálogo, descritas nas notas do ciclo (modelo, revisão, sementes), como o sintético do EXP-031P.
