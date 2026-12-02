"""EXP-051 — lê as 62 linhas do autor e o BRESSAY teste com o R1 (EXP-048), com a mesma ordem e os
mesmos lotes do ``measure`` do EXP-031P, e grava as leituras só em
``D:/Leitorum-DI/trabalho/exp-051`` (fora do Git). Imprime só o CER recalculado de cada
conjunto. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python read.py``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

SETS = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
MODEL = Path("D:/Leitorum-DI/modelos/exp-048/R1.pt")
WORK = Path("D:/Leitorum-DI/trabalho/exp-051")

_EVAL = Path(__file__).resolve().parents[2] / "EXP-031P-quais-fontes-ajudam/harness/evaluate.py"
_spec = importlib.util.spec_from_file_location("exp031p_evaluate", _EVAL)
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)


def read(model, characters, items) -> list[dict]:
    """O laço do ``measure`` do EXP-031P, guardando a leitura de cada linha."""
    model.eval()
    for item in items:
        h, w = ev.cv2.imread(item["image"], ev.cv2.IMREAD_GRAYSCALE).shape[:2]
        item["width"] = 48 * w / max(1, h)
    order = sorted(range(len(items)), key=lambda i: items[i]["width"])
    rows = []
    with ev.torch.no_grad():
        for start in range(0, len(order), 16):
            chunk = [items[i] for i in order[start : start + 16]]
            for item, text in zip(
                chunk, ev.decode(model(ev.tensors(chunk, 640)), characters), strict=True
            ):
                rows.append({"id": item["id"], "ref": ev.norm(item["text"]), "hyp": ev.norm(text)})
    return rows


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ev.torch.set_num_threads(4)
    WORK.mkdir(parents=True, exist_ok=True)
    ev.wait_ram(1.5e9)
    model, characters = ev.load()
    model.load_state_dict(ev.torch.load(MODEL, weights_only=True))
    ev.freeze_batchnorm(model)
    out = {}
    for name in ("autor", "bressay"):
        items = json.loads((SETS / f"{name}.json").read_text(encoding="utf-8"))
        out[name] = read(model, characters, items)
        chars = sum(len(r["ref"]) for r in out[name])
        edits = sum(ev.align(r["ref"], r["hyp"])[0] for r in out[name])
        print(name, len(out[name]), "linhas, CER", round(edits / max(1, chars), 4), flush=True)
    (WORK / "leituras.json").write_text(json.dumps(out, ensure_ascii=False), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
