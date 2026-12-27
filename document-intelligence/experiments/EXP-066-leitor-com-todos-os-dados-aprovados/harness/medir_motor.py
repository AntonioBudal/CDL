"""Feature 140 do Leitorum (SC-002 a SC-005): mede o motor em páginas inteiras. Só imprime números.

* ``sinteticas``: desenha as quatro páginas fictícias da spec 124 (3, 29, 72 e 133 linhas).
* ``ler <motor> <pasta de imagens> <saida.json>``: lê as páginas com um motor carregado uma vez
  (ambiente do motor); serve para comparar textos.
* ``custo <motor> <imagem> [vezes]``: tempo e pico de memória comprometida de um processo novo,
  como o backend o chama (job object do Windows, porque o ``python`` do ambiente abre um
  processo filho).
"""

from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes
from pathlib import Path

WORK = Path("D:/Leitorum-DI/trabalho/feature-140")
PAGES = {
    "3": (1200, 800, 3),
    "29": (3000, 4000, 29),
    "72": (3000, 4000, 72),
    "133": (3000, 4000, 133),
}
WORDS = (
    "Livro de Teste capítulo primeiro linha de exemplo com palavras simples para a leitura".split()
)


def synthetic() -> None:
    from PIL import Image, ImageDraw, ImageFont

    folder = WORK / "sinteticas"
    folder.mkdir(parents=True, exist_ok=True)
    for name, (width, height, count) in PAGES.items():
        image = Image.new("RGB", (width, height), "white")
        draw = ImageDraw.Draw(image)
        pitch = (height - 80) / count
        font = ImageFont.truetype("arial.ttf", int(min(pitch * 0.62, 80)))
        for i in range(count):
            text = f"{i + 1} " + " ".join(WORDS[(i + j) % len(WORDS)] for j in range(7))
            draw.text((60, 40 + i * pitch), text, fill="black", font=font)
        image.save(folder / f"{name}.png")


def read_all(motor: str, folder: str, out: str) -> None:
    sys.path.insert(0, str(Path(motor).resolve()))
    from leitorum_motor import pipeline

    if Path(motor).resolve() not in Path(pipeline.__file__).resolve().parents:
        raise SystemExit("motor errado no caminho")
    page = pipeline.PagePipeline(pipeline.load_config(Path(motor) / "config.json"))
    result = {}
    for image in sorted(Path(folder).iterdir()):
        read = page.read(image)
        result[image.stem] = {"lines": read["lines"], "ms": read["elapsed_ms"]}
        print(image.stem[-4:], len(read["lines"]), read["elapsed_ms"], flush=True)
    Path(out).write_text(json.dumps(result, ensure_ascii=False), "utf-8")


class _Limits(ctypes.Structure):
    _fields_ = [
        ("times", ctypes.c_int64 * 2),
        ("flags", wintypes.DWORD),
        ("min_ws", ctypes.c_size_t),
        ("max_ws", ctypes.c_size_t),
        ("active", wintypes.DWORD),
        ("affinity", ctypes.c_size_t),
        ("priority", wintypes.DWORD),
        ("scheduling", wintypes.DWORD),
        ("io", ctypes.c_uint64 * 6),
        ("process_limit", ctypes.c_size_t),
        ("job_limit", ctypes.c_size_t),
        ("peak_process", ctypes.c_size_t),
        ("peak_job", ctypes.c_size_t),
    ]


def cost(motor: str, image: str, times: str = "1") -> None:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel.QueryInformationJobObject.argtypes = [
        wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p,
    ]  # fmt: skip
    code = (
        "import sys; sys.path.insert(0, sys.argv.pop(1)); "
        "from leitorum_motor.__main__ import main; "
        "sys.stdin.read(); sys.exit(main())"
    )
    python = os.environ["MOTOR_PYTHON"]
    seconds, peaks = [], []
    for _ in range(int(times)):
        with tempfile.TemporaryDirectory() as tmp:
            job = kernel.CreateJobObjectW(None, None)
            command = [
                python,
                "-I",
                "-c",
                code,
                str(Path(motor).resolve()),
                "read",
                "--image",
                image,
            ]
            command += ["--out", f"{tmp}/out.json", "--config", str(Path(motor) / "config.json")]
            start = time.perf_counter()
            process = subprocess.Popen(command, stdin=subprocess.PIPE)
            # o motor só segue quando o stdin fecha, já dentro do job
            if not kernel.AssignProcessToJobObject(job, int(process._handle)):
                raise ctypes.WinError(ctypes.get_last_error())
            process.stdin.close()
            if process.wait():
                raise SystemExit(f"motor saiu com {process.returncode}")
            seconds.append(round(time.perf_counter() - start, 1))
            info = _Limits()
            if not kernel.QueryInformationJobObject(
                job, 9, ctypes.byref(info), ctypes.sizeof(info), None
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            peaks.append(round(info.peak_job / 2**20))
    print(json.dumps({"pagina": Path(image).stem, "s": seconds, "pico_mb": peaks}), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"sinteticas": synthetic, "ler": read_all, "custo": cost}[sys.argv[1]](*sys.argv[2:])
