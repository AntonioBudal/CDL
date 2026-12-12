"""EXP-062 — o limite de impresso separa impresso de manuscrito? Desenha 300 linhas impressas
(fontes do Windows, frases do PTPD em domínio público) e mede, com o leitor do site e o preparo do
motor, a fração com confiança acima do limite (``limite.json``). Ambiente do EXP-014 (``envs/ft``).

Uso: ``python impresso.py``
"""

from __future__ import annotations

import gzip
import importlib.util
import json
import random
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parents[1]
WORK = Path("D:/Leitorum-DI/trabalho/exp-062")
PTPD = Path("C:/Users/User/caderno/caderno-leitura-0.1/motor/models/ptpd.lm.gz")
FONTS = ["arial.ttf", "times.ttf", "calibri.ttf", "georgia.ttf", "verdana.ttf", "cour.ttf"]
SIZES = (28, 36, 48)
N = 300


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def phrases(rng: random.Random) -> list[str]:
    """Sequências de 4 a 9 palavras sorteadas do vocabulário dos n-gramas do PTPD (domínio
    público). Não formam frases; servem só para desenhar texto impresso em português."""
    words = set()
    with gzip.open(PTPD, "rt", encoding="utf-8") as handle:
        next(handle)
        for line in handle:
            gram = line.split("\t", 1)[0]
            for word in gram.split(" "):
                if len(word) >= 3 and word.isalpha():
                    words.add(word)
    vocab = sorted(words)
    return [" ".join(rng.choices(vocab, k=rng.randint(4, 9))) for _ in range(N)]


def render(text: str, font: str, size: int) -> np.ndarray:
    face = ImageFont.truetype(font, size)
    left, top, right, bottom = face.getbbox(text)
    pad = size // 3
    image = Image.new("RGB", (right - left + 2 * pad, bottom - top + 2 * pad), "white")
    ImageDraw.Draw(image).text((pad - left, pad - top), text, fill="black", font=face)
    return np.array(image)[:, :, ::-1].copy()  # BGR, como o OpenCV


def main() -> int:
    import onnxruntime as ort

    sys.stdout.reconfigure(encoding="utf-8")
    p59 = _load(EXPERIMENTS / "EXP-059-modelo-de-lingua-no-leitor-do-site/harness/probs.py", "p59")
    limit = json.loads((WORK / "limite.json").read_text("utf-8"))["limite"]
    rng = random.Random("exp-062")
    texts = phrases(rng)
    session = ort.InferenceSession(str(p59.ONNX), providers=["CPUExecutionProvider"])
    meta = session.get_modelmeta().custom_metadata_map
    characters = ["blank", *meta["character"].splitlines(), " "]
    name_in = session.get_inputs()[0].name
    confidences = []
    for i, text in enumerate(texts):
        image = render(text, FONTS[i % len(FONTS)], SIZES[i % len(SIZES)])
        probs = session.run(None, {name_in: p59.site.rec_input(p59.site.prepare_line(image), 640)})
        confidences.append(p59.site.ctc_greedy(probs[0][0], characters)[1])
    above = sum(c >= limit for c in confidences)
    result = {
        "linhas": N,
        "limite": limit,
        "acima_do_limite": above,
        "fracao_separada": round(above / N, 4),
        "mediana": round(statistics.median(confidences), 4),
        "percentis": {
            q: round(sorted(confidences)[int(q * (N - 1))], 4) for q in (0.05, 0.25, 0.5, 0.75)
        },
    }
    (WORK / "impresso.json").write_text(json.dumps(result, indent=1), "utf-8")
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
