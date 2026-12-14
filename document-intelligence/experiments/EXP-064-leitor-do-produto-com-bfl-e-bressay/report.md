# EXP-064 — Relatório: leitor do produto treinado com a BFL e o BRESSAY

* **Data:** 2026-12-14
* **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json) ·
  **Exportação:** [export.json](./export.json)

## 1. Resposta curta

**Sim. O B1 (G1 + 8 mil linhas do BRESSAY treino), lido como o site lê e com o modelo de língua do site, tira o
BRESSAY de 21,1 % para 9,2 % e o autor de 53,4 % para 38,7 %, sem piorar o GNHK. As quatro hipóteses se
confirmam: o candidato ao site é o B1.**

| Conjunto | Dp (site hoje) | R1pg (guloso) | **R1pd** | B1g (guloso) | **B1d** |
| :--- | ---: | ---: | ---: | ---: | ---: |
| BRESSAY (2.000) | 21,1 % | 22,4 % | 16,1 % | 14,2 % | **9,2 %** |
| GNHK (1.918) | 12,5 % | 14,5 % | 11,5 % | 15,3 % | **12,3 %** |
| autor (62, A2, 512 px) | 53,4 % | 50,6 % | 47,1 % | 42,5 % | **38,7 %** |
| LdoD (1.165) | 38,5 % | 36,5 % | 32,2 % | 35,6 % | **31,5 %** |

Média das duas sementes. O sufixo *d* é com o modelo de língua do motor (PTPD + ENPD, feixe 8, α 0,3, β 2).
O Dp do LdoD vem das probabilidades do EXP-063, com α 0,5 e β 3 (o motor de hoje).

* **H1 confirmada:** o R1p tira 5,0 pontos do BRESSAY e 1,0 do GNHK.
* **H2 confirmada:** as duas sementes do R1p passam sozinhas.
* **H3 confirmada:** em relação ao R1p, o B1 tira 8,4 pontos do autor, 0,7 do LdoD e 6,9 do BRESSAY. O GNHK
  fica 0,17 ponto abaixo do site.
* **H4 confirmada:** as duas sementes do B1 passam em H1 sozinhas. Na semente 1234 o GNHK passa por só 0,04
  ponto (12,43 % contra 12,47 %).
* **Decisão: o candidato é o B1,** semente 1234 (a de menor CER na validação). Fica a proposta de uma feature do
  Leitorum para trocar o leitor do motor (§6).

**O que o experimento mostra:**
* **O BRESSAY ensina fora das redações dele.** No autor, o ganho do B1 sobre o R1p é de 8,4 pontos. Fica nas
  linhas comuns (40,6 → 29,5 %) e também nas densas (54,2 → 48,8 %). É o maior ganho no autor desde o EXP-052.
* **O LdoD quase não se mexe** (−0,7 ponto). É um só autor, de outro século, com rótulos ruidosos. Os acentos
  continuam errados em ~75 % dos casos.
* **O inglês fica no limite.** O B1 lê o GNHK 0,8 ponto pior que o R1p, no guloso e com o modelo de língua.
  Com o modelo de língua, fica abaixo do site por pouco (0,17 ponto).

## 2. Ingestão, ciclos e exportação

* **BRESSAY no catálogo (`upe-bressay`, `APPROVED`):**
  * só a divisão oficial de treino: 19.565 linhas de 647 páginas, cada uma de uma pessoa;
  * a pessoa (a página) e a divisão em cada item;
  * guarda dos congelados antes de gravar: 2.500 ids e 2.500 SHA-256 (BRESSAY teste 2.000 + validação 500) e
    353 páginas (validação e teste oficiais). **Nenhum choque;** todas as 19.565 gravadas.
* **Listas:**
  * R1p = a lista do G1 (8.000 itens, os mesmos do run-0011, na mesma ordem);
  * B1 = G1 + 8.000 linhas do BRESSAY, com cota igual por pessoa (as 647 presentes).
* **Ciclos `produto`:** run-0026 e run-0027 (R1p), run-0028 e run-0029 (B1). **O portão `promover-conferir`
  passou nos quatro** já ao abrir: todos os itens estavam `APPROVED` no momento do treino.
* **R1p repete o R1 exatamente:** a diferença máxima entre os tensores do R1p e do R1 (EXP-048) é 0,0 nas duas
  sementes. O R1 é o mesmo leitor, agora com um ciclo que pode ser promovido.
* **Exportação para ONNX:**
  * diferença máxima PyTorch × ONNX de 6,2e-5 (tolerância 1e-3), em sete larguras de 320 a 3.200 px;
  * 21,2 MB por leitor;
  * alfabeto igual ao do site, e os modelos de língua do motor servem sem mudança;
  * SHA-256 em [export.json](./export.json).
* **A poda das colunas não mudou nenhuma leitura gulosa,** nos cinco conjuntos dos quatro leitores.

## 3. Validação (BRESSAY val 500)

| α \ β | R1p: 1 | 2 | 3 | B1: 1 | 2 | 3 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0,3 | 17,9 % | **17,2 %** | 18,3 % | 10,3 % | **9,9 %** | 11,1 % |
| 0,5 | 18,5 % | 17,3 % | 17,5 % | 11,0 % | 10,0 % | 10,3 % |
| 0,8 | 21,5 % | 19,2 % | 18,8 % | 13,2 % | 11,6 % | 11,2 % |

