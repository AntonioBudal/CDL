"""EXP-045 — linhas do GNHK a partir das palavras anotadas, pela mesma regra do GNHK teste
(EXP-009): a linha é o conjunto de palavras com o mesmo ``line_idx``; fica de fora a linha com
alguma palavra impressa (``type`` ≠ ``H``) ou marca especial (``%…%``); o texto é a sequência das
palavras em ordem horizontal. Sem dependência de OpenCV (o recorte fica em ``gnhk_crop.py``)."""

from __future__ import annotations

from pathlib import PurePosixPath

CORNERS = (("x0", "y0"), ("x1", "y1"), ("x2", "y2"), ("x3", "y3"))


def special(text: str) -> bool:
    return text.startswith("%") and text.endswith("%")


def lines(words: list[dict]) -> tuple[list[dict], int]:
    """``(linhas, puladas)``; cada linha: ``{"idx", "text", "points"}``, pontos na escala da
    foto."""
    groups: dict[int, list[dict]] = {}
    for word in words:
        groups.setdefault(int(word["line_idx"]), []).append(word)
    out, skipped = [], 0
    for idx, group in sorted(groups.items()):
        if any(w.get("type") != "H" or special(w.get("text", "")) for w in group):
            skipped += 1
            continue
        order = sorted(group, key=lambda w: sum(w["polygon"][x] for x, _ in CORNERS))
        points = [[w["polygon"][x], w["polygon"][y]] for w in group for x, y in CORNERS]
        out.append({"idx": idx, "text": " ".join(w["text"] for w in order), "points": points})
    return out, skipped


def photo_ids(names: list[str]) -> set[str]:
    return {PurePosixPath(n).stem for n in names if n.lower().endswith(".jpg")}


def overlap(train_names: list[str], test_names: list[str]) -> set[str]:
    """Fotos presentes nos dois lados da divisão (deve ser vazio)."""
    return photo_ids(train_names) & photo_ids(test_names)
