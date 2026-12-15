"""EXP-065 — probabilidades do B1 (ONNX do EXP-064, SHA-256 conferido) no desenvolvimento do
BRESSAY, com o preparo e a poda do EXP-059. Grava só no D:. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python probs_dev.py B1`` (ou ``B1-s4321``)
"""

from __future__ import annotations

import hashlib
import json
import sys

from comum import EXPERIMENTS, EXPORT064, MODELS064, WORK, load, read_json, write_json


def main(argv: list[str] | None = None) -> int:
    import cv2
    import onnxruntime as ort

    cond = (argv if argv is not None else sys.argv[1:])[0]
    sys.stdout.reconfigure(encoding="utf-8")
    p59 = load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    onnx_path = MODELS064 / "onnx" / f"{cond}.onnx"
    digest = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    if digest != read_json(EXPORT064)[cond]["onnx_sha256"]:
        raise SystemExit(f"SHA-256 do ONNX não confere: {digest}")
    out = WORK / f"probs-{cond}" / "dev.json"
    if out.is_file():
        print(cond, "já feito")
        return 0
    p59.ev.wait_ram(1.5e9)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(onnx_path), options, providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta().custom_metadata_map
    characters = ["blank", *meta["character"].splitlines(), " "]
    if characters != read_json(p59.WORK / "probs" / "characters.json"):
        raise SystemExit("o alfabeto difere do leitor do site")
    extra = int(read_json(p59.MOTOR / "config.json").get("right_margin", 640))
    name_in = session.get_inputs()[0].name
    rows, mismatches, chars, edits = [], 0, 0, 0
    for n, item in enumerate(read_json(WORK / "dev.json")):
        if n % 500 == 0:
            p59.ev.wait_ram(1.5e9)
        image = p59.site.prepare_line(cv2.imread(item["image"], cv2.IMREAD_COLOR))
        probs = session.run(None, {name_in: p59.site.rec_input(image, extra)})[0][0]
        text, _ = p59.site.ctc_greedy(probs, characters)
        frames = p59.prune(probs)
        mismatches += p59.beam.greedy(p59.as_beam_frames(frames, characters)) != text
        ref = p59.ev.norm(item["text"])
        rows.append({"id": item["id"], "ref": ref, "frames": frames})
        chars += len(ref)
        edits += p59.ev.align(ref, p59.ev.norm(text))[0]
    if mismatches:
        raise SystemExit("a poda mudou a leitura gulosa")
    write_json(out, rows, indent=None)
    cer = round(edits / max(1, chars), 4)
    info = {"linhas": len(rows), "cer_guloso": cer, "onnx_sha256": digest}
    write_json(WORK / f"probs-{cond}" / "dev-info.json", info)
    print(cond, json.dumps(info))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
