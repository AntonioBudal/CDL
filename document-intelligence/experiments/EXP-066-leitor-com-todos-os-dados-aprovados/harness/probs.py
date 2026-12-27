"""EXP-066 — exporta uma cópia de passada para ONNX (roteiro do EXP-061) e grava as probabilidades
por coluna, podadas como no EXP-059, com o preparo do motor. Ambiente do EXP-014 (``envs/ft``).

Uso: ``python probs.py B2-s1234-p1 val`` (BRESSAY val 500 e GNHK val 500) ou ``… teste`` (os quatro
conjuntos de teste e o desenvolvimento do EXP-065)
"""

from __future__ import annotations

import hashlib
import json
import sys

from base import (
    EXPERIMENTS,
    EXPORT,
    MODELS,
    TEST_SETS,
    TRABALHO,
    VAL_SETS,
    WORK,
    load,
    read_json,
    write_json,
)


def export(name: str) -> None:
    import torch

    report = read_json(EXPORT) if EXPORT.is_file() else {}
    if name in report and (MODELS / "onnx" / f"{name}.onnx").is_file():
        return
    torch.set_num_threads(4)
    e61 = load(
        EXPERIMENTS / "EXP-061-leitor-approved-com-modelo-de-lingua/harness/export.py", "e61"
    )
    e61.WORK = MODELS
    e61.wait_ram(1.5e9)
    entry = e61.export(name, MODELS / f"{name}.pt")
    # o roteiro do EXP-061 grava ``E1-<nome>.onnx``
    (MODELS / "onnx" / f"E1-{name}.onnx").replace(MODELS / "onnx" / f"{name}.onnx")
    if not entry["confere"]:
        raise SystemExit("a exportação mudou a saída")
    report.update({"torch": torch.__version__, "tolerancia": e61.TOLERANCE, name: entry})
    write_json(EXPORT, report)
    print(name, json.dumps(entry), flush=True)


def main(argv: list[str] | None = None) -> int:
    name, group = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    export(name)
    import cv2
    import onnxruntime as ort

    p59 = load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    onnx_path = MODELS / "onnx" / f"{name}.onnx"
    digest = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    if digest != read_json(EXPORT)[name]["onnx_sha256"]:
        raise SystemExit(f"SHA-256 do ONNX não confere: {digest}")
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
    sets = p59.sets()
    sets["ldod"] = read_json(TRABALHO / "exp-063" / "conjuntos.json")["ldod"]
    sets["dev"] = read_json(TRABALHO / "exp-065" / "dev.json")
    out_dir = WORK / f"probs-{name}"
    info_path = out_dir / "info.json"
    info = read_json(info_path) if info_path.is_file() else {"onnx_sha256": digest}
    if info["onnx_sha256"] != digest:
        raise SystemExit("as probabilidades gravadas são de outro ONNX")
    for set_name in VAL_SETS if group == "val" else (*TEST_SETS, "dev"):
        path = out_dir / f"{set_name}.json"
        if path.is_file():
            continue
        rows, mismatches, chars, edits = [], 0, 0, 0
        for n, item in enumerate(sets[set_name]):
            if n % 500 == 0:
                p59.ev.wait_ram(1.0e9)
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
        info[set_name] = {"linhas": len(rows), "cer_guloso": round(edits / max(1, chars), 4)}
        write_json(path, rows, indent=None)
        write_json(info_path, info)
        print(name, set_name, json.dumps(info[set_name]), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
