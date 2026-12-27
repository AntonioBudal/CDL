# Implementation Plan: Digitalizar Caderno — Leitor Novo (B2)

**Branch**: `140-leitor-novo-no-motor` | **Date**: 2026-12-27 | **Spec**: [spec.md](spec.md)

## Summary

* **Motor:** `config.json` com um leitor preferido (B2) e um reserva (o atual), cada um com α, β e limiar próprios. Uma função
  nova escolhe o leitor antes da conferência de integridade.
* **Backend:** o limiar de "Linhas para conferir" passa a vir do resultado do motor.
* **Frontend:** seção de crédito na tela "Sobre" e a Leitura 0.6 atualizada.
* **`document-intelligence/`:** scripts para instalar o arquivo, calibrar o limiar e conferir a paridade.

Sem dependência nova, sem migração e sem mudança na API.

## Technical Context

* **Linguagens:** Python 3.13 (motor e backend), Vue 3 com TypeScript.
* **Arquivo novo:** `motor/models/leitorum-leitor-b2.onnx` (21 MB, fora do Git), copiado de `D:\Leitorum-DI\modelos\exp-066\onnx\`.
* **Máquina de referência:** i5-8265U, 8 GB, Windows 11. As medidas esperam ≥ 1,5 GB livres.

## Constitution Check

| Princípio | Situação |
| :--- | :--- |
| Proteção do acervo | OK: dados fictícios e páginas sintéticas; nenhum texto lido em log; banco em `tmp_path`. |
| Banco ativo | Não tocado; sem migração. |
| Licenças | BFL e BRESSAY autorizados pelos autores em 2026-12-12; GNHK CC BY 4.0; PP-OCRv6 Apache-2.0. Citação na documentação e no "Sobre". |
| Escopo do `document-intelligence/` | O motor muda por esta feature; o subprojeto só ganha scripts e a linha no `CLAUDE.md`. |
| 1 feature = 1 commit | `feature — leitor novo de manuscritos na digitalização`. |

## Design

### `config.json`

```json
"reader": {
  "file": "models/leitorum-leitor-b2.onnx",
  "sha256": "1b593fea9e7101feb84238e1e26d922cfd11c5bb05d68cb6948dca9a502b4e2e",
  "name": "Leitorum B2 (PP-OCRv6 small ajustado)",
  "license": "base Apache-2.0; ajuste com BFL e BRESSAY, uso não comercial autorizado pelos autores; GNHK CC BY 4.0",
  "license_status": "VERIFIED",
  "alpha": 0.3, "beta": 2.0, "low_confidence": 0.8
},
"reader_fallback": {
  "file": null, "sha256": "6f327246…", "name": "PP-OCRv6 small",
  "license": "Apache-2.0", "license_status": "VERIFIED",
  "alpha": 0.5, "beta": 3.0, "low_confidence": 0.75
}
```

`language_model` guarda os modelos e a largura do feixe. O `alpha` e o `beta` dele, e o `low_confidence` da raiz, continuam
valendo como padrão para um leitor que não traga os próprios. Assim, um `config.json` antigo funciona sem mudança.

### Escolha do leitor (`pipeline.py`)

1. `resolve_reader(config)` devolve uma cópia da configuração com o leitor escolhido e os parâmetros dele.
2. O reserva só entra se o arquivo preferido não existir **e** o bloco `reader_fallback` existir.
3. `verify`, `describe` e `PagePipeline` usam a configuração resolvida. A conferência de SHA-256 e licença não muda.
4. O resultado ganha `low_confidence` na raiz. O campo é opcional, então o esquema continua `leitorum-motor/1`.

### Backend

`to_preview` usa o `low_confidence` do resultado quando for um número entre 0 e 1; senão, `low_confidence_threshold()`.

### Limiar

`calibrar.py` usa as probabilidades já gravadas da validação do EXP-066, com a confiança do caminho guloso, como no motor. Ele
aplica a regra do FR-005 e mostra a fração marcada e o CER das marcadas e das demais. O teste não é usado para escolher.

### Scripts (`document-intelligence/experiments/EXP-066-…/harness/`)

* `instalar_leitor.py <pasta do motor>`: copia o ONNX por arquivo temporário e confere o SHA-256.
* `calibrar.py`: o limiar.
* `paridade.py <pasta do motor>`: o mesmo método da spec 124, contra `leituras.json` (`B2-s1234/g` e `/d`).

### Tela "Sobre" e versões

* Seção "Leitura de manuscritos", depois de "Biblioteca aberta": o que o leitor faz, que roda no computador do Leitorum, as
  quatro citações e a nota de uso sem fins comerciais. As referências completas são conferidas na fonte antes de entrar.
* Leitura 0.6: números do EXP-066, passos 3 e 4 concluídos, um passo novo para a troca no site e a meta de 5 % em aberto.
* Versão `0.14.0-alpha.8`, ou a seguinte se outra entrega usar esse número antes.

### Entrada no ar

O código entra com o commit. No serviço, a ordem é: copiar o ONNX, rodar `check`, gerar o frontend e reiniciar. O reinício pede
um PowerShell de administrador, e por isso fica com o usuário.

## Riscos

| Risco | Tratamento |
| :--- | :--- |
| O arquivo some da máquina e o site volta ao leitor antigo sem ninguém notar | O bloco `engine` e o `check` dizem qual leitor está em uso; o quickstart traz o comando. |
| A confiança do B2 é alta demais e o limiar marca quase nada | A calibração mostra a fração marcada. Se nenhum valor até 0,95 marcar ao menos 5 % das linhas, o quickstart registra e o usuário decide. |
| O leitor melhora por linha, mas não na página | SC-005. Se piorar, a feature para antes do commit. |
| Os modelos de língua foram gerados para o leitor antigo | Alfabeto idêntico, conferido na carga; o EXP-066 mediu com o mesmo par. |
| Outra sessão mexe nas mesmas telas (roadmap 0.14) | Rebase no `main` antes do commit; as mudanças no frontend são pequenas. |
