"""Feature 140 do Leitorum (SC-001): o código do motor com o B2 repete as leituras do EXP-066,
linha por linha, nas 3.980 linhas de teste. Mesmo método do EXP-059: preparo, ONNX, guloso, poda
e escolha por linha do motor, com os parâmetros do ``config.json``. Imprime só contagens.

Ambiente do EXP-014 (``envs/ft``). Uso: ``python paridade.py <pasta do motor>``
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from base import EXPERIMENTS, WORK, load, read_json, write_json

SETS = ("bressay", "gnhk", "autor")


def main() -> int:
    import cv2
    import onnxruntime as ort

    sys.stdout.reconfigure(encoding="utf-8")
    motor_dir = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(motor_dir))
    from leitorum_motor import lm, pipeline

    p59 = load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    p59.ev.wait_ram(1.0e9)
    config = pipeline.load_config(motor_dir / "config.json")
    # o ambiente ``ft`` não tem o rapidocr, que o ``verify`` usa para achar o detector
    reader = motor_dir / config["reader"]["file"]
    if pipeline.sha256(reader) != config["reader"]["sha256"]:
        raise SystemExit("SHA-256 do leitor não confere")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(reader), options, providers=["CPUExecutionProvider"])
    characters = [
        "blank",
        *session.get_modelmeta().custom_metadata_map["character"].splitlines(),
        " ",
    ]
    extra = int(config.get("right_margin", 640))
    block = config["language_model"]
    size = lm.alphabet_size(characters)
    lms = {key: lm.load(path, size) for key, path, _ in pipeline.language_model_paths(config)}
    name_in = session.get_inputs()[0].name
    reference = read_json(WORK / "leituras.json")
    items = p59.sets()
    out = {}
    for name in SETS:
        greedy_ref = {r["id"]: r["hyp"] for r in reference["B2-s1234/g"][name]}
        lm_ref = {r["id"]: r["hyp"] for r in reference["B2-s1234/d"][name]}
        counts = {"linhas": 0, "guloso_diferente": 0, "leitura_diferente": 0}
        for item in items[name]:
            image = pipeline.prepare_line(cv2.imread(item["image"], cv2.IMREAD_COLOR))
            probs = session.run(None, {name_in: pipeline.rec_input(image, extra)})[0][0]
            greedy, _ = pipeline.ctc_greedy(probs, characters)
            frames = pipeline.prune_columns(probs, characters)
            text, _ = lm.select(frames, lms, block["alpha"], block["beta"], block["width"])
            counts["linhas"] += 1
            counts["guloso_diferente"] += p59.ev.norm(greedy) != greedy_ref[item["id"]]
            counts["leitura_diferente"] += p59.ev.norm(text) != lm_ref[item["id"]]
        out[name] = counts
        print(name, json.dumps(counts), flush=True)
    write_json(WORK / "paridade-motor.json", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
