"""EXP-050 — reduz as linhas dos três conjuntos de medida pelo fator que leva a página de cada uma a
512 e a 384 px no lado maior (nunca amplia). Só o cabeçalho das páginas é lido. Grava as linhas
reduzidas e ``medida/{conjunto}.json`` em ``trabalho/exp-050/n{alvo}/`` e ``preparo.json`` (só
números). Nada é impresso além de números.

Uso: ``python prepare.py``
"""

from __future__ import annotations

import io
import json
import statistics
import sys
import zipfile
from pathlib import Path

from PIL import Image

DI_MAIN = Path("C:/Users/User/caderno/document-intelligence")
MEASURES = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
WORK = Path("D:/Leitorum-DI/trabalho/exp-050")
BRESSAY_ZIP = DI_MAIN / "dataset/raw/exp-001/bressay.zip"
GNHK_PHOTOS = DI_MAIN / "dataset/processed/exp-007/gnhk"
AUTHOR_PAGES = DI_MAIN / "dataset/processed/anotacao/imagens"
TARGETS = (512, 384)
SETS = ("bressay", "gnhk", "autor")


def factor(long_side: int, target: int) -> float:
    """Redução que leva a página ao alvo no lado maior; página menor que o alvo fica como está."""
    return min(1.0, target / long_side)


def reduced_size(width: int, height: int, f: float) -> tuple[int, int]:
    return max(1, round(width * f)), max(1, round(height * f))


def page_of(name: str, item_id: str) -> str:
    if name == "bressay":
        return "-".join(item_id.split("-")[:2])
    if name == "gnhk":
        return item_id.rsplit("-l", 1)[0]
    return item_id.split(":")[0]


def reduce_item(item: dict, f: float, out_dir: Path) -> dict:
    """Linha reduzida pelo fator da página (Lanczos), ou a própria entrada quando o fator é 1."""
    if f >= 1.0:
        return dict(item)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / (Path(item["image"]).stem + ".png")
    with Image.open(item["image"]) as image:
        image.resize(reduced_size(*image.size, f), Image.Resampling.LANCZOS).save(path)
    return {**item, "image": str(path)}


def page_sides(name: str, pages: set[str]) -> dict[str, int]:
    """Lado maior de cada página, lendo só o cabeçalho da imagem."""
    sides = {}
    if name == "bressay":
        with zipfile.ZipFile(BRESSAY_ZIP) as archive:
            for page in pages:
                data = archive.read(f"bressay/data/pages/{page}/{page}.png")
                with Image.open(io.BytesIO(data)) as image:
                    sides[page] = max(image.size)
        return sides
    folder, suffix = (GNHK_PHOTOS, ".jpg") if name == "gnhk" else (AUTHOR_PAGES, ".jpg")
    for page in pages:
        with Image.open(folder / f"{page}{suffix}") as image:
            sides[page] = max(image.size)
    return sides


def height(path: str) -> int:
    with Image.open(path) as image:
        return image.size[1]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    report: dict = {"alvos": list(TARGETS), "niveis": {}}
    sets = {
        name: json.loads((MEASURES / f"{name}.json").read_text(encoding="utf-8")) for name in SETS
    }
    sides = {
        name: page_sides(name, {page_of(name, item["id"]) for item in items})
        for name, items in sets.items()
    }
    for name, items in sets.items():
        report.setdefault("original", {})[name] = {
            "linhas": len(items),
            "paginas": len(sides[name]),
            "lado_maior_mediano": statistics.median(sides[name].values()),
            "altura_mediana": statistics.median(height(i["image"]) for i in items),
        }
    for target in TARGETS:
        level = WORK / f"n{target}"
        (level / "medida").mkdir(parents=True, exist_ok=True)
        report["niveis"][str(target)] = {}
        for name, items in sets.items():
            out = []
            for item in items:
                f = factor(sides[name][page_of(name, item["id"])], target)
                out.append(reduce_item(item, f, level / "medida" / name))
            (level / "medida" / f"{name}.json").write_text(
                json.dumps(out, ensure_ascii=False), "utf-8"
            )
            reduced = sum(1 for a, b in zip(items, out, strict=True) if a["image"] != b["image"])
            report["niveis"][str(target)][name] = {
                "linhas": len(out),
                "fracao_reduzida": round(reduced / len(out), 4),
                "altura_mediana": statistics.median(height(i["image"]) for i in out),
            }
    (WORK / "preparo.json").write_text(json.dumps(report, indent=1), "utf-8")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
