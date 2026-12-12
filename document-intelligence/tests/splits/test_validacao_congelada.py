"""As validações congeladas no EXP-062 não mudam: BRESSAY val 500 e GNHK val 500.

O manifesto guarda só ids e SHA-256 das imagens (as imagens ficam no D:, fora do Git). Mudar uma
validação pede um manifesto novo (``validacao-v2.json``), nunca editar este.
"""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "splits" / "validacao-v1.json"
MANIFEST_SHA256 = "40d99fa9296a1c913977894cb9746a284380ede4a481f928edfb434d24dd02a0"


def test_manifest_is_unchanged():
    content = MANIFEST.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(content).hexdigest() == MANIFEST_SHA256


def test_manifest_shape():
    manifest = json.loads(MANIFEST.read_text("utf-8"))
    assert manifest["linhas"] == {"bressay_val": 500, "gnhk_val": 500}
    assert manifest["testes_conferidos"]["sobreposicao"] == 0
    hashes = [e["sha256"] for s in manifest["conjuntos"].values() for e in s]
    assert len(hashes) == len(set(hashes)) == 1000
    assert all(set(e) == {"id", "sha256"} for s in manifest["conjuntos"].values() for e in s)
