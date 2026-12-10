"""EXP-059 — probabilidades do **leitor do site** (PP-OCRv6 small, o ONNX do motor, conferido pelo
SHA-256 do ``config.json``) por coluna, podadas como no EXP-057, em cinco conjuntos: BRESSAY
validação (o sorteio do EXP-057), GNHK validação (``sets.py``), BRESSAY teste e GNHK teste (medida
do EXP-031P) e autor (A2 do EXP-052).

Uma linha por vez, com o preparo do motor (``site_reader``). Confere, linha por linha, que o guloso
sobre as colunas podadas é igual ao guloso do motor sobre a saída inteira. Grava só em
``D:/Leitorum-DI/trabalho/exp-059/probs`` (fora do Git). Ambiente do EXP-014 (``envs/ft``).

Uso: ``python probs.py``
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
from pathlib import Path

import cv2
import numpy as np

WORK = Path("D:/Leitorum-DI/trabalho/exp-059")
MOTOR = Path("C:/Users/User/caderno/caderno-leitura-0.1/motor")
ONNX = MOTOR / ".venv/Lib/site-packages/rapidocr/models/PP-OCRv6_rec_small.onnx"
DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
VAL = DI_MAIN / "dataset/processed/exp-014/val.json"
MEASURE = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
AUTHOR = Path("D:/Leitorum-DI/trabalho/exp-052/A2/autor.json")
VAL_SIZE, VAL_SEED = 500, "exp-057"
MASS, MAX_CHARS = 0.999, 10

HERE = Path(__file__).resolve().parent


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


site = _load(HERE / "site_reader.py", "exp059_site")
beam = _load(HERE.parents[1] / "EXP-057-modelo-de-lingua-na-decodificacao/harness/beam.py", "b57")
ev = _load(HERE.parents[1] / "EXP-031P-quais-fontes-ajudam/harness/evaluate.py", "ev031p")


def sets() -> dict[str, list[dict]]:
    val = json.loads(VAL.read_text("utf-8"))
    picks = sorted(random.Random(VAL_SEED).sample(range(len(val)), VAL_SIZE))
    val = [{**val[i], "image": str(DI_MAIN / val[i]["image"])} for i in picks]
    return {
        "autor": json.loads(AUTHOR.read_text("utf-8")),
        "validacao": val,
        "validacao_gnhk": json.loads((WORK / "validacao-gnhk.json").read_text("utf-8")),
        "bressay": json.loads((MEASURE / "bressay.json").read_text("utf-8")),
        "gnhk": json.loads((MEASURE / "gnhk.json").read_text("utf-8")),
    }


def prune(probs: np.ndarray) -> list:
    """Uma linha (T × C, em probabilidade) → colunas ``[branco, [índices], [probs]]`` com as letras
    que, com o branco, somam 99,9 % (no máximo 10)."""
    frames = []
    for column in probs:
        blank = float(column[0])
        top = np.argpartition(-column[1:], MAX_CHARS)[:MAX_CHARS] + 1
        top = top[np.argsort(-column[top], kind="stable")]
        mass, keep_i, keep_p = blank, [], []
        for index in top:
            if mass >= MASS:
                break
            keep_i.append(int(index))
            keep_p.append(round(float(column[index]), 7))
            mass += float(column[index])
        frames.append([round(blank, 7), keep_i, keep_p])
    return frames


def as_beam_frames(frames, characters):
    return [
        (b, [(characters[i], p) for i, p in zip(idx, ps, strict=True)]) for b, idx, ps in frames
    ]


def main() -> int:
    import onnxruntime as ort

    sys.stdout.reconfigure(encoding="utf-8")
    config = json.loads((MOTOR / "config.json").read_text("utf-8"))
    digest = hashlib.sha256(ONNX.read_bytes()).hexdigest()
    if digest != config["reader"]["sha256"]:
        raise SystemExit(f"SHA-256 do leitor não confere: {digest}")
    out_dir = WORK / "probs"
    out_dir.mkdir(parents=True, exist_ok=True)
    ev.wait_ram(1.5e9)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(ONNX), options, providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta().custom_metadata_map
    characters = ["blank", *meta["character"].splitlines(), " "]
    extra = int(config.get("right_margin", 640))
    name_in = session.get_inputs()[0].name
    (out_dir / "characters.json").write_text(json.dumps(characters, ensure_ascii=False), "utf-8")
    info = {"sha256": digest, "margem": extra}
    for name, items in sets().items():
        path = out_dir / f"{name}.json"
        if path.is_file():
            print(name, "já feito", flush=True)
            continue
        rows, mismatches, chars, edits = [], 0, 0, 0
        for item in items:
            image = site.prepare_line(cv2.imread(item["image"], cv2.IMREAD_COLOR))
            probs = session.run(None, {name_in: site.rec_input(image, extra)})[0][0]
            text, _ = site.ctc_greedy(probs, characters)
            frames = prune(probs)
            mismatches += beam.greedy(as_beam_frames(frames, characters)) != text
            ref = ev.norm(item["text"])
            rows.append({"id": item["id"], "ref": ref, "frames": frames})
            chars += len(ref)
            edits += ev.align(ref, ev.norm(text))[0]
        cer = round(edits / max(1, chars), 4)
        info[name] = {"linhas": len(rows), "cer_guloso": cer, "poda_mudou": mismatches}
        print(name, json.dumps(info[name]), flush=True)
        if mismatches:
            raise SystemExit("a poda mudou a leitura gulosa")
        path.write_text(json.dumps(rows, ensure_ascii=False), "utf-8")
        (out_dir / "probs-info.json").write_text(json.dumps(info, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
