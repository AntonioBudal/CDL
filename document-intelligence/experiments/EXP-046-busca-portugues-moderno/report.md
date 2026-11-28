# EXP-046 — Relatório: busca de manuscrito moderno em português

* **Data:** 2026-11-28 · **Status:** `DONE`
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Tarefas:** [tasks.md](./tasks.md) ·
  **Fontes:** [fontes.json](./fontes.json) (só metadados) · **Números:** [resultados.json](./resultados.json)
* **Amostras:** `D:\Leitorum-DI\amostras\exp-046\`, fora do Git. Nenhum texto ou imagem das fontes neste
  relatório.

## 1. Resumo

1. **Nenhuma fonte achada troca a BFL sozinha.** Há duas fontes modernas em português, com imagem e transcrição,
   que rendem ~3 mil linhas cada. Nenhuma tem a combinação da BFL: muitas pessoas e licença limpa.
2. **FLY — Cartas Esquecidas 1900–1974** (CLUL, Lisboa): cartas de gente comum, de várias regiões, da guerra, da
   emigração e da prisão. É a fonte mais próxima do que falta. Mas a licença é **CC BY-NC-ND 3.0**, e "sem
   derivados" deixa o treino incerto pela regra da estratégia v2 (§3). Situação: `PENDING_REVIEW`, só
   metadados. Do projeto de 2.000 cartas, só 351 são públicas. Delas, 126 têm uma imagem por página transcrita,
   o que dá **~3.200 linhas** aproveitáveis.
3. **Arquivo LdoD** (Coimbra): os autógrafos do *Livro do Desassossego*, **CC BY-NC 4.0** → `APPROVED`
   condicional. Rende **~3.200 linhas** e passa em todos os critérios da spec, mas é **uma pessoa só** (Fernando
   Pessoa, 1913–1935), com muitas rasuras. Na conferência, 3 de 20 recortes eram datilografados, embora
   viessem de documentos marcados como manuscrito.
4. **O alinhamento forçado rende menos em texto livre que na BFL:** 40 % das linhas detectadas no FLY e 28 % no
   LdoD, contra 65 % na BFL. Usar as quebras de linha da própria fonte sobe para 45 % e 32 %.
5. **Os repositórios de dados não têm nada novo.** Zenodo, Hugging Face, GitHub e Harvard Dataverse só devolvem
   o que já está no catálogo (BRESSAY, BFL, TraPrInq). O manuscrito moderno está em **corpora de linguística e
   edições digitais**, não em conjuntos de HTR.

## 2. O que foi olhado

Doze entradas em [fontes.json](./fontes.json), pelos seis canais da spec.

| Fonte | Época | Pessoas | Licença | Situação | Decisão |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FLY** (CLUL) | 1900–1974 | 572 no projeto | CC BY-NC-ND 3.0 | `PENDING_REVIEW` | lista curta condicional; medida |
| **LdoD** (Coimbra) | 1913–1935 | 1 | CC BY-NC 4.0 | `APPROVED` condicional | lista curta; medida |
| PorTEXTO (AMALIA-LLM) | atual (Portugal) | ? | CC BY-NC 4.0 | `APPROVED` condicional | **régua nova**, não treino: 351 regiões e 121 páginas manuscritas |
| CE-DOHS (UEFS) | 1809–2000 (Bahia) | muitas | não conferida | — | servidor sem resposta o dia todo; é a principal pista de letra brasileira |
| AHP (Arquivo Histórico Parlamentar) | 1820–1910 | 1.063 mãos | dados não publicados | — | precisa de contato; 27 mil linhas, quase todas do século XIX |
| Dear Monsieur Sampaio (Zooniverse) | ~1890–1937 | várias | sob pedido | — | precisa de contato |
| Pessoa Digital | 1914–1935 | 1 | — | `BLOCKED` | desafio antirrobô; não contornado |
| PHPP (USP) | século XX | poucas | não declarada | — | pequena |
| Wikisource em português | várias | — | CC BY-SA | — | ~10 páginas |
| Escrita emergente (Dataverse) | 2026 | 143 crianças | CC0 | — | sem imagens |
| LHTR.br, BRESSAY, BFL, TraPrInq, iForal | — | — | — | — | já avaliadas |

Figshare responde 403 a acesso automatizado, e a pesquisa sobre corpora históricos do português (Springer, 2024)
pede login. Nenhum dos dois foi contornado.

## 3. Medidas da amostra

20 páginas do FLY, sorteadas entre as cartas com uma imagem por página, e 19 do LdoD, de 9 documentos
sorteados. Detecção e leitura com o motor do produto. Alinhamento forçado do texto da página às linhas
detectadas pelo `align_detail` do EXP-044. Cada trecho só vale se cobrir **exatamente uma linha limpa** da
fonte, ou seja, sem riscado, acréscimo, lacuna, conjetura, nome rasurado ou marca de substituição. Os filtros
da BFL valem também: CER ≤ 0,45 e ≥ 3 palavras.

| Medida | FLY | LdoD | BFL (EXP-044) |
| :--- | ---: | ---: | ---: |
| Linhas da fonte (limpas) | 506 (467) | 439 (380) | — |
| Linhas detectadas | 543 | 429 | 18.215 |
| Aceitas, método da BFL | 216 (**39,8 %**) | 118 (**27,5 %**) | 65 % |
| Aceitas, variante com as quebras da fonte | 243 (44,8 %) | 136 (31,7 %) | — |
| Aceitas por página | 10,8 | 6,2 | 12,6 |
| CER do leitor atual na página | 55,6 % | 58,0 % | ~30 % |
| Conferência a olho (20 recortes) | 1–2 rótulos errados ou duvidosos | 0 errados; **3 datilografados** | 2 % errados |

**Onde se perde.** O maior descarte vem de duas regras: a da palavra partida, que no texto livre dispara
também por ruído de alinhamento, e a do trecho que não cobre uma linha limpa inteira. As duas crescem com o
erro do leitor, que aqui fica perto de 56 %, como na TraPrInq. A variante que usa as quebras da fonte ganha
4 a 5 pontos. Ela é exploratória e não teve conferência a olho.

**Estimativa de linhas aproveitáveis.**
* FLY: 297 páginas elegíveis × 10,8 = **~3.200** (variante: ~3.600). Com o pareamento das imagens extras feito à
  mão (envelopes, versos), as 807 páginas públicas dariam ~8.700.
* LdoD: 826 páginas × 73 % elegíveis × 6,2 × 85 % manuscritas = **~3.200** (variante: ~3.700).

## 4. Hipóteses

| # | Hipótese | Resultado |
| :--- | :--- | :--- |
| **H1** | existe fonte `APPROVED` com ≥ 2.000 linhas | **confirmada, com ressalva**: o LdoD (~3.200 linhas) passa no critério, mas é uma pessoa só. Para um leitor geral, isso vale pouco |
| **H2** | o manuscrito moderno está nos corpora de linguística, não nos conjuntos de HTR | **confirmada**: FLY, LdoD e CE-DOHS; os repositórios de dados não têm nada novo |
| **H3** | o alinhamento da BFL rende ≥ 50 % em transcrição por página | **refutada**: 39,8 % e 27,5 %; com a variante, 44,8 % e 31,7 % |

## 5. Decisão e proposta

Pela regra da spec, H1 confirmada leva a propor o EXP-047. Mas a fonte que confirma H1 é uma pessoa só, e o
EXP-044 mostrou que o que ensina é ver **muitas mãos**. Por isso a proposta separa o que dá para fazer já do que
depende do usuário.

**Pode seguir agora (decisão do usuário; nada foi iniciado):**
1. **EXP-047 curto:** G1 com uma parte da BFL trocada pelo LdoD. Por exemplo, BFL 3 mil + LdoD 3 mil + GNHK 2 mil,
   medido com a régua de sempre. Responde se uma mão do século XX, `APPROVED`, ajuda ou atrapalha. Expectativa
   baixa.
2. **PorTEXTO como régua nova:** manuscrito atual de Portugal, CC BY-NC, só para medir, nunca para treinar.
   Completa o BRESSAY, que é brasileiro e escolar.

**Depende do usuário:**
* **Pergunta de licença ao CLUL (FLY):** treinar um leitor gratuito, local e não comercial com as cartas é
  permitido apesar do ND? E as 1.649 cartas restritas podem ser usadas? É a fonte que mais se parece com o que
  falta: 572 pessoas comuns do século XX. Com um sim, ela entra primeiro como `EXPERIMENT_ONLY` ou `APPROVED`,
  conforme a resposta.
* **Contatos opcionais:** o Arquivo Histórico Parlamentar (27 mil linhas, 1.063 mãos, quase todas do século XIX)
  e o projeto Sampaio (MHNC-UP).
* **CE-DOHS:** tentar de novo outro dia. Se o servidor voltar, é a principal pista de cartas brasileiras do
  século XX.

## 6. Limites

* **Amostra pequena:** 20 páginas por fonte. O rendimento e a estimativa de volume são aproximados.
* **Conferência só do método da BFL.** A variante não foi conferida a olho.
* **FLY:** as amostras de fonte não aprovada foram apagadas no fim, como manda a spec. O que sobra é só a fonte
  no catálogo, com a cópia dos termos.
* **LdoD:** a classificação "manuscrito" é por documento, e há páginas datilografadas no meio. Um uso em treino
  precisa de um filtro para elas.
* **Busca limitada ao que responde a acesso automatizado:** Figshare, a pesquisa da Springer e o CE-DOHS ficaram
  de fora por bloqueio ou indisponibilidade.
