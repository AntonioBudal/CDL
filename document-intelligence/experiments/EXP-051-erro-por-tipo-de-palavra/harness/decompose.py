"""EXP-051 — reparte o erro de caracteres do R1 por classe de palavra da referência (números e
símbolos, curta, comum, espaço), no autor e no BRESSAY, calcula a mistura trocada e aplica H1–H4.
Sem torch: lê as leituras gravadas pelo ``read.py`` (fora do Git) e grava ``resultados.json`` do
experimento só com números.

Uso: ``python decompose.py``
"""

from __future__ import annotations

import json
import statistics
import sys
import unicodedata
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/exp-051")
SETS = Path("D:/Leitorum-DI/trabalho/exp-031p/medida")
OUT = Path(__file__).resolve().parents[1] / "resultados.json"

MATH = set("=+×÷/^<>≤≥≠≈√π%−")
CLASSES = ("simbolo", "curta", "comum", "espaco")
QUARTER, SYMBOLS, COMMON_GAP = 0.087, 0.05, 0.25
EXPECTED = {"autor": 0.5775, "bressay": 0.2315}
VERDICTS = {
    "classe": "uma classe de palavra é alvo próprio",
    "conteudo": "o conteúdo das páginas pesa na medida do autor",
    "letra": "o erro está espalhado pela letra comum",
    "nenhuma": "sem concentração clara",
}


def _greek(c: str) -> bool:
    return "\u0370" <= c <= "\u03ff"


def word_class(token: str) -> str:
    if any(c.isdigit() or c in MATH or _greek(c) for c in token):
        return "simbolo"
    i, j = 0, len(token)
    while i < j and unicodedata.category(token[i]).startswith("P"):
        i += 1
    while j > i and unicodedata.category(token[j - 1]).startswith("P"):
        j -= 1
    return "curta" if j - i <= 2 else "comum"


def char_owner(ref: str) -> list[str]:
    owner: list[str] = []
    for k, token in enumerate(ref.split(" ")):
        if k:
            owner.append("espaco")
        owner.extend([word_class(token)] * len(token))
    return owner


def _matrix(ref: str, hyp: str) -> list[list[int]]:
    n, m = len(ref), len(hyp)
    d = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(
                d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1])
            )
    return d


def distance(ref: str, hyp: str) -> int:
    return _matrix(ref, hyp)[len(ref)][len(hyp)]


def attribute(ref: str, hyp: str) -> dict[str, dict[str, int]]:
    """Trocas, omissões e inserções por classe, pelo caminho de volta do ``align`` do EXP-031P
    (troca, depois omissão, depois inserção). Inserção: palavra encostada à esquerda; se à
    esquerda houver espaço ou o começo da linha, a da direita."""
    d = _matrix(ref, hyp)
    owner = char_owner(ref)
    parts = {c: {"sub": 0, "del": 0, "ins": 0} for c in CLASSES}

    def insertion_owner(i: int) -> str:
        if i > 0 and ref[i - 1] != " ":
            return owner[i - 1]
        if i < len(ref) and ref[i] != " ":
            return owner[i]
        return owner[i - 1] if i > 0 else "espaco"

    i, j = len(ref), len(hyp)
    while i > 0 and j > 0:
        cost = ref[i - 1] != hyp[j - 1]
        if d[i][j] == d[i - 1][j - 1] + cost:
            parts[owner[i - 1]]["sub"] += cost
            i, j = i - 1, j - 1
        elif d[i][j] == d[i - 1][j] + 1:
            parts[owner[i - 1]]["del"] += 1
            i -= 1
        else:
            parts[insertion_owner(i)]["ins"] += 1
            j -= 1
    while i > 0:
        parts[owner[i - 1]]["del"] += 1
        i -= 1
    while j > 0:
        parts[insertion_owner(0)]["ins"] += 1
        j -= 1
    return parts


def summarize(pairs: list[tuple[str, str]]) -> dict:
    chars = dict.fromkeys(CLASSES, 0)
    errors = dict.fromkeys(CLASSES, 0)
    ops = {"sub": 0, "del": 0, "ins": 0}
    ratios = []
    for ref, hyp in pairs:
        for c in char_owner(ref):
            chars[c] += 1
        for c, p in attribute(ref, hyp).items():
            errors[c] += sum(p.values())
            for k, v in p.items():
                ops[k] += v
        ratios.append(len(hyp) / max(1, len(ref)))
    total_chars, total_errors = sum(chars.values()), sum(errors.values())
    classes = {
        c: {
            "chars": chars[c],
            "errors": errors[c],
            "cer": round(errors[c] / chars[c], 4) if chars[c] else None,
            "parte_do_erro": round(errors[c] / max(1, total_errors), 4),
            "ganho_se_perfeita": round(errors[c] / max(1, total_chars), 4),
            "mix": round(chars[c] / max(1, total_chars), 4),
        }
        for c in CLASSES
    }
    q = statistics.quantiles(ratios, n=4) if len(ratios) > 1 else [ratios[0]] * 3
    return {
        "lines": len(pairs),
        "chars": total_chars,
        "errors": total_errors,
        "cer": round(total_errors / max(1, total_chars), 4),
        "classes": classes,
        "operacoes": {k: round(v / max(1, total_errors), 4) for k, v in ops.items()},
        "razao_tamanho": {
            "q1": round(q[0], 3),
            "mediana": round(q[1], 3),
            "q3": round(q[2], 3),
            "abaixo_de_0_7": sum(r < 0.7 for r in ratios),
        },
    }


