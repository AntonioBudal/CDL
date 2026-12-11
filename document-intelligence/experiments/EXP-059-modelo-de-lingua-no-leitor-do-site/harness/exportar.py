"""EXP-059 → feature 124 do Leitorum: exporta PTPD e ENPD para o formato ``leitorum-lm/1`` do motor,
com a procedência (título, revisão e marcas de licença de cada página usada; sem texto)
e os SHA-256.

Usa o ``dump``/``load`` do próprio motor (``caderno-leitura-0.1/motor/leitorum_motor/lm.py``) e
confere que o modelo relido tem as mesmas contagens do modelo do experimento.
Ambiente do subprojeto.

Uso: ``python exportar.py <pasta motor/models>``
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
run = importlib.util.spec_from_file_location("exp059_run_exportar", HERE / "run.py")
run059 = importlib.util.module_from_spec(run)
sys.modules["exp059_run_exportar"] = run059
run.loader.exec_module(run059)

NAMES = {"PTPD": "ptpd.lm.gz", "ENPD": "enpd.lm.gz"}
SOURCES = {"PTPD": "https://pt.wikisource.org", "ENPD": "https://en.wikisource.org"}


def motor_lm(models_dir: Path):
    path = models_dir.parent / "leitorum_motor" / "lm.py"
    spec = importlib.util.spec_from_file_location("motor_lm_exportar", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pages_used(name: str, needle_list) -> list[dict]:
    """As páginas que entraram no modelo, na mesma regra do ``run._texts``."""
    if name == "PTPD":
        licences = json.loads((run059.WORK / "corpus" / "L1-categorias.json").read_text("utf-8"))
        source = run059.EXP057_WORK / "corpus" / "L1.jsonl"
    else:
        licences = None
        source = run059.WORK / "corpus" / "ENPD.jsonl"
    out = []
    for raw in source.read_text("utf-8").splitlines():
        page = json.loads(raw)
        if licences is not None:
            marks = licences[page["title"]]["licenca"]
            if not marks:
                continue
        else:
            marks = page["licenca"]
        if run059.r057.corpus.contaminated(" ".join(page["text"].split()), needle_list):
            continue
        out.append({"titulo": page["title"], "revisao": page.get("revid"), "licenca": marks})
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    models_dir = Path(sys.argv[1]).resolve()
    models_dir.mkdir(parents=True, exist_ok=True)
    motor = motor_lm(models_dir)
    characters = run059._characters()
    size = motor.alphabet_size(characters)
    needle_list = run059._needles()
    provenance = {
        "formato": motor.FORMAT,
        "origem": "document-intelligence EXP-059 (2026-12-10)",
        "licenca": "domínio público (marcas de licença do Wikisource por página ou obra-mãe)",
        "modelos": {},
    }
    summary = {}
    for name, filename in NAMES.items():
        model = run059.load_lm(name)
        if len(model.alphabet) != size:
            raise SystemExit(f"{name}: alfabeto {len(model.alphabet)} difere do leitor ({size})")
        target = models_dir / filename
        motor.dump(target, model.order, size, model.counts)
        reloaded = motor.load(target, size)
        if reloaded.counts != model.counts or reloaded.stats != model.stats:
            raise SystemExit(f"{name}: o modelo relido difere do experimento")
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        pages = pages_used(name, needle_list)
        provenance["modelos"][filename] = {
            "nome": name,
            "fonte": SOURCES[name],
            "sha256": digest,
            "ordem": model.order,
            "ngramas": len(model.counts),
            "paginas": pages,
        }
        summary[name] = {
            "arquivo": filename,
            "sha256": digest,
            "mb": round(target.stat().st_size / 1e6, 2),
            "ngramas": len(model.counts),
            "paginas": len(pages),
        }
        print(name, json.dumps(summary[name]), flush=True)
    (models_dir / "leitorum-lm-procedencia.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=1), "utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
