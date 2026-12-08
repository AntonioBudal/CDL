"""EXP-054 — o Qwen3-VL-4B local lê as linhas da medida, uma por pedido.

O servidor é o ``vlm_server.py`` do EXP-027 (confere os SHA-256 do ``MODEL.json`` e sobe o
``llama-server`` só em 127.0.0.1). Cada linha vai em PNG, com 96 px de altura e o lado maior até
1.600 px, com o prompt fixo, temperatura 0 e no máximo 128 tokens. Retomável: ``vlm.json`` guarda o
texto e o tempo de cada linha pronta (fora do Git). No fim, o pico de memória do ``llama-server``
vai para ``custo.json`` e o servidor é encerrado. Ambiente do subprojeto (stdlib e PIL).

Uso: ``python vlm_lines.py``
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import re
import statistics
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path
from urllib import error, request

WORK = Path("D:/Leitorum-DI/trabalho/exp-054")
MODELS = Path("C:/Users/User/caderno/document-intelligence/models/exp-027")
EXP027 = Path(__file__).resolve().parents[2] / "EXP-027-analise-50-paginas" / "harness"
URL = "http://127.0.0.1:8080"
SETS = ("autor", "bressay", "gnhk")
HEIGHT, MAX_SIDE, MAX_TOKENS = 96, 1600, 128
SERVER_MB, LINE_MB = 3000, 200  # 4.500 e 1.500 na spec; baixados em 2026-12-07 (relatório)
PROMPT = (
    "Transcreva fielmente o texto manuscrito desta imagem, no idioma em que está escrito, mantendo "
    "acentos, maiúsculas e pontuação. Responda só com a transcrição, sem explicar nem corrigir."
)
_WRAPPERS = (('"', '"'), ("'", "'"), ("`", "`"), ("“", "”"), ("«", "»"))
_FENCE = re.compile(r"^```[^\n]*\n(.*?)\n?```$", re.DOTALL)


def scaled_size(width: int, height: int) -> tuple[int, int]:
    """Altura de 96 px; se o lado maior passar de 1.600 px, reduz tudo na mesma proporção."""
    w, h = width * HEIGHT / height, float(HEIGHT)
    factor = min(1.0, MAX_SIDE / max(w, h))
    return max(1, round(w * factor)), max(1, round(h * factor))


def clean(text: str) -> str:
    """Tira um bloco de código ou as aspas/crases que envolvem a resposta inteira; quebras de
    linha viram espaço."""
    text = text.strip()
    fence = _FENCE.match(text)
    if fence:
        text = fence.group(1).strip()
    for left, right in _WRAPPERS:
        if len(text) >= 2 and text.startswith(left) and text.endswith(right):
            inner = text[len(left) : -len(right)]
            if left not in inner and right not in inner:
                text = inner.strip()
            break
    return " ".join(text.split())


def line_image(path: str) -> str:
    from PIL import Image

    with Image.open(path) as image:
        image = image.convert("RGB")
        image = image.resize(scaled_size(*image.size), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, "PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def ask(image_b64: str) -> str:
    payload = {
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{image_b64}"},
                    },
                    {"type": "text", "text": PROMPT},
                ],
            }
        ],
        "temperature": 0,
        "max_tokens": MAX_TOKENS,
    }
    req = request.Request(
        f"{URL}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=600) as response:  # noqa: S310 — só 127.0.0.1
        body = json.loads(response.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"] or ""


def _available_mb():
    sys.path.insert(0, str(EXP027))
    spec = importlib.util.spec_from_file_location(
        "exp027_vlm_reference", EXP027 / "vlm_reference.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.available_mb


def _wait(available_mb, minimum: float) -> None:
    while (available_mb() or 0) < minimum:
        print("esperando memória livre", flush=True)
        time.sleep(30)


def _healthy() -> bool:
    try:
        with request.urlopen(f"{URL}/health", timeout=5) as response:  # noqa: S310
            return response.status == 200
    except (error.URLError, OSError):
        return False


def _child_server() -> int | None:
    # o python do venv é um lançador: o llama-server é neto do Popen, não filho
    out = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "(Get-CimInstance Win32_Process -Filter \"Name='llama-server.exe'\" | "
            "Where-Object { $_.CommandLine -like '*--port 8080*' }).ProcessId",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    value = out.stdout.strip()
    return int(value) if value.isdigit() else None


def _peak_gb(pid: int) -> float | None:
    out = subprocess.run(
        ["powershell", "-NoProfile", "-Command", f"(Get-Process -Id {pid}).PeakWorkingSet64"],
        capture_output=True,
        text=True,
        check=False,
    )
    value = out.stdout.strip()
    return round(int(value) / 1e9, 3) if value.isdigit() else None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if _healthy():
        raise SystemExit("já há um servidor na porta 8080")
    available_mb = _available_mb()
    items = []
    for name in SETS:
        for item in json.loads((WORK / "medida" / f"{name}.json").read_text("utf-8")):
            items.append((f"{name}:{item['id']}", item))
    cache_path = WORK / "vlm.json"
    cache = json.loads(cache_path.read_text("utf-8")) if cache_path.is_file() else {}
    pending = [(key, item) for key, item in items if key not in cache]
    print(f"{len(items)} linhas, {len(pending)} a ler", flush=True)
    peak = None
    if pending:
        _wait(available_mb, SERVER_MB)
        log = (WORK / "servidor.log").open("w", encoding="utf-8")
        server = subprocess.Popen(
            [
                sys.executable,
                str(EXP027 / "vlm_server.py"),
                "--copy",
                str(MODELS / "qwen3-vl-4b"),
                "--llama",
                str(MODELS / "llama.cpp-b12444"),
                "--ctx",
                "4096",
                "--threads",
                "4",
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        child = None
        try:
            while not _healthy():
                if server.poll() is not None:
                    raise SystemExit("o servidor não subiu; ver servidor.log")
                time.sleep(5)
            child = _child_server()
            print("servidor pronto", flush=True)
            for count, (key, item) in enumerate(pending, 1):
                _wait(available_mb, LINE_MB)
                start = time.perf_counter()
                raw = ask(line_image(item["image"]))
                cache[key] = {"hyp": clean(raw), "s": round(time.perf_counter() - start, 2)}
                tmp = cache_path.with_suffix(".tmp")
                tmp.write_text(json.dumps(cache, ensure_ascii=False), "utf-8")
                tmp.replace(cache_path)
                if count % 20 == 0 or count == len(pending):
                    print(f"{count}/{len(pending)} última {cache[key]['s']} s", flush=True)
            if child:
                peak = _peak_gb(child)
        finally:
            if child:
                subprocess.run(["taskkill", "/PID", str(child), "/F"], capture_output=True)
            server.terminate()
            log.close()
    cost_path = WORK / "custo.json"
    cost = json.loads(cost_path.read_text("utf-8")) if cost_path.is_file() else {}
    seconds = [cache[key]["s"] for key, _ in items if key in cache]
    cost.update(
        {
            "linhas": len(seconds),
            "mediana_s": round(statistics.median(seconds), 2) if seconds else None,
            "total_h": round(sum(seconds) / 3600, 2),
            "pico_gb": max(p for p in (cost.get("pico_gb"), peak) if p is not None)
            if (cost.get("pico_gb") or peak)
            else None,
            "prompt_sha256": hashlib.sha256(PROMPT.encode("utf-8")).hexdigest(),
        }
    )
    cost_path.write_text(json.dumps(cost, indent=1), "utf-8")
    print(json.dumps(cost))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
