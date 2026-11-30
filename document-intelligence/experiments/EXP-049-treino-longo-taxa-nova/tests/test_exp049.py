"""EXP-049 — testes com dados fictícios: cópias dos pesos nos passos múltiplos de 392, conferência
do passo 392 contra o R1, médias, H1–H3 e a escolha do menor número de passos. Rodar a partir de
``document-intelligence/``: ``uv run pytest experiments/EXP-049-treino-longo-taxa-nova/tests -q``"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "harness"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"exp049_{name}", HARNESS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run = _load("run")
decide = _load("decide")


def measures(bressay: float, gnhk: float, author: float) -> dict:
    return {
        "bressay": {"cer": bressay, "wer": 0.6, "accent_error": 0.33},
        "gnhk": {"cer": gnhk, "wer": 0.5, "accent_error": None},
        "autor": {"cer": author, "wer": 0.9, "accent_error": 0.8},
    }


def test_snapshot_only_on_multiples_of_392(tmp_path):
    calls = []
    save = run.wrap_save(lambda obj, path: calls.append((obj, Path(path).name)), tmp_path, "T-s1")
    for step in (49, 343, 392, 441, 784):
        save({"model": f"pesos{step}", "step": step}, tmp_path / "T-s1.ckpt")
    save("pesos finais", tmp_path / "T-s1.pt")  # o modelo final não é um ponto de retomada
    assert [name for _, name in calls if name != "T-s1.ckpt"] == [
        "T-s1-392.pt",
        "T-s1-784.pt",
        "T-s1.pt",
    ]
    assert ("pesos784", "T-s1-784.pt") in calls


def test_check_against_r1():
    assert decide.check(measures(0.2330, 0.146, 0.578), measures(0.2315, 0.146, 0.578))
    assert not decide.check(measures(0.2360, 0.146, 0.578), measures(0.2315, 0.146, 0.578))


def test_shortest_length_that_meets_h1():
    r1 = {"bressay": {"cer": 0.232}, "gnhk": {"cer": 0.145}, "autor": {"cer": 0.579}}
    lengths = {
        784: {"bressay": {"cer": 0.225}, "gnhk": {"cer": 0.150}, "autor": {"cer": 0.570}},
        1176: {"bressay": {"cer": 0.220}, "gnhk": {"cer": 0.155}, "autor": {"cer": 0.555}},
        1568: {"bressay": {"cer": 0.215}, "gnhk": {"cer": 0.172}, "autor": {"cer": 0.550}},
    }
    verdict = decide.decide(r1, lengths)
    assert verdict["H1"] and verdict["escolhida"] == 1176  # 1568 passa do limite do GNHK
    assert not verdict["H2"]
    assert verdict["H3"]  # 55,5 % ≤ 57,9 − 2
    assert verdict["decisao"] == "1176 passos"


def test_stretch_losses():
    log = [{"step": s, "loss": float(s)} for s in range(25, 800, 25)]
    out = decide.stretch_losses(log)
    assert out[392] == sum(range(25, 391, 25)) / 15  # 25…375
    assert out[784] == sum(range(400, 784, 25)) / 16  # 400…775
    assert set(out) == {392, 784}


def test_keep_392_when_no_gain():
    r1 = {"bressay": {"cer": 0.232}, "gnhk": {"cer": 0.145}, "autor": {"cer": 0.579}}
    lengths = {
        k: {"bressay": {"cer": 0.228}, "gnhk": {"cer": 0.150}, "autor": {"cer": 0.575}}
        for k in (784, 1176, 1568)
    }
    verdict = decide.decide(r1, lengths)
    assert not verdict["H1"] and verdict["escolhida"] is None
    assert verdict["H2"] and not verdict["H3"]
    assert verdict["decisao"] == "manter 392 passos"
