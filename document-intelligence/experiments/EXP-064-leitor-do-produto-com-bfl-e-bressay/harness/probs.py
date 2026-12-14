"""EXP-064 — probabilidades por coluna, podadas como no EXP-059, de um leitor exportado (ONNX,
SHA-256 conferido contra ``export.json``), com o preparo do motor, nos conjuntos do EXP-059 (BRESSAY
val 500, GNHK val 500, BRESSAY 2.000, GNHK 1.918, autor 62) e no LdoD 1.165 do EXP-063. Grava só no
D:. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python probs.py R1p`` (ou ``R1p-s4321``, ``B1``, ``B1-s4321``)
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
WORK = Path("D:/Leitorum-DI/trabalho/exp-064")
MODELS = Path("D:/Leitorum-DI/modelos/exp-064")
LDOD = Path("D:/Leitorum-DI/trabalho/exp-063/conjuntos.json")
EXPORT = HERE.parent / "export.json"


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str] | None = None) -> int:
    import cv2
    import onnxruntime as ort

    cond = (argv if argv is not None else sys.argv[1:])[0]
    sys.stdout.reconfigure(encoding="utf-8")
    p59 = _load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    onnx_path = MODELS / "onnx" / f"{cond}.onnx"
    digest = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    if digest != json.loads(EXPORT.read_text("utf-8"))[cond]["onnx_sha256"]:
        raise SystemExit(f"SHA-256 do ONNX não confere: {digest}")
    out_dir = WORK / f"probs-{cond}"
    out_dir.mkdir(parents=True, exist_ok=True)
    p59.ev.wait_ram(1.5e9)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(onnx_path), options, providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta().custom_metadata_map
    characters = ["blank", *meta["character"].splitlines(), " "]
    if characters != json.loads((p59.WORK / "probs" / "characters.json").read_text("utf-8")):
        raise SystemExit("o alfabeto difere do leitor do site")
    extra = int(json.loads((p59.MOTOR / "config.json").read_text("utf-8")).get("right_margin", 640))
    name_in = session.get_inputs()[0].name
    info_path = out_dir / "probs-info.json"
    info = json.loads(info_path.read_text("utf-8")) if info_path.is_file() else {}
    info.update(onnx_sha256=digest, margem=extra)
    sets = p59.sets()
    sets["ldod"] = json.loads(LDOD.read_text("utf-8"))["ldod"]
    for name, items in sets.items():
        path = out_dir / f"{name}.json"
        if path.is_file():
            print(name, "já feito", flush=True)
            continue
        p59.ev.wait_ram(1.5e9)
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
        info[name] = {
            "linhas": len(rows),
            "cer_guloso": round(edits / max(1, chars), 4),
            "poda_mudou": mismatches,
        }
        print(name, json.dumps(info[name]), flush=True)
        if mismatches:
            raise SystemExit("a poda mudou a leitura gulosa")
        path.write_text(json.dumps(rows, ensure_ascii=False), "utf-8")
        info_path.write_text(json.dumps(info, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
