"""EXP-046 — medidas da amostra de cada fonte: alinhamento forçado do texto da página às linhas
detectadas (``align.align_detail`` do EXP-044), ligação de cada trecho a uma linha **limpa** da
fonte, filtros da BFL, rendimento e CER do leitor atual. Grava 20 recortes por fonte para a
conferência a olho (no D:, fora do Git). Ambiente do subprojeto (Pillow).

Uso: ``python measure.py``
Saída: ``D:/Leitorum-DI/amostras/exp-046/medidas.json`` (só números) e ``<fonte>/conferencia/``.
"""

from __future__ import annotations

import importlib.util
import json
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from PIL import Image

_HERE = Path(__file__).resolve()


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sources = _load("exp046_sources", _HERE.parent / "sources.py")
align = _load(
    "exp044_align", _HERE.parents[2] / "EXP-044-portugues-perto-do-dominio/harness/align.py"
)

ROOT = Path("D:/Leitorum-DI/amostras/exp-046")
SOURCES = ("fly", "ldod")
CHECK = 20
PAD = 6


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def raw_bounds(text: str, hyps: list[str]) -> list[tuple[int, int]]:
    """Fronteiras brutas de cada linha detectada no texto da página, como no ``align_detail``."""
    starts, position = [], 0
    for hyp in hyps:
        starts.append(position)
        position += len(hyp) + 1
    low, high = align._path_bounds(" ".join(hyps).lower(), text.lower())
    return [(high[s], low[s + len(h)]) for s, h in zip(starts, hyps, strict=True)]


def measure(name: str, method: str) -> dict:
    """``bfl``: o método do EXP-044 (pré-registrado). ``quebras``: variante que usa as quebras de
    linha da fonte (exploratória)."""
    base = ROOT / name
    counts, accepted = Counter(), []
    page_errors = page_chars = 0
    for path in sorted((base / "deteccao").glob("*.json")):
        detection = json.loads(path.read_text(encoding="utf-8"))
        lines = [
            tuple(x)
            for x in json.loads((base / "fonte" / path.name).read_text(encoding="utf-8"))["lines"]
        ]
        text, spans = sources.page_text(lines)
        hyps = [norm(line["text"]) for line in detection["lines"]]
        counts["paginas"] += 1
        counts["linhas_fonte"] += len(lines)
        counts["linhas_fonte_limpas"] += sum(1 for _, clean in lines if clean)
        counts["linhas_detectadas"] += len(hyps)
        page_errors += align.levenshtein(norm(" ".join(hyps)), norm(text))
        page_chars += len(norm(text))
        if not hyps:
            continue
        if method == "bfl":
            detail = align.align_detail(text, hyps)
            links = sources.link(text, spans, [part for part, _ in detail])
        else:
            links = sources.link_by_bounds(spans, raw_bounds(text, hyps))
            detail = [(lines[k][0] if k is not None else "", False) for k in links]
        for number, (line, hyp, (ref, split), k) in enumerate(
            zip(detection["lines"], hyps, detail, links, strict=True)
        ):
            if split:
                counts["palavra_partida"] += 1
            elif k is None:
                counts["sem_linha_limpa"] += 1
            elif not align.accept(hyp, ref):
                counts["cer_alto_ou_curta"] += 1
            else:
                accepted.append(
                    {
                        "page": detection["page"],
                        "image": detection["image"],
                        "line": number,
                        "bbox": line["bbox"],
                        "text": ref,
                        "cer": align.cer(hyp, ref),
                    }
                )
    counts["aceitas"] = len(accepted)
    detected = counts["linhas_detectadas"] or 1
    clean = counts["linhas_fonte_limpas"] or 1
    out = {
        "contagem": dict(counts),
        "rendimento_sobre_detectadas": round(len(accepted) / detected, 3),
        "rendimento_sobre_limpas": round(len(accepted) / clean, 3),
        "aceitas_por_pagina": round(len(accepted) / max(counts["paginas"], 1), 1),
        "cer_pagina_leitor_atual": round(page_errors / max(page_chars, 1), 3),
        "cer_medio_aceitas": round(sum(a["cer"] for a in accepted) / max(len(accepted), 1), 3),
    }
    folder = base / ("conferencia" if method == "bfl" else f"conferencia-{method}")
    folder.mkdir(exist_ok=True)
    sample = random.Random(f"exp-046-{name}-conferencia-{method}").sample(
        accepted, min(CHECK, len(accepted))
    )
    labels = []
    for k, item in enumerate(sample):
        with Image.open(item["image"]) as image:
            x0, y0, x1, y1 = item["bbox"]
            image.crop((max(0, x0 - PAD), max(0, y0 - PAD), x1 + PAD, y1 + PAD)).save(
                folder / f"{k:02d}.png"
            )
        labels.append({"n": k, "page": item["page"], "text": item["text"]})
    (folder / "rotulos.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1), "utf-8")
    (base / f"aceitas-{method}.json").write_text(json.dumps(accepted, ensure_ascii=False), "utf-8")
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    result = {
        method: {name: measure(name, method) for name in SOURCES} for method in ("bfl", "quebras")
    }
    (ROOT / "medidas.json").write_text(json.dumps(result, indent=1), "utf-8")
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
