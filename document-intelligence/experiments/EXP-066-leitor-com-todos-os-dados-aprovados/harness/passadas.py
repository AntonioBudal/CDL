"""EXP-066 — conduz o treino por passadas: a semente 1234 até 3 (com parada antecipada), a escolha
da passada na validação, a semente 4321 até a escolhida e as probabilidades de teste das duas. Cada
etapa roda num processo à parte e é pulada se já estiver pronta: rodar de novo continua de onde
parou. Ambiente do subprojeto (Python puro).

Uso: ``python passadas.py``
"""

from __future__ import annotations

import json
import statistics
import subprocess
import sys
import time

from base import FT, HERE, MAX_PASSES, SEEDS, VAL_SETS, WORK, read_json, write_json

MIN_GAIN = 0.003
TIE = 0.001


def go_on(means: dict[int, float]) -> bool:
    """Depois da passada 2: a 3 só roda se a 2 ganhou da 1 por pelo menos 0,3 ponto."""
    return round(means[1] - means[2], 4) >= MIN_GAIN


def choose(means: dict[int, float]) -> int:
    """A menor média na validação; a menos de 0,1 ponto dela, vale a menor passada."""
    best = min(means.values())
    return min(n for n, value in means.items() if round(value - best, 4) < TIE)


def _run(python, script: str, *args: str) -> None:
    print(f"== {script} {' '.join(args)} {time.strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
    with (WORK / f"{script}-{args[0]}.log").open("a", encoding="utf-8") as handle:
        subprocess.run(
            [str(python), "-u", str(HERE / f"{script}.py"), *args],
            stdout=handle,
            stderr=subprocess.STDOUT,
            check=True,
        )


def one_pass(cond: str, number: int) -> dict:
    path = WORK / "passadas.json"
    name = f"{cond}-p{number}"
    if not path.is_file() or name not in read_json(path):
        _run(FT, "treinar", cond, str(number))
        _run(FT, "probs", name, "val")
        _run(sys.executable, "decodificar", "passada", name)
    entry = read_json(path)[name]
    print(name, json.dumps(entry), flush=True)
    return entry


def mean_of(entry: dict) -> float:
    return round(statistics.fmean(entry["d"][s] for s in VAL_SETS), 4)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    first, second = SEEDS
    means = {n: mean_of(one_pass(first, n)) for n in (1, 2)}
    early = not go_on(means)
    if not early:
        means.update({n: mean_of(one_pass(first, n)) for n in range(3, MAX_PASSES + 1)})
    number = choose(means)
    write_json(
        WORK / "escolha-passada.json",
        {"medias": means, "parada_antecipada": early, "passada": number},
    )
    print("passada escolhida", number, json.dumps(means), flush=True)
    for n in range(1, number + 1):
        one_pass(second, n)
    for cond in SEEDS:
        _run(FT, "probs", f"{cond}-p{number}", "teste")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
