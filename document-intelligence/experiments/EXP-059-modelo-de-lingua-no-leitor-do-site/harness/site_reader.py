"""EXP-059 — o preparo da linha e o guloso do motor do Leitorum, copiados sem mudança de
``caderno-leitura-0.1/motor/leitorum_motor/pipeline.py`` (o motor fica fora do subprojeto e não é
alterado). O teste confere, pela árvore sintática, que as cópias são iguais às originais.
"""

from __future__ import annotations

import math

import cv2
import numpy as np

MIN_HEIGHT = 32


def rec_input(image: np.ndarray, extra: int) -> np.ndarray:
    """Linha → tensor (1, 3, 48, W): altura 48, proporção mantida, [-1, 1], margem à direita."""
    h, w = image.shape[:2]
    resized_w = max(1, math.ceil(48 * w / h))
    resized = cv2.resize(image, (resized_w, 48)).astype(np.float32)
    resized = (resized.transpose(2, 0, 1) / 255 - 0.5) / 0.5
    width = math.ceil(max(320, resized_w + extra) / 32) * 32
    out = np.zeros((1, 3, 48, width), dtype=np.float32)
    out[0, :, :, :resized_w] = resized
    return out


def ctc_greedy(probs: np.ndarray, characters: list[str]) -> tuple[str, float]:
    """Decodificação gulosa do CTC; confiança = média das probabilidades dos símbolos mantidos."""
    tokens = probs.argmax(-1)
    text, confidences, previous = [], [], None
    for position, token in enumerate(tokens):
        if token != previous and token != 0:
            text.append(characters[token])
            confidences.append(float(probs[position, token]))
        previous = token
    return "".join(text), float(np.mean(confidences)) if confidences else 0.0


def prepare_line(image: np.ndarray, min_height: int = MIN_HEIGHT) -> np.ndarray:
    """Amplia 2× o recorte baixo demais (regra do EXP-010)."""
    if image.shape[0] < min_height:
        return cv2.resize(image, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    return image
