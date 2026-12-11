"""Feature 124 do Leitorum (SC-001/SC-002): o código do motor, com os ``.lm.gz`` exportados, repete
as leituras do EXP-059 linha por linha nos três conjuntos de teste.

Para cada linha: preparo e ONNX do motor; guloso do motor (tem de dar o G0 do experimento); poda das
colunas e escolha por linha do motor (tem de dar o Dp). Imprime só contagens. Ambiente do EXP-014
(``envs/ft``).

Uso: ``python paridade.py <pasta do motor>``
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import cv2

WORK = Path("D:/Leitorum-DI/trabalho/exp-059")
HERE = Path(__file__).resolve().parent
SETS = ("bressay", "gnhk", "autor")


def main() -> int:
    import onnxruntime as ort

    sys.stdout.reconfigure(encoding="utf-8")
    motor_dir = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(motor_dir))
    from leitorum_motor import lm, pipeline

    spec = importlib.util.spec_from_file_location("exp059_probs_paridade", HERE / "probs.py")
    probs_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probs_mod)
    ev = probs_mod.ev

    config = pipeline.load_config(motor_dir / "config.json")
    # o ambiente ``ft`` não tem o rapidocr, de que o ``verify`` do motor precisa para achar o ONNX
    # embutido: o leitor é o mesmo arquivo do ``probs.py``, conferido pelo SHA-256 do config
    reader = probs_mod.ONNX
    if pipeline.sha256(reader) != config["reader"]["sha256"]:
        raise SystemExit("SHA-256 do leitor não confere")
    for _, path, entry in pipeline.language_model_paths(config):
        if pipeline.sha256(path) != entry["sha256"]:
            raise SystemExit(f"SHA-256 não confere: {path.name}")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(reader), options, providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta().custom_metadata_map
    characters = ["blank", *meta["character"].splitlines(), " "]
    extra = int(config.get("right_margin", 640))
    block = config["language_model"]
    size = lm.alphabet_size(characters)
    lms = {key: lm.load(path, size) for key, path, _ in pipeline.language_model_paths(config)}
    name_in = session.get_inputs()[0].name

    test = json.loads((WORK / "teste.json").read_text("utf-8"))
    items = probs_mod.sets()
    out = {}
    for name in SETS:
        greedy_ref = {r["id"]: r["hyp"] for r in test["G0"][name]}
        lm_ref = {r["id"]: r["hyp"] for r in test["Dp"][name]}
        counts = {"linhas": 0, "guloso_diferente": 0, "dp_diferente": 0}
        for item in items[name]:
            image = pipeline.prepare_line(cv2.imread(item["image"], cv2.IMREAD_COLOR))
            probs = session.run(None, {name_in: pipeline.rec_input(image, extra)})[0][0]
            greedy, _ = pipeline.ctc_greedy(probs, characters)
            frames = pipeline.prune_columns(probs, characters)
            text, _ = lm.select(frames, lms, block["alpha"], block["beta"], block["width"])
            counts["linhas"] += 1
            counts["guloso_diferente"] += ev.norm(greedy) != greedy_ref[item["id"]]
            counts["dp_diferente"] += ev.norm(text) != lm_ref[item["id"]]
        out[name] = counts
        print(name, json.dumps(counts), flush=True)
    (WORK / "paridade-motor.json").write_text(json.dumps(out, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
