"""Feature 140 do Leitorum — testes dos scripts do leitor B2, com dados fictícios."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))

import calibrar  # noqa: E402
import comparar_paginas  # noqa: E402
import instalar_leitor  # noqa: E402


def test_confianca_e_a_media_dos_simbolos_do_caminho_guloso():
    frames = [
        [0.9, [5], [0.1]],  # branco
        [0.2, [5, 6], [0.7, 0.1]],  # símbolo 5
        [0.1, [5], [0.9]],  # repetido: não conta
        [0.95, [], []],  # branco separa
        [0.4, [5], [0.5]],  # 5 de novo: conta
    ]
    assert calibrar.confidence(frames) == pytest.approx((0.7 + 0.5) / 2)
    assert calibrar.confidence([[0.9, [], []]]) == 0.0


def test_limiar_e_o_maior_que_cabe_nas_duas_validacoes():
    assert calibrar.choose({0.7: [0.05, 0.1], 0.8: [0.2, 0.25], 0.85: [0.1, 0.26]}) == 0.8
    assert calibrar.choose({0.5: [0.3, 0.1]}) is None


def test_instalar_confere_o_sha256_e_nao_deixa_resto(tmp_path):
    source, target = tmp_path / "origem.onnx", tmp_path / "models" / "leitor.onnx"
    source.write_bytes(b"modelo ficticio")
    good = hashlib.sha256(b"modelo ficticio").hexdigest()
    with pytest.raises(ValueError):
        instalar_leitor.install(source, target, "0" * 64)
    assert list(target.parent.iterdir()) == []
    assert instalar_leitor.install(source, target, good) == "instalado"
    assert instalar_leitor.install(source, target, good) == "já instalado"
    assert [p.name for p in target.parent.iterdir()] == ["leitor.onnx"]


def test_paginas_iguais_exigem_texto_confianca_e_caixa():
    line = {"text": "Livro de Teste", "confidence": 0.9, "bbox": [0, 0, 9, 9]}
    a = {"p": {"lines": [line], "ms": 1}}
    assert comparar_paginas.differences(a, {"p": {"lines": [dict(line)], "ms": 7}}) == (1, 0)
    assert comparar_paginas.differences(a, {"p": {"lines": [{**line, "confidence": 0.8}]}}) == (
        1,
        1,
    )
    assert comparar_paginas.differences(a, {"p": {"lines": []}}) == (1, 1)


def test_associacao_de_fotos_precisa_ser_um_a_um():
    assert comparar_paginas.assign({"a": {"x": 1, "y": 9}, "b": {"x": 8, "y": 2}}) == {
        "a": "x",
        "b": "y",
    }
    with pytest.raises(ValueError):
        comparar_paginas.assign({"a": {"x": 1, "y": 9}, "b": {"x": 1, "y": 2}})
