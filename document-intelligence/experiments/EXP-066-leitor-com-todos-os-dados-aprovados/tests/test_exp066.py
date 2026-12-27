"""EXP-066 — testes com dados fictícios."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))

import decide  # noqa: E402
import decodificar  # noqa: E402
import passadas  # noqa: E402
import preparar  # noqa: E402
import treinar  # noqa: E402

# --- lista e congelados ---------------------------------------------------------------------


def test_gnhk_mantem_o_g1_e_fica_fora_da_validacao():
    rows = [(f"gnhk:f{p}-l{i}", f"f{p}") for p in range(10) for i in range(10)]
    g1 = [f"gnhk:f{p}-l0" for p in range(10)]
    val = {f"gnhk:f{p}-l1" for p in range(10)}
    chosen = preparar.choose_gnhk(rows, g1, val, 30)
    assert len(chosen) == len(set(chosen)) == 30
    assert set(g1) <= set(chosen)
    assert not set(chosen) & val
    assert chosen == preparar.choose_gnhk(rows, g1, val, 30)
    with pytest.raises(ValueError):
        preparar.choose_gnhk(rows, [*g1, "gnhk:f0-l1"], val, 30)


def test_cotas_da_spec():
    preparar.check_size({"ufpr-bfl": 11923, "upe-bressay": 19565, "gnhk": 4498})
    with pytest.raises(ValueError):
        preparar.check_size({"ufpr-bfl": 11922, "upe-bressay": 19565, "gnhk": 4498})
    with pytest.raises(ValueError):
        preparar.check_size({"ufpr-bfl": 11923, "upe-bressay": 19565, "gnhk": 6000})


@pytest.mark.parametrize(
    ("item", "motivo"),
    [
        ({"item_id": "upe-bressay:0001-001-01-01"}, "id"),
        ({"native_id": "0001-001-01-01"}, "id"),
        ({"writer": "0002-001"}, "grupo"),
        ({"sha256": "abc"}, "sha256"),
    ],
)
def test_conferencia_para_no_choque(item, motivo):
    frozen = {
        "ids": {"0001-001-01-01", "upe-bressay:0001-001-01-01"},
        "grupos": {"0002-001"},
        "sha256": {"abc"},
    }
    good = {"item_id": "s:9", "native_id": "9", "writer": "0009-001", "sha256": "zzz"}
    preparar.frozen_guard([good], frozen)
    with pytest.raises(preparar.FrozenClashError, match=motivo):
        preparar.frozen_guard([good, {**good, **item}], frozen)


# --- passadas -------------------------------------------------------------------------------


class _Disk:
    """Um ``torch.save`` de mentira, que grava o passo."""

    def __call__(self, obj, path, *args, **kwargs):
        Path(path).write_text(str(obj.get("step", "pesos")), "utf-8")


def test_copia_guarda_a_passada_e_para_com_a_retomada_no_lugar(tmp_path):
    save = treinar.wrap_save(_Disk(), tmp_path, "B2-x", stop=100, number=1)
    ckpt = tmp_path / "B2-x.ckpt"
    save({"model": {"w": 1}, "optimizer": {}, "step": 50, "log": []}, ckpt)
    assert ckpt.read_text("utf-8") == "50"
    assert not (tmp_path / "B2-x-p1.pt").exists()
    with pytest.raises(treinar.PassDone):
        save({"model": {"w": 1}, "optimizer": {}, "step": 100, "log": []}, ckpt)
    assert ckpt.read_text("utf-8") == "100"
    assert (tmp_path / "B2-x-p1.pt").read_text("utf-8") == "pesos"
    assert (tmp_path / "B2-x-p1.json").is_file()
    assert not list(tmp_path.glob("*.tmp"))


def test_passo_alem_da_passada_e_erro(tmp_path):
    save = treinar.wrap_save(_Disk(), tmp_path, "B2-x", stop=100, number=1)
    with pytest.raises(RuntimeError):
        save({"model": {}, "optimizer": {}, "step": 150, "log": []}, tmp_path / "B2-x.ckpt")


def test_queda_no_meio_da_gravacao_preserva_a_copia(tmp_path):
    ckpt = tmp_path / "B2-x.ckpt"
    ckpt.write_text("50", "utf-8")

    def broken(obj, path, *args, **kwargs):
        Path(path).write_text("meia", "utf-8")
        raise OSError("disco")

    save = treinar.wrap_save(broken, tmp_path, "B2-x", stop=500, number=1)
    with pytest.raises(OSError):
        save({"model": {}, "optimizer": {}, "step": 100, "log": []}, ckpt)
    assert ckpt.read_text("utf-8") == "50"


def test_parada_antecipada_e_escolha():
    assert passadas.go_on({1: 0.100, 2: 0.097})
    assert not passadas.go_on({1: 0.100, 2: 0.0971})
    assert not passadas.go_on({1: 0.100, 2: 0.110})
    assert passadas.choose({1: 0.100, 2: 0.095, 3: 0.090}) == 3
    assert passadas.choose({1: 0.100, 2: 0.0905, 3: 0.090}) == 2  # empate < 0,1 ponto: a menor
    assert passadas.choose({1: 0.100, 2: 0.091, 3: 0.090}) == 3
    assert passadas.choose({1: 0.100, 2: 0.0995}) == 1


# --- variante L -----------------------------------------------------------------------------


def test_variante_l_so_redecodifica_o_portugues():
    calls = []

    def redecode(row):
        calls.append(row["id"])
        return "novo"

    rows = [{"id": "a", "ref": "x"}, {"id": "b", "ref": "y"}]
    first = [
        {"id": "a", "ref": "x", "hyp": "pt", "modelo": "PT"},
        {"id": "b", "ref": "y", "hyp": "en", "modelo": "EN"},
    ]
    out, seconds = decodificar.second_pass(rows, first, redecode)
    assert calls == ["a"]
    assert [r["hyp"] for r in out] == ["novo", "en"]
    assert [r["modelo"] for r in out] == ["PT", "EN"]
    assert first[0]["hyp"] == "pt"
    assert seconds[1] == 0.0
    with pytest.raises(ValueError):
        decodificar.second_pass(rows, first[::-1], redecode)


def test_melhor_ponto_empate_fica_com_o_menor():
    grid = {}
    for a in decodificar.ALPHAS:
        for b in decodificar.BETAS:
            for s in decodificar.SEEDS:
                grid[decodificar.key("B2", s, a, b)] = 0.10
    for s, cer in zip(decodificar.SEEDS, (0.08, 0.06), strict=True):
        grid[decodificar.key("B2", s, 0.3, 2.0)] = cer
        grid[decodificar.key("B2", s, 0.5, 1.0)] = cer
    best = decodificar.best_point(grid, "B2")
    assert (best["alpha"], best["beta"], best["cer"], best["borda"]) == (0.3, 2.0, 0.07, False)
    assert best["semente_produto"] == decodificar.SEEDS[1]


# --- decisão --------------------------------------------------------------------------------

B1 = {"bressay": 0.0915, "gnhk": 0.1230, "autor": 0.3872, "ldod": 0.3152}


def _measures(d: dict, gain_l: dict | None = None, seeds=(0.0, 0.0), s_media=0.05) -> dict:
    gain_l = gain_l or {"bressay": -0.02}
    out = {}
    for seed, shift in zip(decide.SEEDS, seeds, strict=True):
        out[f"{seed}/d"] = {
            n: {"cer": round(v + (shift if n == "bressay" else 0), 4)} for n, v in d.items()
        }
        out[f"{seed}/L"] = {
            n: {"cer": round(m["cer"] + gain_l.get(n, 0), 4), "s_media": s_media}
            for n, m in out[f"{seed}/d"].items()
        }
    return out


def test_hipoteses_nos_limites():
    limit = {"bressay": 0.0815, "gnhk": 0.1247, "autor": 0.3922, "ldod": 0.3202}
    h = decide.hypotheses(_measures(limit), B1, {}, 241.0)
    assert (h["H1"], h["H2"], h["H3"], h["H4"]) == (True, True, True, True)
    assert h["candidato"] == "B2"
    for name in limit:
        worse = {**limit, name: round(limit[name] + 0.0001, 4)}
        h = decide.hypotheses(_measures(worse), B1, {}, 241.0)
        assert not (h["H1"] and h["H2"]), name
        assert h["candidato"] == "B1"


def test_semente_que_falha_sozinha_derruba_h3():
    d = {"bressay": 0.08, "gnhk": 0.12, "autor": 0.38, "ldod": 0.31}
    h = decide.hypotheses(_measures(d, seeds=(-0.01, 0.0051)), B1, {}, 241.0)
    assert h["H1"] and h["H2"] and not h["H3"]
    assert h["candidato"] == "B1"


def test_h4_custo_e_portao():
    d = {"bressay": 0.06, "gnhk": 0.12, "autor": 0.38, "ldod": 0.31}
    ok = {"bressay": -0.01, "gnhk": 0.003, "autor": 0.005, "ldod": 0.005}
    h = decide.hypotheses(_measures(d, ok), B1, {}, 300.0)
    assert h["H4"] and h["portao_A"] and h["portao_A_com"] == "L"
    assert not decide.hypotheses(_measures(d, ok), B1, {}, 300.1)["H4"]
    assert not decide.hypotheses(_measures(d, ok, s_media=0.07), B1, {}, 241.0)["H4"]
    over = {"bressay": -0.0099, "gnhk": 0.0031, "autor": 0.0051, "ldod": 0.0051}
    for name, value in over.items():
        h = decide.hypotheses(_measures(d, {**ok, name: value}), B1, {}, 241.0)
        assert not h["H4"], name
        assert not h["portao_A"], name  # sem a L, 6 % não passa
    h = decide.hypotheses(_measures({**d, "bressay": 0.05}, {"bressay": 0.0}), B1, {}, 241.0)
    assert h["portao_A"] and h["portao_A_com"] == "d"


def test_resultados_so_com_numeros():
    assert decide.only_numbers({"a": 1, "b": ["B2-s1234", 0.5, None, True]}) == []
    assert decide.only_numbers({"a": {"hyp": "uma frase lida"}}) == ["/a/hyp"]
    assert decide.only_numbers({"uma frase lida": 1}) == ["/uma frase lida"]
