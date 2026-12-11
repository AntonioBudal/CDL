"""EXP-061 — probabilidades do E1 (ONNX, uma semente por chamada) por coluna, podadas como no
EXP-059, nos mesmos cinco conjuntos e com o mesmo preparo do motor (``site_reader``). Confere o
SHA-256 do ONNX contra ``export.json``, o alfabeto contra o do leitor do site e o guloso contra o
EXP-056. Grava só em ``D:/Leitorum-DI/trabalho/exp-061/probs-<semente>`` (fora do Git). Ambiente do
EXP-014 (``envs/ft``).

Uso: ``python probs.py s1234`` ou ``python probs.py s4321``
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
WORK = Path("D:/Leitorum-DI/trabalho/exp-061")
EXPORT = HERE.parent / "export.json"
EXP056 = EXPERIMENTS / "EXP-056-emuru-com-parada/resultados.json"
EXP056_KEYS = {"s1234": "E1", "s4321": "E1-s4321"}
SLACK = 0.01


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def greedy_check(cer: dict, reference: dict, slack: float = SLACK) -> dict:
    """``cer`` e ``reference``: CER guloso por conjunto (ONNX aqui, PyTorch no EXP-056). A regra
    olha o BRESSAY e o GNHK; o autor (62 linhas) só descreve."""
    diff = {name: round(cer[name] - reference[name], 4) for name in reference}
    ok = all(abs(diff[name]) <= slack for name in ("bressay", "gnhk"))
    return {"diferenca": diff, "confere": ok}


def reference_056(seed: str) -> dict:
    data = json.loads(EXP056.read_text("utf-8"))
    key = EXP056_KEYS[seed]
    return {
        "bressay": data["por_semente"][key]["bressay"],
        "gnhk": data["por_semente"][key]["gnhk"],
        "autor": data["autor_por_semente"][key]["cer"],
    }


def main(argv: list[str] | None = None) -> int:
    import cv2
    import onnxruntime as ort

    p59 = _load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    seed = (argv if argv is not None else sys.argv[1:])[0]
    sys.stdout.reconfigure(encoding="utf-8")
    onnx_path = WORK / "onnx" / f"E1-{seed}.onnx"
    digest = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    if digest != json.loads(EXPORT.read_text("utf-8"))[seed]["onnx_sha256"]:
        raise SystemExit(f"SHA-256 do ONNX não confere: {digest}")
    out_dir = WORK / f"probs-{seed}"
    out_dir.mkdir(parents=True, exist_ok=True)
    p59.ev.wait_ram(1.5e9)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(str(onnx_path), options, providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta().custom_metadata_map
    characters = ["blank", *meta["character"].splitlines(), " "]
    site_characters = json.loads((p59.WORK / "probs" / "characters.json").read_text("utf-8"))
    if characters != site_characters:
        raise SystemExit("o alfabeto do E1 difere do leitor do site")
    extra = int(json.loads((p59.MOTOR / "config.json").read_text("utf-8")).get("right_margin", 640))
    name_in = session.get_inputs()[0].name
    info_path = out_dir / "probs-info.json"
    info = json.loads(info_path.read_text("utf-8")) if info_path.is_file() else {}
    info.update(onnx_sha256=digest, margem=extra)
    for name, items in p59.sets().items():
        path = out_dir / f"{name}.json"
        if path.is_file():
            print(name, "já feito", flush=True)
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
    cer = {name: info[name]["cer_guloso"] for name in ("bressay", "gnhk", "autor")}
    info["exp056"] = greedy_check(cer, reference_056(seed))
    info_path.write_text(json.dumps(info, indent=1), "utf-8")
    print("exp056", json.dumps(info["exp056"]), flush=True)
    if not info["exp056"]["confere"]:
        raise SystemExit("o guloso pelo ONNX não repete o EXP-056")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
