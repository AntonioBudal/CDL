# Quickstart e validação: Leitor Novo (B2)

**Data:** 2026-12-27 · **Máquina:** i5-8265U, 8 GB, Windows 11, em uso durante as medidas. As bases de manuscritos entraram
só nas conferências locais, que imprimem contagens.

## Instalar, conferir, voltar

Na raiz do repositório:

```powershell
document-intelligence\.venv\Scripts\python document-intelligence\experiments\EXP-066-leitor-com-todos-os-dados-aprovados\harness\instalar_leitor.py caderno-leitura-0.1\motor
```

```powershell
caderno-leitura-0.1\motor\.venv\Scripts\python -I -m leitorum_motor check
```

* O campo `reader` do `check` diz qual leitor está em uso: `Leitorum B2 …` ou, sem o arquivo, `PP-OCRv6 small`.
* Para voltar ao leitor anterior, copie o conteúdo de `reader_fallback` para `reader` no `motor/config.json`.

## SC-001 — paridade com o EXP-066

`paridade.py`, com o código, o ONNX e os parâmetros do motor:

| Conjunto | Linhas | Guloso diferente | Leitura diferente |
| :--- | ---: | ---: | ---: |
| BRESSAY teste | 2.000 | 0 | **0** |
| GNHK teste | 1.918 | 0 | **0** |
| autor (A2) | 62 | 0 | **0** |

## SC-002 — sem o arquivo, nada muda

As quatro páginas sintéticas (3, 29, 72 e 133 linhas) foram desenhadas de novo, porque as da spec 124 não estavam guardadas. O
motor novo sem o ONNX repete o motor anterior nas **237 linhas**: mesmo texto, mesma confiança e mesma caixa.

## Limiar de "Linhas para conferir" (FR-005)

`calibrar.py`, só na validação. O maior valor que marca no máximo 1 em cada 4 linhas nas duas é **0,80**:

| Limiar 0,80 | Linhas marcadas | Erro nas marcadas | Erro nas demais |
| :--- | ---: | ---: | ---: |
| BRESSAY val 500 | 9,6 % | 23,1 % | 5,0 % |
| GNHK val 500 | 16,0 % | 29,5 % | 6,3 % |

Com 0,85, o GNHK teria 27,2 % das linhas marcadas, acima do limite.

## SC-003 e SC-004 — tempo e memória

Processo novo por página, como o backend o chama, alternando os dois motores.

| Página sintética | Antes: tempo | B2: tempo | Antes: pico | B2: pico |
| :--- | ---: | ---: | ---: | ---: |
| 3 linhas | 11,2 s | 8,2 s | 700 MB | 700 MB |
| **29 linhas** (mediana de 8) | **17,2 s** | **17,8 s** | 1.007 MB | 1.006 MB |
| 72 linhas | 39,3 s | 39,1 s | 1.277 MB | 1.277 MB |
| 133 linhas | 51,8 s | 46,4 s | 1.448 MB | **1.446 MB** |

* **SC-003 passa pela mediana, com ressalva:** +0,6 s (limite 1 s) e 17,8 s (limite 20 s). O computador estava em uso, e as
  leituras variaram de 14,4 a 31,8 s no motor anterior e de 15,4 a 24,4 s no B2. Por isso os tempos são maiores que os da
  spec 124 (10,1 s) nos **dois** motores. Serve a comparação, não o valor absoluto.
* **SC-004 passa:** o pico fica abaixo de 1.536 MB, e a trava do backend continua em 2.560 MB.

## SC-005 — página inteira

As 15 páginas do EXP-022 (redações impressas e fotografadas, nenhuma no treino), do detector ao texto, sem correção lexical:

| | Motor anterior | B2 |
| :--- | ---: | ---: |
| Erro por caractere | 16,9 % | **6,3 %** |
| Erro por palavra | 44,3 % | **20,8 %** |

O B2 é melhor nas **15 de 15**. São redações, o mesmo tipo de texto do treino, e páginas já limpas e recortadas: isso não mede
caderno pessoal nem foto crua de celular.

## Tela "Sobre"

Conferida em 360 px e 1280 px, sem rolagem lateral. Contraste do texto em 9 temas: mínimo de 5,5:1. As referências do BRESSAY
e do GNHK vêm do registro dos DOIs (Crossref), e a da BFL, da página da própria base.

## SC-007 — suítes

| Suíte | Resultado |
| :--- | :--- |
| `pytest` do backend | 1.324 passaram e 1 pulado (atalhos simbólicos, sem permissão no Windows); 1 falhou por tempo, ver abaixo |
| `npm test` | 906 passaram |
| `npm run build` | ok |
| `document-intelligence/` | 304 passaram, mais 21 do EXP-066; `ruff` limpo |

`test_search_with_20_thousand_works` (velocidade da busca da biblioteca, limite de 500 ms) falhou na suíte, com 995 ms, e outra
vez sozinho, com 669 ms. Repetido depois, passou no `main` sem esta feature e aqui. Depende da carga do computador, e a feature
não toca a biblioteca.

## Falta, com o usuário (T016)

Reiniciar o serviço num PowerShell de administrador e ler uma foto própria em `/digitalizar`.
