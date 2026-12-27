"""EXP-066 — decodificação: a medida de cada passada, a grade do B2 (BRESSAY val 500) e da variante
L (desenvolvimento do EXP-065), o teste e a memória da L. Ambiente do subprojeto (Python puro).
Leituras só no D:; na saída, só números.

Variante L: a língua de cada linha é a que o modelo do motor escolhe (PTPD contra ENPD, α 0,3, β 2);
as linhas em português são decodificadas de novo com o K2 do EXP-065. Os três modelos com poda k 2.

Uso: ``python decodificar.py passada B2-s1234-p1`` | ``memoria`` | ``validar`` | ``testar``
"""

from __future__ import annotations

import json
import statistics
import subprocess
import sys
import time

from base import (
    MOTOR_ALPHA,
    MOTOR_BETA,
    SEEDS,
    TEST_SETS,
    VAL_SETS,
    WORK,
    from065,
    read_json,
    write_json,
)

ALPHAS, BETAS = (0.2, 0.3, 0.5), (1.0, 2.0, 3.0)
L_PRUNE = 2


def key(cond: str, seed: str, alpha: float, beta: float) -> str:
    return f"{cond} {seed} a={alpha} b={beta}"


def best_point(grid: dict, cond: str) -> dict:
    """Menor CER médio das sementes; empate: menor α, depois menor β."""
    points = []
    for alpha in ALPHAS:
        for beta in BETAS:
            cers = [grid[key(cond, s, alpha, beta)] for s in SEEDS]
            points.append((round(statistics.fmean(cers), 4), alpha, beta, cers))
    cer, alpha, beta, cers = min(points, key=lambda p: p[:3])
    return {
        "alpha": alpha,
        "beta": beta,
        "cer": cer,
        "por_semente": cers,
        "borda": alpha in (ALPHAS[0], ALPHAS[-1]) or beta in (BETAS[0], BETAS[-1]),
        "semente_produto": SEEDS[min(range(len(SEEDS)), key=lambda i: cers[i])],
    }


def second_pass(rows: list[dict], first: list[dict], redecode) -> tuple[list[dict], list[float]]:
    """Troca a leitura só das linhas que o motor deu ao português; devolve os segundos a mais."""
    out, seconds = [], []
    for row, read in zip(rows, first, strict=True):
        if row["id"] != read["id"]:
            raise ValueError("linhas fora de ordem")
        if read["modelo"] == "PT":
            start = time.perf_counter()
            read = {**read, "hyp": redecode(row)}
            seconds.append(time.perf_counter() - start)
        else:
            seconds.append(0.0)
        out.append(read)
    return out, seconds


class Decoder:
    """O decodificador do EXP-059 com os modelos de língua do motor e o K2 do EXP-065."""

    def __init__(self) -> None:
        self.d065 = from065("decodificar")
        self.run = self.d065.r059()
        self.support = self.run.r057._support()
        self.characters = self.run._characters()

    def models(self, k: int) -> dict:
        return self.d065._models("D", k)

    def k2(self):
        return self.d065._load(self.d065.lm_path("K2", L_PRUNE))

    def decode(self, rows, models, alpha, beta):
        return self.run.decode_rows(rows, self.characters, models, alpha, beta)

    def redecoder(self, model, alpha, beta):
        def redecode(row) -> str:
            frames = self.run.r057.frames_of(row, self.characters)
            text, _ = self.run.scored.prefix_beam_scored(frames, model, alpha, beta, self.run.WIDTH)
            return self.run.r057.norm(text)

        return redecode

    def cer(self, reads) -> float:
        return self.run.r057._cer(reads, self.support[2])

    def measure(self, reads, seconds) -> dict:
        d052, dense, dec = self.support
        result = self.run.r057.measure(reads, seconds, d052, dense, dec)
        if "modelo" in reads[0]:
            result["fracao_EN"] = round(sum(r["modelo"] == "EN" for r in reads) / len(reads), 4)
        return result


def rows_of(name: str, set_name: str) -> list[dict]:
    return read_json(WORK / f"probs-{name}" / f"{set_name}.json")


def chosen_name(seed: str) -> str:
    return f"{seed}-p{read_json(WORK / 'escolha-passada.json')['passada']}"


