"""EXP-057 — probabilidades do R1 (EXP-048) por coluna, podadas, nos quatro conjuntos: BRESSAY
validação (500, semente ``exp-057``), BRESSAY teste e GNHK teste (medida do EXP-031P) e autor (A2 do
EXP-052). Mesma ordem e mesmos lotes do ``measure`` do EXP-031P.

Por coluna guarda a probabilidade do branco e as letras que, com ela, somam 99,9 % (no máximo 10).
Confere, linha por linha, que o guloso sobre as colunas podadas é igual ao ``decode`` original, e o
CER do autor (51,27 %). Grava só em ``D:/Leitorum-DI/trabalho/exp-057/probs`` (fora do Git).
Ambiente do EXP-014 (``envs/ft``).

Uso: ``python probs.py``
"""

from __future__ import annotations

import importlib.util
import json
import random
import sys
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-057")
MODEL = Path("D:/Leitorum-DI/modelos/exp-048/R1.pt")
DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
VAL = DI_MAIN / "dataset/processed/exp-014/val.json"
MEASURE = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
AUTHOR = Path("D:/Leitorum-DI/trabalho/exp-052/A2/autor.json")
VAL_SIZE, SEED = 500, "exp-057"
MASS, MAX_CHARS = 0.999, 10
EXPECTED_AUTHOR = 0.5127

HERE = Path(__file__).resolve().parent
_EVAL = HERE.parents[1] / "EXP-031P-quais-fontes-ajudam/harness/evaluate.py"
_spec = importlib.util.spec_from_file_location("exp031p_evaluate", _EVAL)
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)
_spec = importlib.util.spec_from_file_location("exp057_beam", HERE / "beam.py")
beam = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(beam)


def sets() -> dict[str, list[dict]]:
    val = json.loads(VAL.read_text("utf-8"))
    picks = sorted(random.Random(SEED).sample(range(len(val)), VAL_SIZE))
    val = [{**val[i], "image": str(DI_MAIN / val[i]["image"])} for i in picks]
    return {
        "autor": json.loads(AUTHOR.read_text("utf-8")),
        "validacao": val,
        "bressay": json.loads((MEASURE / "bressay.json").read_text("utf-8")),
        "gnhk": json.loads((MEASURE / "gnhk.json").read_text("utf-8")),
    }


def prune(row, characters):
    """Uma linha (T × C, já em probabilidade) → colunas ``[branco, [índices], [probs]]``."""
    torch = ev.torch
    blank = row[:, 0]
    values, indices = torch.topk(row[:, 1:], MAX_CHARS, dim=-1)
    frames = []
    for t in range(row.shape[0]):
        b = float(blank[t])
        mass, keep_i, keep_p = b, [], []
        for value, index in zip(values[t].tolist(), indices[t].tolist(), strict=True):
            if mass >= MASS:
                break
            keep_i.append(index + 1)
            keep_p.append(round(value, 7))
            mass += value
        frames.append([round(b, 7), keep_i, keep_p])
    return frames


def as_beam_frames(frames, characters):
    return [
        (b, [(characters[i], p) for i, p in zip(idx, ps, strict=True)]) for b, idx, ps in frames
    ]


def read(model, characters, items):
    model.eval()
    for item in items:
        h, w = ev.cv2.imread(item["image"], ev.cv2.IMREAD_GRAYSCALE).shape[:2]
        item["width"] = 48 * w / max(1, h)
    order = sorted(range(len(items)), key=lambda i: items[i]["width"])
    rows, mismatches, sums = [], 0, []
    with ev.torch.no_grad():
        for start in range(0, len(order), 16):
            chunk = [items[i] for i in order[start : start + 16]]
            probabilities = model(ev.tensors(chunk, 640))
            texts = ev.decode(probabilities, characters)
            for item, row, text in zip(chunk, probabilities, texts, strict=True):
                sums.append(float(row[0].sum()))
                frames = prune(row, characters)
                mismatches += beam.greedy(as_beam_frames(frames, characters)) != text
                rows.append({"id": item["id"], "ref": ev.norm(item["text"]), "frames": frames})
    return rows, mismatches, min(sums), max(sums)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ev.torch.set_num_threads(4)
    out_dir = WORK / "probs"
    out_dir.mkdir(parents=True, exist_ok=True)
    ev.wait_ram(1.5e9)
    model, characters = ev.load()
    model.load_state_dict(ev.torch.load(MODEL, weights_only=True))
    ev.freeze_batchnorm(model)
    (out_dir / "characters.json").write_text(json.dumps(characters, ensure_ascii=False), "utf-8")
    for name, items in sets().items():
        path = out_dir / f"{name}.json"
        if path.is_file():
            print(name, "já feito", flush=True)
            continue
        rows, mismatches, low, high = read(model, characters, items)
        chars = edits = 0
        for row in rows:
            hyp = ev.norm(beam.greedy(as_beam_frames(row["frames"], characters)))
            chars += len(row["ref"])
            edits += ev.align(row["ref"], hyp)[0]
        cer = round(edits / max(1, chars), 4)
        print(
            f"{name}: {len(rows)} linhas, CER guloso {cer}, guloso diferente do decode: "
            f"{mismatches}, soma das probabilidades {low:.4f}–{high:.4f}",
            flush=True,
        )
        if mismatches:
            raise SystemExit("a poda mudou a leitura gulosa")
        if name == "autor" and cer != EXPECTED_AUTHOR:
            raise SystemExit(f"autor: {cer} difere de {EXPECTED_AUTHOR}")
        path.write_text(json.dumps(rows, ensure_ascii=False), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
