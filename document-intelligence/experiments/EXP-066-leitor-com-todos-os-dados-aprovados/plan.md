# Plano: EXP-066 — Leitor com todos os dados aprovados

**Spec:** [spec.md](./spec.md) · **Data:** 2026-12-15 · **Status:** `APPROVED` (2026-12-20)

## Contexto técnico

* **Reaproveitado sem alteração:**
  * do EXP-031P: `train.py` (taxa constante, cópias a cada 50 passos, retomada pela semente da época, espera de
    RAM, imagens lidas do disco a cada lote), pelo `run.py` do EXP-064;
  * do EXP-064: `preparar.py` (listas e ciclos `produto`), `export.py` (ONNX, opset 17), `probs.py` (preparo do
    site, poda das colunas) e a conferência dos congelados;
  * do EXP-065: o desenvolvimento (`dev.json`), o K2 (`modelos/`), `decodificar.py` (grade, `fitting_k`,
    `best_point`) e `analisar.py` (operações, tetos, linhas perdidas, pessoas);
  * do EXP-058/059: `scored.select` e `decode_rows` (escolha da língua por linha).
* **Passadas por retomada:** o `train.py` apaga a cópia de retomada quando chega ao último passo, então não dá
  para treinar até 2.250 e depois pedir 4.500. Como no EXP-049, o treino é sempre chamado com 6.750 passos, e um
  invólucro do `torch.save`, só naquele processo, guarda os pesos no fim da passada (`B2-s1234-p1.pt`, …) e para
  ali, com a cópia de retomada no lugar. A chamada seguinte continua dela. A taxa é constante e a ordem dos lotes
  vem da semente da época: parar e continuar dá o mesmo que treinar direto. A gravação da cópia passa a ser
  atômica (arquivo temporário e troca), para uma queda no meio não perder horas.
* **Ambientes:** listas, decodificação, análise e decisão no ambiente do subprojeto; treino, exportação e
  probabilidades no ambiente `ft` do EXP-014.
* **Pastas:** `D:\Leitorum-DI\trabalho\exp-066\` (listas, probabilidades, leituras, medidas) e
  `D:\Leitorum-DI\modelos\exp-066\` (pesos e ONNX; ~25 MB por passada e semente).

## Etapas

1. **Lista (`harness/preparar.py`):**
   * BFL: os 11.923 itens `APPROVED` de `ufpr-bfl`;
   * BRESSAY: os 19.565 de `upe-bressay` (só a divisão de treino);
   * GNHK: os 2.000 do G1, mais 2.498 sorteados com semente fixa do GNHK treino, fora da GNHK val 500
     (`D:\Leitorum-DI\trabalho\exp-059\validacao-gnhk.json`);
   * conferência dos congelados (ids e SHA-256: BRESSAY teste 2.000, validação congelada, autor 62, LdoD 1.165,
     GNHK val 500, GNHK teste 1.918 e as fotos dele) e das páginas do desenvolvimento do EXP-065. Um choque para tudo;
   * dois ciclos `produto` (B2-s1234, B2-s4321), com receita, commit e semente; `promover-conferir` na abertura.
2. **Treino da semente 1234 (`harness/passadas.py`, ambiente `ft`):** até 2.250, 4.500 e 6.750 passos, um de
   cada vez, em segundo plano. No fim de cada passada:
   * pesos guardados à parte, exportados para ONNX (diferença PyTorch × ONNX ≤ 1e-3);
   * probabilidades na BRESSAY val 500 e na GNHK val 500;
   * CER guloso e com o modelo do motor (α 0,3, β 2) gravados em `passadas.json`.
   * **Parada antecipada:** se a passada 2 não ganhar da 1 por ≥ 0,3 ponto (média das duas validações com o
     modelo de língua), a 3 não roda.
3. **Escolha da passada (`harness/decide.py passada`):** a de menor média na validação; empate (< 0,1 ponto) fica
   com a menor.
4. **Treino da semente 4321** até a passada escolhida; exportação e probabilidades como na etapa 2.
5. **Probabilidades de teste e desenvolvimento** das duas sementes na passada escolhida: BRESSAY 2.000, GNHK
   1.918, autor 62, LdoD 1.165 e o desenvolvimento (4.109).
6. **Validação (`harness/decodificar.py validar`):**
   * B2: grade α × β na BRESSAY val 500, média das sementes, modelo do motor (PTPD + ENPD, k 1);
   * L: grade α × β do K2 nas linhas em português do desenvolvimento, com a escolha da língua feita pelo modelo
     do motor (α 0,3, β 2) e k 2 nos três modelos (spec §6).
7. **Teste (`harness/decodificar.py testar`):** guloso, B2d e B2L, cada semente, nos quatro conjuntos; o B1d
   relido do EXP-064. Memória (subprocesso, como no EXP-065) e segundos por página da L.
8. **Análise (`harness/analisar.py`):** o quadro do EXP-065 no desenvolvimento, para o B2 guloso e o B2d.
9. **Decisão (`harness/decide.py`):** H1–H4, o portão A e o candidato, com `resultados.json` só com números.
10. **Fechamento:** `report.md`; `CLAUDE.md`, doc 10 (linha E3.1u) e roadmap 12 (passo A2); commit e merge. Push
    só com aprovação.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| Linha de medida entra no treino | Conferência de ids e SHA-256 contra todos os congelados e o desenvolvimento antes de abrir os ciclos; teste automatizado com dados fictícios. |
| O treino passa de 34 h na semente 1234 | Cópias a cada 50 passos; pausas a pedido retomam da cópia. A parada antecipada corta a passada 3 se ela não render. |
| A máquina fica sem RAM (jogos) | O `train.py` espera ≥ 1,5 GB para começar e grava uma cópia se cair abaixo de 0,6 GB durante o treino. |
| A retomada muda o resultado | O EXP-049 mostrou que a cópia do passo 392 repete o R1 exatamente. O invólucro confere o passo da cópia antes de seguir. |
| A L passa do tempo de 2 s por página (duas decodificações nas linhas em português) | Medido na etapa 7; se passar, H4 é refutada pelo critério de tempo, e o relatório diz por quanto. |
| O GNHK piora com menos BFL na mistura | O GNHK fica nos 12,5 %; H2 compara com o site, como o portão A. |
