"""EXP-055 — linhas do E1 (Emuru) e do F1 (fontes) com a mesma degradação.

A degradação é a do ``render`` do ``synth.py`` do EXP-031P (pauta, tinta e papel, cisalhamento,
ondulação, rotação, ruído, desfoque, perda de resolução e JPEG), com os mesmos intervalos. Todos os
sorteios saem de ``degrade_params`` antes de tocar na imagem, e o ruído usa uma semente própria:
a frase *i* do E1 e a do F1 recebem os mesmos parâmetros, e muda só o traço.

Uso: ``python render.py`` (depois do piloto, da geração e do filtro; ambiente do subprojeto)
"""

from __future__ import annotations

import io
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
FONTS = Path("C:/Users/User/caderno/document-intelligence/dataset/fixtures/exp-002/fonts")
PAD = 24
FAIL_CER = 0.80


def degrade_params(rng: random.Random) -> dict:
    """Sorteia todos os parâmetros, sempre na mesma ordem (independe da imagem)."""
    return {
        "paper": rng.randint(185, 250),
        "ruled": rng.random() < 0.5,
        "rule_offset": rng.randint(-4, 6),
        "rule_dark": rng.randint(30, 70),
        "rule_width": rng.randint(1, 2),
        "ink": rng.randint(0, 110),
        "shear": rng.uniform(-0.35, 0.35),
        "amplitude": rng.uniform(0, 4),
        "period": rng.uniform(80, 300),
        "phase": rng.uniform(0, 2 * math.pi),
        "angle": rng.uniform(-4, 4),
        "noise": rng.uniform(0.0, 0.15),
        "blur": rng.random() < 0.6,
        "blur_radius": rng.uniform(0.3, 1.4),
        "downscale": rng.random() < 0.5,
        "factor": rng.uniform(0.35, 0.8),
        "jpeg": rng.random() < 0.6,
        "quality": rng.randint(25, 85),
    }


def _wave(image: Image.Image, p: dict) -> Image.Image:
    out = Image.new("L", image.size, p["paper"])
    step = 4
    for x in range(0, image.width, step):
        dy = round(p["amplitude"] * math.sin(2 * math.pi * x / p["period"] + p["phase"]))
        out.paste(image.crop((x, 0, x + step, image.height)), (x, dy))
    return out


def degrade(image: Image.Image, p: dict, noise_seed: str) -> Image.Image:
    """Linha de tinta escura em fundo claro → linha degradada em cinza."""
    gray = image.convert("L")
    ink, paper = p["ink"], p["paper"]
    gray = gray.point([round(ink + (paper - ink) * v / 255) for v in range(256)])
    width, height = gray.width + 2 * PAD, gray.height + 2 * PAD
    text = Image.new("L", (width, height), paper)
    text.paste(gray, (PAD, PAD))
    under = Image.new("L", (width, height), paper)
    if p["ruled"]:
        y = PAD + round(gray.height * 0.8) + p["rule_offset"]
        ImageDraw.Draw(under).line(
            [(0, y), (width, y)], fill=paper - p["rule_dark"], width=p["rule_width"]
        )
    out = ImageChops.darker(under, text)
    out = out.transform(
        out.size,
        Image.Transform.AFFINE,
        (1, p["shear"], -p["shear"] * height / 2, 0, 1, 0),
        resample=Image.Resampling.BICUBIC,
        fillcolor=paper,
    )
    out = _wave(out, p)
    out = out.rotate(p["angle"], resample=Image.Resampling.BICUBIC, expand=True, fillcolor=paper)
    noise_rng = random.Random(noise_seed)
    noise = Image.frombytes("L", out.size, noise_rng.randbytes(out.width * out.height))
    out = Image.blend(out, noise, p["noise"])
    if p["blur"]:
        out = out.filter(ImageFilter.GaussianBlur(p["blur_radius"]))
    if p["downscale"]:
        f = p["factor"]
        small = out.resize((max(8, int(out.width * f)), max(8, int(out.height * f))))
        out = small.resize(out.size)
    if p["jpeg"]:
        buffer = io.BytesIO()
        out.save(buffer, "JPEG", quality=p["quality"])
        out = Image.open(io.BytesIO(buffer.getvalue())).convert("L")
    return out


def font_line(text: str, font_path: Path, rng: random.Random) -> Image.Image:
    """O desenho do EXP-031P (tamanho 28–64, traço 0–2), em preto no branco, sem degradação."""
    font = ImageFont.truetype(str(font_path), rng.randint(28, 64))
    stroke = rng.choice([0, 0, 0, 1, 1, 2])
    left, top, right, bottom = font.getbbox(text, stroke_width=stroke)
    margin = 4
    image = Image.new("L", (right - left + 2 * margin, bottom - top + 2 * margin), 255)
    ImageDraw.Draw(image).text(
        (margin - left, margin - top), text, font=font, fill=0, stroke_width=stroke, stroke_fill=0
    )
    return image


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    pilot = json.loads((WORK / "piloto.json").read_text("utf-8"))
    n = pilot["portoes"]["N"]
    frases = [f for f in json.loads((WORK / "frases.json").read_text("utf-8")) if not f["pilot"]]
    frases = frases[:n]
    readings = json.loads((WORK / "filtro.json").read_text("utf-8"))  # CER do C0, linha limpa
    fonts = sorted(FONTS.glob("*.ttf"))
    out = {"E1": [], "F1": []}
    for cond in out:
        (WORK / cond).mkdir(parents=True, exist_ok=True)
    failed = 0
    for f in frases:
        params = degrade_params(random.Random(f["seed"]))
        frng = random.Random(f"{f['seed']}-fonte")
        font = frng.choice(fonts)
        f_path = WORK / "F1" / f"{f['id']}.png"
        if not f_path.is_file():
            degrade(font_line(f["text"], font, frng), params, f"{f['seed']}-ruido").save(f_path)
        out["F1"].append({"id": f"exp055-F1:{f['id']}", "image": str(f_path), "text": f["text"]})
        if readings[f["id"]] > FAIL_CER:
            failed += 1
            continue
        e_path = WORK / "E1" / f"{f['id']}.png"
        if not e_path.is_file():
            with Image.open(WORK / "emuru-limpo" / f"{f['id']}.png") as clean:
                degrade(clean, params, f"{f['seed']}-ruido").save(e_path)
        out["E1"].append({"id": f"exp055-E1:{f['id']}", "image": str(e_path), "text": f["text"]})
    for cond, items in out.items():
        (WORK / f"linhas-{cond}.json").write_text(json.dumps(items, ensure_ascii=False), "utf-8")
    summary = {
        "N": n,
        "E1": len(out["E1"]),
        "F1": len(out["F1"]),
        "falhas_do_gerador": failed,
        "taxa_de_falha": round(failed / max(1, len(frases)), 4),
    }
    (WORK / "render.json").write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
