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
5. leitura com o **B2** (PP-OCRv6 small ajustado, feature 140) e margem de 640 px;
6. decodificação com **modelo de língua** (feature 124): busca em feixe (8) com um modelo de caracteres em
   português e outro em inglês, ficando, linha a linha, a leitura de maior pontuação;
7. ordem de leitura.

Não há correção lexical. Na validação da feature 086, o motor produziu **o mesmo texto em 100 % das 458 linhas**
das 15 páginas do EXP-022. Levou ~7 s por página com os modelos carregados e ~12 s contando o carregamento.

**Qualidade** (erro por caractere, linha a linha, com o modelo de língua; EXP-066 do `document-intelligence/`): o B2
erra 7,2 % nas redações do BRESSAY (o leitor anterior, 21,1 %) e 11,7 % no inglês fotografado do GNHK (12,5 %). O
treino usou redações do mesmo tipo; em caderno pessoal o erro é bem maior. O texto é sempre um rascunho a revisar.

## Leitor B2 e leitor de reserva (feature 140)

O arquivo `models/leitorum-leitor-b2.onnx` (21 MB) **não está no Git**: os pesos ainda não são distribuídos. Para
instalar a partir da cópia local do D:, na raiz do repositório:

```powershell
document-intelligence\.venv\Scripts\python document-intelligence\experiments\EXP-066-leitor-com-todos-os-dados-aprovados\harness\instalar_leitor.py caderno-leitura-0.1\motor
```

* **Sem o arquivo**, o motor usa o `reader_fallback` do `config.json`, que é o leitor anterior. O `check` diz qual
  leitor está em uso.
* **Arquivo alterado ou licença não verificada:** código 3. O motor não troca de leitor em silêncio.
* **Voltar ao leitor anterior:** copiar o conteúdo de `reader_fallback` para `reader`.

### Dados e citações

O B2 parte do PP-OCRv6 small ([PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), Apache-2.0) e foi ajustado com três
bases. Os autores da BFL e do BRESSAY autorizaram, em 2026-12-12, o uso no Leitorum **sem fins comerciais**, sem
redistribuir imagens nem transcrições e com citação aqui e na tela "Sobre":

* Neto, A. F. S.; Bezerra, B. L. D.; Araújo, S. S.; Souza, W. M. A. S.; Alves, K. F.; Oliveira, M. F.; Lins, S. V. S.;
  Hazin, H. J. F.; Rocha, P. H. V.; Toselli, A. H. **BRESSAY: A Brazilian Portuguese Dataset for Offline Handwritten
  Text Recognition.** ICDAR 2024, p. 315–333. [doi:10.1007/978-3-031-70536-6_19](https://doi.org/10.1007/978-3-031-70536-6_19)
* Freitas, C.; Oliveira, L. S.; Sabourin, R.; Bortolozzi, F. **Brazilian Forensic Letter Database.** 11th International
  Workshop on Frontiers on Handwriting Recognition (IWFHR-11), Montreal, 2008.
  [Página da base](https://web.inf.ufpr.br/vri/databases/brazilian-forensic-letter-database/)
* Lee, A. W. C.; Chung, J.; Lee, M. **GNHK: A Dataset for English Handwriting in the Wild.** ICDAR 2021, p. 399–412.
  CC BY 4.0. [doi:10.1007/978-3-030-86337-1_27](https://doi.org/10.1007/978-3-030-86337-1_27)

## Modelo de língua (feature 124)

* **Arquivos:** `models/ptpd.lm.gz` e `models/enpd.lm.gz`, formato `leitorum-lm/1` (texto UTF-8 em gzip:
  cabeçalho e uma linha `n-grama<TAB>contagem` por n-grama; sem pickle nem código), conferidos por SHA-256
  como os ONNX. Procedência em `models/leitorum-lm-procedencia.json`: título, revisão e marca de licença de
  cada página usada, sem o texto.
* **Texto:** só domínio público, do Wikisource em português (291 páginas, 2,2 M de caracteres) e em inglês
  (495 páginas, 3,8 M), filtrado pelas marcas de licença de cada página ou obra.
* **Parâmetros:** feixe 8; α e β são de cada leitor no `config.json` (B2: 0,3 e 2, do EXP-066; reserva: 0,5 e 3, do
  EXP-059). Mudá-los pede outra medida no `document-intelligence/`.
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
2. Em `config.json`, atualize o bloco `reader`: `file`, `sha256`, `name`, `license` e `license_status`.
3. Meça `alpha`, `beta` e `low_confidence` do leitor novo e grave os três no mesmo bloco.
4. Os modelos de língua valem para o alfabeto do leitor (18.710 símbolos). Com outro alfabeto, o motor
   recusa a leitura por integridade: exporte os modelos de novo ou tire o bloco `language_model`.

Frontend e API não mudam.

**Regra de licença:** o motor só carrega leitores com `license_status: "VERIFIED"`. Modelos treinados com dados
de licença não verificada são recusados. O B2 é aceito porque todas as linhas do treino dele têm licença aberta ou
autorização dos autores.

## Limiar de baixa confiança

`low_confidence`, no bloco de cada leitor, define quais linhas aparecem em "Linhas para conferir". O motor devolve o
valor do leitor usado. O do B2 (0,80) foi calibrado na feature 140 (`specs/140-leitor-novo-no-motor/quickstart.md`), e o
do reserva (0,75), na 086.
