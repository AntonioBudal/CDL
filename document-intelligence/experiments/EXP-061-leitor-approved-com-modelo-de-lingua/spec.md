# EXP-061 — Leitor treinado só com dados `APPROVED`, com o modelo de língua do site

* **Criado em:** 2026-12-11
* **Status:** `DONE` em 2026-12-11 ([relatório](./report.md)); aprovado pelo usuário em 2026-12-11 ("Aprovado")
* **Origem:**
  * o [EXP-060](../EXP-060-mais-portugues-em-dominio-publico/report.md) mostrou que o modelo de língua está
    perto do teto que o texto aberto dá; o que separa o site (21,1 % no BRESSAY) do R1 (15,4 %) é o **leitor**;
  * o R1 não pode ir ao site, porque foi treinado com a BFL (`EXPERIMENT_ONLY`);
  * o [EXP-056](../EXP-056-emuru-com-parada/report.md) treinou o **E1** com uma receita **só `APPROVED`**:
    * 5.120 linhas desenhadas pelo Emuru (MIT) com frases de Dom Casmurro (domínio público);
    * 2.000 linhas do GNHK de treino (CC BY 4.0).

    Lido pelo guloso, o E1 ganhou pouco do C0 (BRESSAY 28,7 % contra 29,9 %), e o caminho gerador foi dado como
    fechado.
  * Esse veredito, porém, foi sem modelo de língua. Leitor e modelo de língua corrigem erros diferentes, e um
    ganho pequeno no guloso pode crescer ou sumir com o feixe. Isso não foi medido.
* **Depende de:**
  * os pesos do E1 (`D:\Leitorum-DI\modelos\exp-056\E1.pt` e `E1-s4321.pt`), sem treino novo;
  * os conjuntos, o preparo do site e os modelos de língua PTPD e ENPD do EXP-059 (os da feature 124);
  * a exportação para ONNX do EXP-017.
* **Decide:** se um leitor treinado só com dados `APPROVED` vale uma feature do Leitorum para trocar o leitor do
  motor.

---

## 1. Pergunta

**Um leitor treinado só com dados `APPROVED` (E1), lido como o site lê e com o modelo de língua do site, ganha
do leitor de hoje com o mesmo modelo de língua?**

## 2. Condições

Sem treino e sem download. Os dois pesos do E1 viram ONNX e são lidos com o preparo do motor (o `site_reader`
do EXP-059).

| Condição | Leitor | Decodificação |
| :--- | :--- | :--- |
| **Dp** | PP-OCRv6 small (o site hoje) | feixe + PTPD/ENPD, α 0,5, β 3 (EXP-059) |
| **E1g** | E1, semente 1234 e semente 4321 (ONNX) | gulosa |
| **E1d** | o mesmo E1 | feixe + PTPD/ENPD, α e β escolhidos para o E1 |

* **Média de duas sementes,** como no EXP-056.
* **Mesmo alfabeto:** o E1 é um ajuste fino do PP-OCRv6 small, com os mesmos 18.710 símbolos. Os modelos de
  língua do motor servem sem mudança; a carga confere o alfabeto.

## 3. Onde se mede

* **Escolha de α e β** ({0,3; 0,5; 0,8} × {1; 2; 3}): só na **BRESSAY validação 500**.
  * A validação em inglês do EXP-059 tem linhas das mesmas fotos do GNHK com que o E1 foi treinado, então
    favoreceria o E1. Ela só descreve.
  * Os mesmos α e β valem para as duas sementes, pela média.
* **Teste:** BRESSAY 2.000, GNHK 1.918, autor 62 (EXP-031P e A2). O GNHK teste não tem fotos em comum com o
  treino.
* **Exportação:** a diferença máxima entre a saída do PyTorch e a do ONNX em linhas fictícias, como no EXP-017.
  O guloso pelo ONNX tem de repetir o guloso pelo PyTorch do EXP-056 com folga de 1 ponto (o preparo do site
  difere um pouco: no EXP-059, o C0 leu 0,6 ponto melhor pelo ONNX).

## 4. Hipóteses

| # | Hipótese | Critério (teste, média das sementes) |
| :--- | :--- | :--- |
| **H1** | o leitor `APPROVED` melhora o português do site | BRESSAY(E1d) ≤ BRESSAY(Dp) − 1,0 ponto |
| **H2** | não piora o inglês | GNHK(E1d) ≤ GNHK(Dp) |
| **H3** | é estável | as duas sementes passam em H1 e H2 sozinhas |
| **H4** | autor | só descreve: autor(E1d) contra Dp |

O custo não entra como hipótese: o E1 tem a mesma arquitetura e o mesmo tamanho (21 MB) do leitor de hoje. O
tempo por linha é medido e relatado.

**Regra de decisão:**
* **H1, H2 e H3 confirmadas:** propor ao usuário uma feature do Leitorum que troque o leitor pelo E1 (a semente
  de menor CER na BRESSAY validação), com:
  * análise de licença antes: GNHK CC BY 4.0 pede atribuição; Emuru é MIT; o texto é domínio público; a base,
    o PP-OCRv6, é Apache-2.0;
  * SHA-256 e paridade, como na 124.
* **H1 e H2 confirmadas, H3 refutada:** o ganho depende da semente; nada vai ao site, e o relatório diz quanto
  varia.
* **H1 refutada:** o E1 não ajuda nem com o modelo de língua. O caminho gerador continua fechado, agora também
  para a decodificação.
* **Descreve:**
  * E1g contra o guloso do site (G0, 29,3 %);
  * quanto o modelo de língua rende em cada leitor;
  * a distância até o R1 com o modelo de língua (15,4 %).

## 5. Regras

* Nenhuma imagem, recorte, transcrição ou leitura vai para o Git, para relatórios ou para o chat. Só números e
  ids.
* Os ONNX exportados, as probabilidades e as leituras ficam em `D:\Leitorum-DI\`, fora do Git.
* O motor do Leitorum não é alterado por este experimento.
* **Memória:** a leitura espera ≥ 1,5 GB livres; uma semente por vez.
* Sem download.
