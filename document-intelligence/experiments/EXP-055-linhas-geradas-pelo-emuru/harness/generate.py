"""EXP-055 — gera as linhas limpas com o Emuru, em CPU, a partir da cópia local conferida.

O código do Emuru (lido antes, ver o relatório) é importado direto da cópia em
``D:/Leitorum-DI/modelos/emuru/emuru``, sem ``trust_remote_code``; tokenizador, configuração do T5 e
VAE apontam para as cópias locais, e o Hugging Face fica sem rede. Os SHA-256 do ``MODEL.json`` são
conferidos antes de carregar. A geração usa o laço com cache do ``fast.py``, conferido contra o
original (``fast-check.json``). Retomável: ``geracao.json`` guarda o tempo de cada linha pronta.
Ambiente ``emuru``.

Uso: ``python generate.py --only-pilot`` ou ``python generate.py --n 6000``
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import statistics
import sys
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

MODEL = Path("D:/Leitorum-DI/modelos/emuru")
WORK = Path("D:/Leitorum-DI/trabalho/exp-055")
MIN_FREE = 2e9  # antes de carregar o modelo
MIN_FREE_LINE = 0.5e9  # por linha, com o modelo já na memória (~3 GB)


def check_hashes() -> None:
    manifest = json.loads((MODEL / "MODEL.json").read_text("utf-8"))
    for name, repo in manifest["repos"].items():
        for rel, meta in repo["files"].items():
            digest = hashlib.sha256()
            with (MODEL / name / rel).open("rb") as handle:
                for block in iter(lambda: handle.read(1 << 20), b""):
                    digest.update(block)
            if digest.hexdigest() != meta["sha256"]:
                raise SystemExit(f"hash diferente: {name}/{rel}")


def load_model():
    import torch

    pkg = MODEL / "emuru"
    spec = importlib.util.spec_from_file_location(
        "emuru_local", pkg / "__init__.py", submodule_search_locations=[str(pkg)]
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules["emuru_local"] = module
    spec.loader.exec_module(module)
    config = module.EmuruConfig.from_pretrained(pkg)
    config.t5_name_or_path = str(MODEL / "t5-large")
    config.vae_name_or_path = str(MODEL / "emuru_vae")
    config.tokenizer_name_or_path = str(MODEL / "byt5-small")
    model = module.Emuru.from_pretrained(pkg, config=config)
    model.eval()
    torch.set_num_threads(4)
    return model


def wait_ram(psutil, minimum: float = MIN_FREE) -> None:
    while psutil.virtual_memory().available < minimum:
        print("esperando memória livre", flush=True)
        time.sleep(30)


def style_tensor(path: str):
    from PIL import Image
    from torchvision.transforms import functional as tvf

    with Image.open(path) as image:
        tensor = tvf.to_tensor(image.convert("RGB"))
    return tvf.normalize(tensor, [0.5] * 3, [0.5] * 3)


def main(argv: list[str] | None = None) -> int:
    import psutil
    import torch

    parser = argparse.ArgumentParser()
    parser.add_argument("--only-pilot", action="store_true")
    parser.add_argument("--n", type=int, default=0)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    frases = json.loads((WORK / "frases.json").read_text("utf-8"))
    if args.only_pilot:
        todo = [f for f in frases if f["pilot"]]
    else:
        todo = [f for f in frases if not f["pilot"]][: args.n]
    styles = {s["id"]: s for s in json.loads((WORK / "estilos.json").read_text("utf-8"))}
    out = WORK / "emuru-limpo"
    out.mkdir(parents=True, exist_ok=True)
    log_path = WORK / "geracao.json"
    log = json.loads(log_path.read_text("utf-8")) if log_path.is_file() else {}
    pending = [f for f in todo if f["id"] not in log]
    print(f"{len(todo)} linhas, {len(pending)} a gerar", flush=True)
    if pending:
        spec = importlib.util.spec_from_file_location(
            "exp055_fast", Path(__file__).with_name("fast.py")
        )
        fast = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fast)
        check_hashes()
        wait_ram(psutil)
        model = load_model()
        for count, f in enumerate(pending, 1):
            wait_ram(psutil, MIN_FREE_LINE)
            style = styles[f["style"]]
            seed = int(hashlib.sha256(f["seed"].encode()).hexdigest()[:8], 16)
            torch.manual_seed(seed)
            start = time.perf_counter()
            image = fast.generate_cached(
                model, style["text"], f["text"], style_tensor(style["image"]), max_new_tokens=256
            )
            seconds = round(time.perf_counter() - start, 2)
            empty = image.width < 8
            if not empty:
                image.convert("L").save(out / f"{f['id']}.png")
            log[f["id"]] = {"s": seconds, "w": image.width, "vazia": empty}
            tmp = log_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(log), "utf-8")
            tmp.replace(log_path)
            if count % 10 == 0 or count == len(pending):
                print(f"{count}/{len(pending)} última {seconds} s", flush=True)
    done = [log[f["id"]] for f in todo if f["id"] in log]
    peak = psutil.Process().memory_info().peak_wset / 1e9 if pending else None
    summary_path = WORK / "geracao-resumo.json"
    summary = json.loads(summary_path.read_text("utf-8")) if summary_path.is_file() else {}
    key = "piloto" if args.only_pilot else "geracao"
    previous = summary.get(key, {}).get("pico_gb") or 0
    summary[key] = {
        "linhas": len(done),
        "mediana_s": round(statistics.median(d["s"] for d in done), 2) if done else None,
        "total_h": round(sum(d["s"] for d in done) / 3600, 2),
        "vazias": sum(d["vazia"] for d in done),
        "pico_gb": round(max(previous, peak or 0), 3),
    }
    summary_path.write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary[key]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
