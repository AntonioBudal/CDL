"""EXP-047 — do LdoD coletado e lido (``collect.py`` + ``detect.py`` do EXP-046) às linhas no
catálogo: filtro de página datilografada pelo CER do leitor atual, alinhamento pelo método da BFL
(pré-registrado e conferido no EXP-046), recorte e ingestão em ``ldod-uc``. Ambiente do
subprojeto, PYTHONPATH no ``document-intelligence/``.

Uso:
    python ingest.py --conferir   # filtro, alinhamento, folhas de miniaturas e de 50 linhas
    python ingest.py              # ingere as aceitas
"""

from __future__ import annotations

import argparse
import importlib.util
import io
import json
import random
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

_HERE = Path(__file__).resolve()


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ldod = _load("exp047_ldod", _HERE.parent / "ldod.py")
sources = _load(
    "exp046_sources", _HERE.parents[2] / "EXP-046-busca-portugues-moderno/harness/sources.py"
)
align = _load(
    "exp044_align", _HERE.parents[2] / "EXP-044-portugues-perto-do-dominio/harness/align.py"
)

OUT = Path("D:/Leitorum-DI/trabalho/exp-047/ldod")
SOURCE = "ldod-uc"
TYPED_LIMIT = 0.25  # calibrado na amostra do EXP-046: datilografada 0,105; manuscritas 0,35–0,99
NEAR = (0.15, 0.35)  # faixa conferida a olho
PAD = 6
CHECK = 50


def norm(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def page_cer(hyps: list[str], text: str) -> float:
    ref = norm(text)
    return align.levenshtein(norm(" ".join(hyps)), ref) / max(1, len(ref))


def pages():
    for path in sorted((OUT / "deteccao").glob("*.json")):
        detection = json.loads(path.read_text(encoding="utf-8"))
        lines = [
            tuple(x)
            for x in json.loads((OUT / "fonte" / path.name).read_text(encoding="utf-8"))["lines"]
        ]
        yield detection, lines


def image_urls() -> dict[str, str]:
    urls = {}
    for raw in (OUT / "manifesto.jsonl").read_text(encoding="utf-8").splitlines():
        entry = json.loads(raw)
        if entry["tipo"] == "imagem":
            urls[Path(entry["arquivo"]).stem] = entry["url"]
    return urls


def sheet(items: list[tuple[Image.Image, str]], target: Path, width: int = 1400) -> None:
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
    rows = []
    for image, caption in items:
        if image.width > width:
            image = image.resize((width, int(image.height * width / image.width)))
        canvas = Image.new("RGB", (width, image.height + 40), "white")
        canvas.paste(image.convert("RGB"), (0, 0))
        ImageDraw.Draw(canvas).text((5, image.height + 6), caption, fill="blue", font=font)
        rows.append(canvas)
    out = Image.new("RGB", (width, sum(r.height + 10 for r in rows)), (200, 200, 200))
    y = 0
    for row in rows:
        out.paste(row, (0, y))
        y += row.height + 10
    out.save(target)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--conferir", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    counts, accepted, near, typed_pages = Counter(), [], [], []
    manual = OUT / "excluidas_a_olho.json"  # o CER não separa sozinho (EXP-047, T003)
    excluded = (
        set(json.loads(manual.read_text(encoding="utf-8"))["excluidas"])
        if manual.is_file()
        else set()
    )
    for detection, lines in pages():
        hyps = [norm(line["text"]) for line in detection["lines"]]
        text, spans = sources.page_text(lines)
        value = page_cer(hyps, text)
        counts["paginas"] += 1
        if NEAR[0] <= value <= NEAR[1]:
            near.append((detection["image"], f"{value:.3f} {detection['page']}"))
        if ldod.typed(value, TYPED_LIMIT):
            counts["paginas_datilografadas"] += 1
            typed_pages.append(detection["page"])
            continue
        if detection["page"] in excluded:  # corpo datilografado ou impresso, visto a olho
            counts["paginas_excluidas_a_olho"] += 1
            continue
        counts["linhas_detectadas"] += len(hyps)
        if not hyps:
            continue
        detail = align.align_detail(text, hyps)
        links = sources.link(text, spans, [part for part, _ in detail])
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
                        "cer": round(align.cer(hyp, ref), 3),
                    }
                )
    counts["aceitas"] = len(accepted)
    summary = {
        "contagem": dict(counts),
        "limite_datilografado": TYPED_LIMIT,
        "paginas_datilografadas": typed_pages,
        "paginas_perto_do_limite": len(near),
    }
    (OUT / "alinhamento.json").write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary, indent=1))
    if args.conferir:
        folder = OUT / "conferencia"
        folder.mkdir(exist_ok=True)
        for s in range(0, len(near), 6):
            thumbs = []
            for image_path, caption in near[s : s + 6]:
                with Image.open(image_path) as image:
                    image.thumbnail((1400, 700))
                    thumbs.append((image.copy(), caption))
            sheet(thumbs, folder / f"miniaturas{s // 6}.png")
        sample = random.Random("exp-047-ldod-conferencia").sample(
            accepted, min(CHECK, len(accepted))
        )
        crops = []
        for k, item in enumerate(sample):
            with Image.open(item["image"]) as image:
                x0, y0, x1, y1 = item["bbox"]
                crop = image.crop((max(0, x0 - PAD), max(0, y0 - PAD), x1 + PAD, y1 + PAD))
            crops.append((crop, f"{k:02d}: {item['text']}"))
        for s in range(0, len(crops), 10):
            sheet(crops[s : s + 10], folder / f"linhas{s // 10}.png")
        return 0
    from tools.catalogo import Catalog

    urls = image_urls()
    cat = Catalog()
    added = 0
    page_path, image = None, None
    try:
        for k, item in enumerate(accepted, 1):
            if item["image"] != page_path:
                page_path = item["image"]
                with Image.open(page_path) as opened:
                    image = opened.convert("RGB").copy()
            x0, y0, x1, y1 = item["bbox"]
            crop = image.crop((max(0, x0 - PAD), max(0, y0 - PAD), x1 + PAD, y1 + PAD))
            out = io.BytesIO()
            crop.save(out, "PNG")
            result = cat.ingest_line(
                SOURCE,
                f"{item['page']}#{item['line']}",
                image=out.getvalue(),
                text=item["text"],
                url=f"{urls[item['page']]}#linha-{item['line']}",
                script="manuscript",
                split="train",
                language="pt",
                writer="pessoa",
                acquired_via="exp-047",
                extra={"alinhamento_cer": item["cer"]},
            )
            added += result.created
            if k % 500 == 0:
                cat.flush()
                print(f"{k}/{len(accepted)} linhas", flush=True)
    finally:
        cat.flush()
        cat.close()
    print(f"ingeridas: {added}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
