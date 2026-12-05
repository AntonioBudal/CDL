# EXP-055 — Relatório: linhas em português geradas pelo Emuru

* **Data:** 2026-12-05
* **Status:** `DONE`, encerrado no piloto (portão P3 reprovado, sem treino)
* **Spec:** [spec.md](./spec.md) · **Plano:** [plan.md](./plan.md) · **Números:** [resultados.json](./resultados.json)

## 1. Resposta curta

**O Emuru não passou no piloto.**
* Das 40 linhas do piloto, **11 (27,5 %)** saíram ilegíveis para o leitor sem treino (CER > 80 %). O limite
  era 20 %.
* Pela regra escrita antes, o experimento termina aqui: E1 e F1 não foram gerados nem treinados, e H1–H3 ficam
  **não medidas**.

O diagnóstico, que não muda a decisão, mostra onde está o problema:
* **Quando o gerador para no lugar certo, ele escreve bem:** nas 33 linhas que pararam, o CER mediano do C0 é
  **15,0 %**, o mesmo nível do GNHK real (15,1 %).
* **As 7 linhas que não pararam falharam todas:** o laço foi até o teto de 256 fatias (2.040 px).
* **Acentos:** frases com acento têm CER mediano de 62,7 % (6 falhas em 15); sem acento, 23,1 % (5 em 25).

## 2. Piloto

40 frases (semente `exp-055`), cada uma com um estilo sorteado entre 507 linhas do GNHK de treino (uma por
foto). Linhas limpas, sem degradação, lidas pelo C0.

| # | Portão | Medida | Critério | Resultado |
| :--- | :--- | ---: | :--- | :--- |
| **P1** | memória | pico de 3,29 GB | ≤ 5 GB | passa |
| **P2** | tempo | mediana de 15,4 s por linha (6.000 linhas ≈ 26 h) | ≤ 18 s | passa (N seria 6.000) |
| **P3** | legibilidade | CER do C0 46,1 %; falha 27,5 % | ≤ 50 % e ≤ 20 % | **reprova** |

## 3. Diagnóstico das falhas

| Grupo | Linhas | CER mediano | Falhas | Largura mediana do estilo |
| :--- | ---: | ---: | ---: | ---: |
| parou sozinho | 33 | 15,0 % | 4 | 393 px |
| não parou (teto de 2.040 px) | 7 | 100 % | 7 | 275 px |
| com acento | 15 | 62,7 % | 6 | 275 px |
| sem acento | 25 | 23,1 % | 5 | 397 px |

* **A parada do Emuru** olha a tela inteira, estilo incluído, e espera 10 fatias seguidas parecidas com o
  "espaço vazio". As linhas que não pararam vêm de estilos mais curtos (275 px contra 393 px).
* **Acento e estilo curto se confundem nesta amostra:** as frases com acento caíram, por acaso, em estilos mais
  curtos (mediana 275 px). Com 40 linhas não dá para separar os dois efeitos.
* **O que se pode dizer:** o gerador escreve português legível quando para. A falha está na parada e,
  possivelmente, nos acentos.

## 4. Desvios do plano

1. **Geração com cache.**
   * O `generate` original recalcula o T5-large inteiro a cada fatia de 8 px. Em CPU, a primeira linha levou
     127 s, e o P2 reprovaria por implementação, não pelo modelo.
   * O `fast.py` roda o codificador uma vez e guarda o passado do decodificador; o resto do laço (limites,
     parada, VAE, corte) é o mesmo.
   * Conferido contra o original em 3 linhas, com a mesma semente:

     | Linha | Largura (cache = original) | Diferença média | Tempo com cache | Tempo original |
     | :--- | ---: | ---: | ---: | ---: |
     | 1 | 307 px | 4e-7 | 9,4 s | 91 s |
     | 2 | 2.037 px | 3e-8 | 31,7 s | 411 s |
     | 3 | 655 px | 3e-6 | 14,9 s | 156 s |

   * O piloto foi refeito do zero com o cache.
2. **Memória.**
   * Com o modelo carregado (~3 GB), sobravam 0,8 GB livres, e a espera de 2 GB por linha travava para sempre.
   * Ficou assim: 2 GB livres antes de carregar e 0,5 GB por linha. O usuário liberou a RAM enquanto não usa o
     PC (2026-12-05).
3. **Sem `trust_remote_code`.**
   * O código do Emuru (`modeling_emuru.py`, `configuration_emuru.py`, `__init__.py`) foi lido antes de rodar.
     Não tem acesso à rede além de carregar o tokenizador, a configuração do T5 e o VAE, nem `exec`, nem
     gravação de arquivos.
   * Ele é importado direto da cópia local, com essas três dependências apontadas para cópias locais, os hashes
     conferidos e o Hugging Face sem rede.
4. **Scripts.** A leitura do C0 ficou em `c0_read.py`, e não num `pilot.py`.

## 5. Cópia guardada

Em `D:\Leitorum-DI\modelos\emuru\`, com o `MODEL.json` (SHA-256 de cada arquivo):

| Repositório | Revisão | Licença | Tamanho |
| :--- | :--- | :--- | ---: |
| `blowing-up-groundhogs/emuru` | `c75b78dd6ea0` | MIT | 2,88 GB |
| `blowing-up-groundhogs/emuru_vae` | `139f13a8ba9d` | MIT | 0,06 GB |
| `google/byt5-small` (tokenizador) | `68377bdc18a2` | Apache-2.0 | < 0,01 GB |
| `google-t5/t5-large` (`config.json`) | `150ebc2c4b72` | Apache-2.0 | < 0,01 GB |

O ambiente `emuru` (Python 3.11, torch 2.7.1 CPU) fica em `D:\Leitorum-DI\envs\emuru`. Nada disso vai para o
Git.

## 6. Próximo passo proposto

Um EXP-056 que ataque a parada antes de desistir do gerador. Com o gerador parando, a linha é legível (15 % de
CER mediano). Três correções baratas, a pré-registrar:
1. **Estilos longos:** só linhas do GNHK com ≥ 384 px depois de levadas a 64 px de altura.
2. **Teto pelo texto:** `max_new_tokens` proporcional ao tamanho da frase, com folga, em vez de 256 fixo. O
   piloto mediu 23,4 px por caractere nas linhas que pararam.
3. **Nova tentativa:** a linha que não parar é gerada de novo com outro estilo, até duas vezes. O rótulo
   continua exato, porque o texto é nosso.

O piloto se repete com 80 linhas, metade com acento, para separar a parada dos acentos, com os mesmos
portões. Se passar, segue o desenho E1 contra F1 desta spec.

## 7. Regras cumpridas

* Nenhuma imagem, recorte ou transcrição (GNHK, linhas geradas) foi para o Git, para o relatório ou para o
  chat. O `resultados.json` tem só números e ids de linha.
* A letra do autor não foi usada; o BRESSAY não foi tocado.
* O gerador foi encerrado no fim; nada roda em segundo plano.
