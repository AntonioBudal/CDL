# Motor de leitura — Digitalizar Caderno

Lê a foto de uma página manuscrita e devolve o texto por linha, em ordem de leitura, com a confiança de cada uma.
É usado pela tela `/digitalizar` (feature 086). Roda **no próprio computador**, sem rede, num processo à parte
aberto pelo backend a cada página.

## Instalação (opcional)

```powershell
py -3.13 instalar.py --motor
motor\.venv\Scripts\python -I -m leitorum_motor check
```

Sem o motor, o Leitorum funciona normalmente e `/digitalizar` informa que a digitalização está indisponível.
O ambiente `motor/.venv` (~260 MB) fica só dentro desta pasta. Nada é instalado no sistema.

## Como funciona

Pipeline do ADR-008 do subprojeto `document-intelligence/`, promovido sem mudança de lógica do EXP-019:

1. detecção de linhas PP-OCRv6 small;
2. fusão de fragmentos (parâmetros do EXP-008);
3. escala automática da página (linhas perto de 80 px);
4. recorte desentortado;
5. leitura PP-OCRv6 small com margem de 640 px;
6. decodificação com **modelo de língua** (feature 124): busca em feixe (8) com um modelo de caracteres em
   português e outro em inglês, ficando, linha a linha, a leitura de maior pontuação;
7. ordem de leitura.

Não há correção lexical. Na validação da feature 086, o motor produziu **o mesmo texto em 100 % das 458 linhas**
das 15 páginas do EXP-022. Levou ~7 s por página com os modelos carregados e ~12 s contando o carregamento.

**Qualidade:** em manuscrito português, este leitor erra cerca de 1 em cada 4 caracteres pela leitura gulosa
(BRESSAY, 2.000 linhas: 29,3 %) e cerca de 1 em cada 5 com o modelo de língua (21,1 %); em inglês fotografado,
15,1 % → 12,5 % (EXP-059 do `document-intelligence/`). O texto é sempre apresentado como rascunho a revisar.

## Modelo de língua (feature 124)

* **Arquivos:** `models/ptpd.lm.gz` e `models/enpd.lm.gz`, formato `leitorum-lm/1` (texto UTF-8 em gzip:
  cabeçalho e uma linha `n-grama<TAB>contagem` por n-grama; sem pickle nem código), conferidos por SHA-256
  como os ONNX. Procedência em `models/leitorum-lm-procedencia.json`: título, revisão e marca de licença de
  cada página usada, sem o texto.
* **Texto:** só domínio público, do Wikisource em português (291 páginas, 2,2 M de caracteres) e em inglês
  (495 páginas, 3,8 M), filtrado pelas marcas de licença de cada página ou obra.
* **Parâmetros:** α 0,5, β 3, feixe 8 (`config.json`, bloco `language_model`), escolhidos na validação do
  EXP-059. Mudá-los pede outra medida no `document-intelligence/`.
* **Confiança:** continua a do caminho guloso, para o limiar `low_confidence` não mudar de calibração.
* **Desligar:** tirar o bloco `language_model` do `config.json`; a leitura volta a ser a gulosa.
* **Regenerar:** `document-intelligence/experiments/EXP-059-…/harness/exportar.py` grava os mesmos arquivos
  (o gzip sai sem data, então o SHA-256 se repete).

## Linha de comando

Contrato completo em `specs/086-digitalizar-caderno-estudo/contracts/motor-cli.contract.md`.

| Comando | Resultado |
| :--- | :--- |
| `check [--config]` | código 0 se bibliotecas, modelos (SHA-256) e licença do leitor conferem; 3 se não |
| `read --image <png> --out <json> [--config]` | grava o resultado `leitorum-motor/1`; código 2 para imagem ilegível, 3 para integridade |

## Trocar o leitor

1. Coloque o novo modelo ONNX em `motor/models/`.
2. Em `config.json`, atualize `reader.file`, `reader.sha256`, `reader.name`, `reader.license` e
   `reader.license_status`.
3. Ajuste `low_confidence` se o novo leitor tiver outra escala de confiança.
4. Os modelos de língua valem para o alfabeto do leitor (18.710 símbolos). Com outro alfabeto, o motor
   recusa a leitura por integridade: exporte os modelos de novo ou tire o bloco `language_model`. α e β
   também foram escolhidos para este leitor.

Frontend e API não mudam.

**Regra de licença:** o motor só carrega leitores com `license_status: "VERIFIED"`. Modelos treinados com dados
de licença não verificada, como o leitor ajustado no BRESSAY dos experimentos, são recusados.

## Limiar de baixa confiança

`low_confidence` em `config.json` define quais linhas aparecem em "Linhas para conferir". O valor foi calibrado
na feature 086; os números estão em `specs/086-digitalizar-caderno-estudo/quickstart.md`.
