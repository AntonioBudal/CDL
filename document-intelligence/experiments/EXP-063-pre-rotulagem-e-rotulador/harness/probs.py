"""EXP-063 — probabilidades por coluna, podadas como no EXP-059, do leitor do site (ONNX do motor,
SHA-256 conferido) e do E1 s4321 (ONNX do EXP-061, SHA-256 conferido) nos conjuntos novos
(``conjuntos.json``). Mesmo preparo do motor. Grava só no D:. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python probs.py``
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
WORK = Path("D:/Leitorum-DI/trabalho/exp-063")
E1_ONNX = Path("D:/Leitorum-DI/trabalho/exp-061/onnx/E1-s4321.onnx")
E1_EXPORT = EXPERIMENTS / "EXP-061-leitor-approved-com-modelo-de-lingua/export.json"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    import cv2
    import onnxruntime as ort

    sys.stdout.reconfigure(encoding="utf-8")
    p59 = _load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    config = json.loads((p59.MOTOR / "config.json").read_text("utf-8"))
    readers = {
        "site": (p59.ONNX, config["reader"]["sha256"]),
        "e1": (E1_ONNX, json.loads(E1_EXPORT.read_text("utf-8"))["s4321"]["onnx_sha256"]),
    }
    site_characters = json.loads((p59.WORK / "probs" / "characters.json").read_text("utf-8"))
    extra = int(config.get("right_margin", 640))
    sets = json.loads((WORK / "conjuntos.json").read_text("utf-8"))
    info_path = WORK / "probs-info.json"
    info = json.loads(info_path.read_text("utf-8")) if info_path.is_file() else {}
    for reader, (onnx_path, expected) in readers.items():
        digest = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
        if digest != expected:
            raise SystemExit(f"{reader}: SHA-256 não confere ({digest})")
        out_dir = WORK / f"probs-{reader}"
        out_dir.mkdir(parents=True, exist_ok=True)
        p59.ev.wait_ram(1.5e9)
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        session = ort.InferenceSession(str(onnx_path), options, providers=["CPUExecutionProvider"])
        meta = session.get_modelmeta().custom_metadata_map
        characters = ["blank", *meta["character"].splitlines(), " "]
        if characters != site_characters:
            raise SystemExit(f"{reader}: alfabeto diferente do leitor do site")
        name_in = session.get_inputs()[0].name
        for name, items in sets.items():
            path = out_dir / f"{name}.json"
            if path.is_file():
                print(reader, name, "já feito", flush=True)
                continue
            rows, mismatches, chars, edits = [], 0, 0, 0
            for item in items:
                image = p59.site.prepare_line(cv2.imread(item["image"], cv2.IMREAD_COLOR))
                probs = session.run(None, {name_in: p59.site.rec_input(image, extra)})[0][0]
                text, _ = p59.site.ctc_greedy(probs, characters)
                frames = p59.prune(probs)
                mismatches += p59.beam.greedy(p59.as_beam_frames(frames, characters)) != text
                ref = p59.ev.norm(item["text"])
                rows.append({"id": item["id"], "ref": ref, "frames": frames})
                chars += len(ref)
                edits += p59.ev.align(ref, p59.ev.norm(text))[0]
            info[f"{reader}/{name}"] = {
                "linhas": len(rows),
                "cer_guloso": round(edits / max(1, chars), 4),
                "poda_mudou": mismatches,
                "sha256": digest,
            }
            print(reader, name, json.dumps(info[f"{reader}/{name}"]), flush=True)
            if mismatches:
                raise SystemExit("a poda mudou a leitura gulosa")
            path.write_text(json.dumps(rows, ensure_ascii=False), "utf-8")
            info_path.write_text(json.dumps(info, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
