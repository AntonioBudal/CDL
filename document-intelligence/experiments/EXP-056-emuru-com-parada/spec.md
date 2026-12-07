# EXP-056 — Emuru com a parada corrigida

* **Criado em:** 2026-12-05
* **Status:** `DONE` (aprovado pelo usuário em 2026-12-05; [relatório](./report.md))
* **Origem:** [EXP-055](../EXP-055-linhas-geradas-pelo-emuru/report.md), §6. O piloto reprovou por 27,5 % de
  linhas ilegíveis, mas o gerador escreve bem quando para sozinho.
* **Depende de:** EXP-055 (cópia do Emuru com hashes, laço com cache, frases, degradação, listas, decisão),
  EXP-048 (R1), EXP-052 (recorte A2) · **Decide:** o mesmo do EXP-055: se linhas do Emuru substituem o português
  real na receita, com licença `APPROVED`

---

## 1. Pergunta

No piloto do EXP-055, as 33 linhas em que o Emuru parou sozinho tiveram CER mediano de 15,0 % no leitor sem
treino (C0). As 7 que não pararam foram até o teto de 2.040 px e falharam todas. Essas vinham de estilos curtos
(275 px de mediana, contra 393 px).

As frases com acento também erraram mais (62,7 % contra 23,1 %). Elas caíram, por acaso, nos estilos curtos,
e com 40 linhas não deu para separar os dois efeitos.

**Com estilos longos, um teto pelo tamanho da frase e uma nova tentativa quando o gerador não para, o Emuru
passa no piloto? E, passando, as linhas dele ensinam o leitor (E1 contra F1, como no EXP-055)?**

## 2. O que muda em relação ao EXP-055

Só a geração. O resto (frases de Dom Casmurro, degradação, receita R1, as 2 mil do GNHK, régua, hipóteses e
regra de decisão) é o do EXP-055.

1. **Estilos longos:** uma linha do GNHK de treino por foto, entre **384 e 768 px** de largura a 64 px de
   altura. São 468 fotos com alguma linha nessa faixa (2.270 linhas).
2. **Teto pelo texto:**
   * `max_new_tokens = ceil(1,5 × caracteres × 23,4 / 8)`, entre 16 e 256;
   * 23,4 px por caractere é a mediana das linhas que pararam no EXP-055, e 1,5 é a folga.
3. **Nova tentativa:**
   * se o gerador chega ao teto sem parar, a frase é gerada de novo com o próximo estilo do sorteio, até
     **2 tentativas a mais**;
   * se nenhuma parar, a frase conta como falha.
   * O rótulo continua exato, porque o texto é nosso.
4. **O laço** é o com cache do EXP-055 (`fast.py`, conferido contra o original), que agora também informa se
   parou.

## 3. Piloto

**80 frases novas** (semente `exp-056`): 40 com pelo menos um caractere acentuado e 40 sem.

| # | Portão | Critério |
| :--- | :--- | :--- |
| **P1** | cabe na máquina | pico de memória ≤ 5 GB |
| **P2** | tempo | mediana do tempo por frase, somando as tentativas, × N ≤ 30 h (N = 6.000 ou 3.000; acima disso, para) |
| **P3** | escreve o texto pedido | CER do C0 nas 80 ≤ 50 %, e falha ≤ 20 % (CER > 80 % ou nenhuma tentativa parou) |

* **Descrito à parte:** CER mediano e falhas com e sem acento, quantas frases precisaram de nova tentativa e
  quantas não pararam nunca.
* Se um portão falhar, o experimento termina no piloto, como no EXP-055.

## 4. Se o piloto passar

**Condições:** as mesmas do EXP-055.

| Condição | Lista | Licença |
| :--- | :--- | :--- |
| **E1** | N linhas do Emuru + 2 mil GNHK da lista R1 | `APPROVED` |
| **F1** | as mesmas N frases com as fontes OFL do EXP-031P + as mesmas 2 mil GNHK | `APPROVED` |

* **Receita:** R1, com 392 passos × 16, taxa 2,5e-5, margem 640 e semente 1234.
* **Degradação:** a mesma para a frase *i* nas duas condições.
* **Filtro do E1:** linha limpa com CER do C0 > 80 % sai. As que não pararam já foram tiradas na geração.

**Hipóteses** (as do EXP-055, sem mudança):

| # | Hipótese | Critério |
| :--- | :--- | :--- |
| **H1** | o traço do Emuru ensina mais que as fontes | BRESSAY do E1 ≤ BRESSAY do F1 − 2,0 pontos |
| **H2** | uma receita só `APPROVED` ajuda de verdade | BRESSAY do E1 ≤ 27,0 % **e** GNHK do E1 ≤ 15,1 % |
| **H3** | os acentos aprendidos se mantêm | acentos do E1 ≤ 50 % |

* O autor (recorte A2) só descreve.
* Se uma decisão ficar a menos de 1,0 ponto do limite, E1 e F1 repetem com a semente 4321.
* **Regra de decisão:** a do EXP-055 (fonte / sintético / fecha).

**Referências:** C0 com BRESSAY 29,9 %, acentos 76 %, GNHK 15,1 % e autor 58,9 %; R1 com 23,2 %, 32,6 %,
14,5 % e 51,3 %.

## 5. Regras

* Nada novo é baixado. A cópia do Emuru é a do EXP-055, com os hashes conferidos e sem rede.
* Nenhuma imagem, recorte ou transcrição (GNHK, BRESSAY, autor, linhas geradas) vai para o Git, para relatórios
  ou para o chat. Só números e ids de linha.
* A letra do autor nunca é estilo.
* **Memória:**
  * 2 GB livres antes de carregar o modelo e 0,5 GB por linha (liberado pelo usuário em 2026-12-05);
  * treinos com a espera do EXP-048;
  * tudo retomável;
  * um processo pesado por vez.
* **Disco no D::** cerca de 1 GB a mais (linhas geradas e dois leitores).