Valores: CER médio das duas sementes.

* **Escolha: α 0,3 e β 2 para os dois,** na borda de baixo do α. A spec não estende a grade. O α de 0,5 fica a
  0,04 (R1p) e 0,1 ponto (B1).
* **O leitor do site no mesmo conjunto:** 23,5 % (EXP-061).
* **Semente para o produto:** a 1234 (B1: 9,77 % contra 10,01 % da 4321).

## 4. Teste por semente

| Conjunto | Medida | Dp | R1pd 1234 | R1pd 4321 | B1d 1234 | B1d 4321 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| BRESSAY | CER | 21,1 % | 16,0 % | 16,1 % | 9,1 % | 9,3 % |
| | WER | 50,3 % | 41,3 % | 41,6 % | 27,4 % | 27,9 % |
| | acentos | 62,5 % | 23,5 % | 26,5 % | 16,5 % | 16,1 % |
| GNHK | CER | 12,5 % | 11,7 % | 11,2 % | 12,4 % | 12,2 % |
| | WER | 37,4 % | 37,9 % | 36,6 % | 39,1 % | 38,4 % |
| autor | CER | 53,4 % | 47,0 % | 47,2 % | 40,1 % | 37,3 % |
| | 20 densas | 61,8 % | 53,8 % | 54,7 % | 50,4 % | 47,2 % |
| | 42 outras | 45,9 % | 40,9 % | 40,4 % | 30,7 % | 28,4 % |
| LdoD | CER | 38,5 % | 32,4 % | 32,0 % | 32,1 % | 30,9 % |
| | acentos | 98,5 % | 74,7 % | 79,0 % | 76,8 % | 74,2 % |

* **As sementes concordam no BRESSAY** (0,1–0,2 ponto). No autor, a 4321 do B1 fica 2,8 pontos à frente, mas a
  escolha é pela validação, como a spec manda.
* **O WER do GNHK piora um pouco com o B1** (38,7 % na média, contra 37,4 % do site), embora o CER fique abaixo.
* **Tempo:** decodificar leva de 0,04 a 0,05 s por linha no BRESSAY com o B1 (o R1p, 0,055 s). O B1 é mais
  confiante, e o feixe termina antes.

## 5. Descreve

* **R1p contra o R1:** os pesos são idênticos. O guloso pelo ONNX lê o BRESSAY a 22,4 %, contra 23,2 % do R1 em
  PyTorch (EXP-048). Ler como o site lê ajuda, como no EXP-059.
* **Quanto rende o modelo de língua:**
  * no BRESSAY, 8,2 pontos no site, 6,3 no R1p e 5,0 no B1;
  * no autor, 3,9 no site, 3,5 no R1p e 3,8 no B1;
  * quanto melhor o leitor, menos o modelo de língua tem a corrigir, mas ele ainda rende.
* **Distância ao R1 com a Wikipédia (15,4 %, EXP-058):** o R1pd, com o texto só em domínio público, fica a 0,7
  ponto. O B1d passa à frente em 6,2 pontos.
* **Números que o grupo do BRESSAY pediu:** no BRESSAY teste (amostra congelada de 2.000 linhas da divisão
  oficial, de pessoas que o leitor não viu):
  * **CER 9,2 % e WER 27,6 % com o modelo de língua;**
  * 14,2 % de CER no guloso.

  O treino usou 8.000 das 19.565 linhas de treino.

## 6. Próximo passo: feature do Leitorum

Pela regra da spec, fica proposta uma feature do Leitorum (Spec Kit próprio, aprovação do usuário) que troque o
leitor do motor pelo **B1, semente 1234**, com:
* o resumo do ciclo run-0028 (`resumo-treino`) e o portão `promover-conferir` passando;
* a licença de cada fonte: BFL e BRESSAY por autorização dos autores (não comercial, sem redistribuir imagens e
  transcrições), GNHK CC BY 4.0;
* a citação de Freitas et al. (2008) e Neto et al. (ICDAR 2024), e a atribuição do GNHK, na documentação e na
  tela "Sobre";
* SHA-256 e paridade com este experimento, como na feature 124;
* α 0,3 e β 2 no lugar de α 0,5 e β 3: o modelo de língua do motor fica como está.

Depois da troca, o compromisso com o grupo do BRESSAY: avisar que o aplicativo e os pesos saíram, com os
números do §5.

**Também em aberto:** com o B1, o harness do EXP-063 pode medir de novo o ritmo do rotulador no LdoD.

## 7. Desvios do plano

1. **O treino do B1 levou ~3,8 h por semente,** e não ~2 h. Cada passo do B1 custou o dobro de um passo do
   R1p (a causa provável são as linhas mais largas do BRESSAY, não medida). Ao todo, ~10 h de treino.
2. **Pausa pedida pelo usuário,** das 19h43 às 23h00 de 2026-12-13, no passo 50 do B1. O treino retomou do
   ponto salvo; nada foi perdido.
3. **α na borda da grade (0,3) para os dois leitores.** A spec não estende a grade; o α seguinte fica a no
   máximo 0,1 ponto.
4. **A margem do GNHK é pequena:** a semente escolhida passa em H1 por 0,04 ponto. A regra foi cumprida, mas a
   feature do Leitorum deve medir o GNHK de novo na paridade.