def measure_pass(name: str) -> None:
    dec = Decoder()
    models = dec.models(1)
    entry: dict = {"g": {}, "d": {}}
    for set_name in VAL_SETS:
        rows = rows_of(name, set_name)
        entry["g"][set_name] = dec.cer(dec.decode(rows, {}, 0, 0)[0])
        entry["d"][set_name] = dec.cer(dec.decode(rows, models, MOTOR_ALPHA, MOTOR_BETA)[0])
    path = WORK / "passadas.json"
    result = read_json(path) if path.is_file() else {}
    result[name] = entry
    write_json(path, result)
    print(name, json.dumps(entry), flush=True)


def memory_child() -> None:
    dec = Decoder()
    before = dec.run.working_set_mb()
    models = [dec.models(L_PRUNE), dec.k2()]
    print(json.dumps({"mb_a_mais": round(dec.run.working_set_mb() - before, 1)}))
    del models


def memory() -> None:
    result = subprocess.run(
        [sys.executable, __file__, "_memoria"], capture_output=True, text=True, check=True
    )
    out = {"L": json.loads(result.stdout.strip().splitlines()[-1])}
    write_json(WORK / "memoria.json", out)
    print(json.dumps(out), flush=True)


def validate() -> None:
    dec = Decoder()
    path = WORK / "validacao.json"
    result = read_json(path) if path.is_file() else {"grade": {}}
    grid = result["grade"]

    def fill(cond: str, seed: str, read) -> None:
        for alpha in ALPHAS:
            for beta in BETAS:
                name = key(cond, seed, alpha, beta)
                if name not in grid:
                    grid[name] = dec.cer(read(alpha, beta))
                    write_json(path, result)
                    print(name, grid[name], flush=True)

    models = dec.models(1)
    for seed in SEEDS:
        rows = rows_of(chosen_name(seed), "validacao")
        fill("B2", seed, lambda a, b, rows=rows: dec.decode(rows, models, a, b)[0])
    models = dec.models(L_PRUNE)
    k2 = dec.k2()
    for seed in SEEDS:
        rows = rows_of(chosen_name(seed), "dev")
        first, _ = dec.decode(rows, models, MOTOR_ALPHA, MOTOR_BETA)

        def read(a, b, rows=rows, first=first):
            return second_pass(rows, first, dec.redecoder(k2, a, b))[0]

        fill("L", seed, read)
    result["escolha"] = {c: best_point(grid, c) for c in ("B2", "L")}
    write_json(path, result)
    print(json.dumps(result["escolha"]), flush=True)


def test() -> None:
    dec = Decoder()
    choice = read_json(WORK / "validacao.json")["escolha"]
    measures_path, reads_path = WORK / "teste-medidas.json", WORK / "leituras.json"
    measures = read_json(measures_path) if measures_path.is_file() else {}
    reads = read_json(reads_path) if reads_path.is_file() else {}

    def record(label: str, set_name: str, read) -> None:
        if set_name in measures.get(label, {}):
            return
        out, seconds = read()
        reads.setdefault(label, {})[set_name] = out
        measures.setdefault(label, {})[set_name] = dec.measure(out, seconds)
        write_json(reads_path, reads, indent=None)
        write_json(measures_path, measures)
        print(label, set_name, json.dumps(measures[label][set_name]), flush=True)

    models = dec.models(1)
    alpha, beta = choice["B2"]["alpha"], choice["B2"]["beta"]
    for seed in SEEDS:
        for set_name in (*TEST_SETS, "dev"):
            rows = rows_of(chosen_name(seed), set_name)
            record(f"{seed}/g", set_name, lambda rows=rows: dec.decode(rows, {}, 0, 0))
            record(f"{seed}/d", set_name, lambda rows=rows: dec.decode(rows, models, alpha, beta))

    pair = dec.models(L_PRUNE)
    redecode = dec.redecoder(dec.k2(), choice["L"]["alpha"], choice["L"]["beta"])

    def read_l(rows):
        first, base = dec.decode(rows, pair, MOTOR_ALPHA, MOTOR_BETA)
        out, extra = second_pass(rows, first, redecode)
        return out, [a + b for a, b in zip(base, extra, strict=True)]

    for seed in SEEDS:
        for set_name in TEST_SETS:
            rows = rows_of(chosen_name(seed), set_name)
            record(f"{seed}/L", set_name, lambda rows=rows: read_l(rows))


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    commands = {
        "passada": measure_pass,
        "memoria": memory,
        "_memoria": memory_child,
        "validar": validate,
        "testar": test,
    }
    commands[args[0]](*args[1:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