def mix_swap(author: dict, bressay: dict) -> float:
    """CER do autor com a mistura de classes do BRESSAY e o CER de cada classe do próprio autor."""
    total = 0.0
    for c, b in bressay["classes"].items():
        cer = author["classes"].get(c, {}).get("cer")
        total += b["mix"] * (cer if cer is not None else author.get("cer", 0.0))
    return round(total, 4)


def decide(author: dict, bressay: dict, swapped: float) -> dict:
    a = author["classes"]
    h1 = round(a["curta"]["ganho_se_perfeita"], 4) >= QUARTER
    h2 = round(a["simbolo"]["ganho_se_perfeita"], 4) >= SYMBOLS
    h3 = round(author["cer"] - swapped, 4) >= QUARTER
    h4 = round(a["comum"]["cer"] - bressay["classes"]["comum"]["cer"], 4) >= COMMON_GAP
    key = "classe" if h1 or h2 else "conteudo" if h3 else "letra" if h4 else "nenhuma"
    return {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "decisao": VERDICTS[key]}


def density_thirds(rows: list[tuple]) -> list[dict]:
    """Observação fora das hipóteses: linhas em terços de pixels por caractere (largura a 48 px de
    altura, até 1.600, ÷ caracteres da referência). ``rows``: (px por caractere, caracteres, erros,
    tamanho da leitura, omissões, altura da caixa, id)."""
    ordered = sorted(rows)
    total_errors = max(1, sum(r[2] for r in rows))
    k = len(ordered) // 3
    out = []
    for part in (ordered[:k], ordered[k : 2 * k], ordered[2 * k :]):
        chars, errors = sum(r[1] for r in part), sum(r[2] for r in part)
        out.append(
            {
                "linhas": len(part),
                "px_por_caractere": round(statistics.median(r[0] for r in part), 1),
                "cer": round(errors / max(1, chars), 4),
                "razao_tamanho": round(statistics.median(r[3] / max(1, r[1]) for r in part), 3),
                "parte_do_erro": round(errors / total_errors, 4),
                "omissoes_no_erro": round(sum(r[4] for r in part) / max(1, errors), 4),
                "altura_caixa_mediana": statistics.median(r[5] for r in part),
                "caracteres_medianos": statistics.median(r[1] for r in part),
            }
        )
    out[0]["ids"] = sorted(r[6] for r in ordered[:k])
    return out


def density(name: str, rows: list[dict]) -> list[dict]:
    from PIL import Image

    images = {
        i["id"]: i["image"] for i in json.loads((SETS / f"{name}.json").read_text(encoding="utf-8"))
    }
    data = []
    for r in rows:
        with Image.open(images[r["id"]]) as image:
            w, h = image.size
        px = min(48 * w / h, 1600) / max(1, len(r["ref"]))
        deletions = sum(p["del"] for p in attribute(r["ref"], r["hyp"]).values())
        data.append(
            (px, len(r["ref"]), distance(r["ref"], r["hyp"]), len(r["hyp"]), deletions, h, r["id"])
        )
    out = density_thirds(data)
    if name != "autor":
        del out[0]["ids"]
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    readings = json.loads((WORK / "leituras.json").read_text(encoding="utf-8"))
    sets = {}
    for name, rows in readings.items():
        sets[name] = summarize([(r["ref"], r["hyp"]) for r in rows])
        if sets[name]["cer"] != EXPECTED[name]:
            raise SystemExit(f"{name}: CER {sets[name]['cer']} difere de {EXPECTED[name]}")
    swapped = mix_swap(sets["autor"], sets["bressay"])
    verdict = decide(sets["autor"], sets["bressay"], swapped)
    lines = []
    for r in readings["autor"]:
        parts = attribute(r["ref"], r["hyp"])
        lines.append(
            {
                "id": r["id"],
                "chars": len(r["ref"]),
                "erros": {c: sum(p.values()) for c, p in parts.items()},
                "razao_tamanho": round(len(r["hyp"]) / max(1, len(r["ref"])), 3),
            }
        )
    result = {
        "experimento": "EXP-051",
        "nota": "só contagens e taxas; sem texto. Leitor R1 (EXP-048, semente 1234). Classes pela "
        "referência: simbolo (algarismo ou símbolo matemático), curta (1-2 letras), comum, espaco.",
        "regra": {"h1_h3": QUARTER, "h2": SYMBOLS, "h4": COMMON_GAP},
        "conjuntos": sets,
        "mistura_trocada": {
            "cer_autor": sets["autor"]["cer"],
            "cer_autor_com_mistura_do_bressay": swapped,
            "queda": round(sets["autor"]["cer"] - swapped, 4),
        },
        "linhas_autor": lines,
        "hipoteses": verdict,
        "observacao_densidade": {n: density(n, readings[n]) for n in readings},
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", "utf-8")
    brief = {
        n: {
            c: {k: v[k] for k in ("cer", "parte_do_erro", "ganho_se_perfeita", "mix")}
            for c, v in s["classes"].items()
        }
        | {"cer": s["cer"], "ops": s["operacoes"], "razao": s["razao_tamanho"]}
        for n, s in sets.items()
    }
    print(
        json.dumps(
            {
                "conjuntos": brief,
                "mistura": result["mistura_trocada"],
                "hipoteses": verdict,
                "densidade": result["observacao_densidade"],
            },
            indent=1,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
