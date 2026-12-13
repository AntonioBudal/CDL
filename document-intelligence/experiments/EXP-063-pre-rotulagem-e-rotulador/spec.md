# EXP-063 — Pré-rotulagem local e protótipo mínimo do rotulador

* **Criado em:** 2026-12-13
* **Status:** `DONE` em 2026-12-13 ([relatório](./report.md)); aprovado pelo usuário em 2026-12-13 ("Approve").
  Sem download.
* **Frente:** coleta web + rotulador próprio, benchmark 2 de 3 (EXP-062 descoberta → **EXP-063** → EXP-064
  piloto).
* **Origem:**
  * O EXP-062 encerrou a coleta na internet: não há manuscrito moderno em português com licença no item em
    volume (208 linhas no limite de baixo).
  * Pela regra dele, o EXP-063 segue só com bases já `APPROVED` (LdoD, TraPrInq) e eventuais respostas de
    licença (BFL, BRESSAY, FLY).
  * Desde 2026-12-10, a letra do usuário pode ser usada (sem perder o foco geral): fotos novas do caderno,
    transcritas pelo próprio usuário, são a fonte de português moderno que não depende de ninguém.
* **Decide:** se rotular com pré-rótulo local e revisão no teclado rende o bastante para valer um lote piloto
  (EXP-064). O rotulador só tem uso se render; se não render, ele não é construído além do protótipo.

---

## 1. Pergunta

**Com o melhor pré-rotulador local que temos, quantas linhas limpas por hora uma pessoa consegue revisar, e esse
ritmo passa de 300 linhas por hora?**

## 2. Pré-rotuladores

Todos locais, sem download, sobre os mesmos recortes de linha:

| Id | Leitor | Decodificação | Licença do modelo |
| :--- | :--- | :--- | :--- |
| **P0** | leitor do site (PP-OCRv6 small, o ONNX do motor) | guloso | Apache-2.0 |
| **P1** | leitor do site | modelo de língua do motor (Dp: PTPD + ENPD, escolha por linha) | Apache-2.0 + texto em domínio público |
| **P2** | E1 do EXP-056 (só `APPROVED`: Emuru + GNHK), ONNX do EXP-061 | o mesmo modelo de língua (E1d) | `APPROVED` |

**Fora: VLM de ~1B** (desvio do briefing). O EXP-054 mediu o Qwen3-VL-4B: no autor, 87,6 % contra 51,3 % do R1;
23,7 s por linha. Um modelo menor tende a ler pior, e o caminho "professor VLM" está fechado desde então. O R1
(BFL, `EXPERIMENT_ONLY`) também fica fora, porque o rótulo sairia de um modelo que não pode ir a produto.

## 3. Conjuntos de medida

Todos com transcrição conhecida, que faz o papel da revisão perfeita:

| Conjunto | Linhas | Língua | Para quê |
| :--- | ---: | :--- | :--- |
| LdoD (`ldod-uc` no catálogo, `APPROVED`) | 1.165 | português, um autor, rascunhos | a fonte real do rotulador |
| TraPrInq (`zenodo-traprinq`, `APPROVED`) | 500 sorteadas (semente `exp-063`) | português histórico | a outra fonte `APPROVED` |
| BRESSAY val 500 | 500 | português moderno | régua congelada (`splits/validacao-v1.json`) |
| GNHK val 500 | 500 | inglês | régua congelada |

Os testes congelados (BRESSAY 2.000, GNHK 1.918, autor 62) não são tocados.

## 4. Modelo do tempo de revisão

O tempo de cada linha é estimado por um modelo de teclado (KLM, Card, Moran e Newell), registrado aqui antes de
medir. Para cada linha, compara-se o pré-rótulo com a transcrição:

| Caso | Tempo |
| :--- | :--- |
| ver o recorte e o rascunho | M = 1,35 s + 0,05 s por caractere da referência |
| rascunho certo | `Enter`: 0,28 s |
| rascunho com erro (CER ≤ 50 %) | por trecho errado contíguo: apontar 1,1 s + decidir 1,35 s + 0,28 s por caractere digitado; depois `Enter` |
| rascunho ruim (CER > 50 %) | redigitar a linha: 1,35 s + 0,28 s por caractere; depois `Enter` |

* **Linha limpa** é a linha com a transcrição certa no fim. O modelo supõe que a pessoa acha todos os erros; o
  ritmo real fica abaixo, e a H3 mede quanto.
* **Fila por incerteza:** as linhas são ordenadas pela confiança do leitor, da maior para a menor. O ritmo é
  medido na fila inteira e na primeira metade.

## 5. Protótipo do rotulador

O menor que serve para medir, reaproveitando a ferramenta de anotação (F-DI-13.01) e o catálogo:
* página local (`127.0.0.1`), uma linha por vez: o recorte de 64 px e o rascunho num campo de texto;
* `Enter` aprova o texto do campo, que pode ter sido corrigido antes; `Delete` descarta a linha e marca um erro
  do detector;
* a fila vem ordenada pela incerteza; o tempo de cada linha é gravado (só números);
* o rótulo aprovado entra no catálogo como item de linha novo, com origem `rotulador`, o pré-rotulador usado e o
  item de origem; a licença é herdada da fonte.

Ele não é feature do Leitorum. Os testes usam só dados fictícios.

## 6. Hipóteses e portão

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o melhor pré-rotulador rende ≥ 300 linhas limpas por hora no LdoD | ritmo do modelo do §4, na primeira metade da fila |
| **H2** | o modelo de língua ajuda a rotular | P1 mais rápido que P0 em ≥ 10 % no LdoD e no BRESSAY val, sem piorar o erro de acentos |
| **H3** | o modelo do §4 prevê o ritmo real | sessão cronometrada do usuário (opcional, 20 min no LdoD com o protótipo): segundos por linha medidos dentro de ± 30 % do modelo |

Os números vêm do histórico:
* 300 por hora são 12 s por linha, a meta do briefing. A F-DI-13.01 mediu ~21 s por linha na 1ª passada do
  autor (p14, 19 de 20 linhas corrigidas).
* 2.000 linhas, o mínimo do EXP-064, levariam ~7 h nesse ritmo.

**Regra de decisão:**
* **H1 confirmada:** propor o EXP-064 (piloto de 2.000 a 5.000 linhas), se houver fonte com ≥ 2.000 linhas a
  rotular. As candidatas:
  * as fotos novas do caderno do usuário;
  * o resto do LdoD (13.671 linhas detectadas, 1.165 aproveitadas);
  * uma resposta positiva de licença.
* **H1 refutada:** o rotulador fica no protótipo. Rotular à mão não escala com os leitores de hoje, e o caminho
  de dados volta a depender das licenças.
* **H3 sem a sessão do usuário:** o resultado vale como estimativa do modelo, marcado assim no relatório.

**Descreve:**
* CER, erro de acentos e ritmo de cada pré-rotulador nos quatro conjuntos;
* fração das linhas com rascunho certo;
* tempo de leitura por linha.

## 7. Regras

* Nenhuma imagem, recorte ou texto das fontes vai para o Git, para relatórios ou para o chat. Só números e ids.
* Tudo em `D:\Leitorum-DI\`. Itens novos do rotulador entram no catálogo com a licença da fonte.
* Testes e validações congelados, e o banco do site, não são tocados.
* **Memória:** espera de ≥ 1,5 GB livres antes de cada leitura.
* Nenhuma mensagem a ninguém; nenhum cadastro; nenhum download.
