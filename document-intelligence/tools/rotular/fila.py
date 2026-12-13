"""Fila do rotulador: um arquivo JSON com uma entrada por linha, ordenada pela confiança do leitor,
da maior para a menor (as mais prováveis de estarem certas primeiro: só ``Enter``).

Entrada: ``{"item": "<fonte>:<id>", "rascunho": "...", "confianca": 0.93, "pre_rotulador": "P1"}``.
"""

from __future__ import annotations

import json
from pathlib import Path


def build(entries: list[dict]) -> list[dict]:
    """Ordena pela confiança (maior primeiro); empate fica na ordem de entrada. Exige os campos."""
    for entry in entries:
        missing = {"item", "rascunho", "confianca", "pre_rotulador"} - entry.keys()
        if missing:
            raise ValueError(f"entrada sem {sorted(missing)}: {entry.get('item')}")
        if ":" not in entry["item"]:
            raise ValueError(f"item sem fonte: {entry['item']}")
    return sorted(entries, key=lambda e: -e["confianca"])


def save(entries: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(build(entries), ensure_ascii=False), "utf-8")


def load(path: Path) -> list[dict]:
    return json.loads(path.read_text("utf-8"))


def from_drafts(drafts: dict, conjunto: str, pre: str) -> list[dict]:
    """Fila a partir dos rascunhos do EXP-063 (``rascunhos-<P>.json``): ``{conjunto: [{id, hyp,
    conf}]}``. Só ids do catálogo (``fonte:id``)."""
    return build(
        [
            {"item": x["id"], "rascunho": x["hyp"], "confianca": x["conf"], "pre_rotulador": pre}
            for x in drafts[conjunto]
        ]
    )


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="tools.rotular.fila")
    parser.add_argument("--rascunhos", required=True, type=Path)
    parser.add_argument("--conjunto", required=True)
    parser.add_argument("--pre", required=True)
    parser.add_argument("--saida", required=True, type=Path)
    args = parser.parse_args(argv)
    drafts = json.loads(args.rascunhos.read_text("utf-8"))
    save(from_drafts(drafts, args.conjunto, args.pre), args.saida)
    print(f"{len(drafts[args.conjunto])} linhas em {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
