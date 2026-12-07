"""EXP-056 — gera as linhas limpas com o Emuru, com o teto por frase e a nova tentativa.

O carregamento, a conferência dos hashes e o tensor do estilo são os do ``generate.py`` do EXP-055
(cópia local, sem rede, sem ``trust_remote_code``). ``generate_stop`` é o laço com cache do
``fast.py`` do EXP-055, copiado, que devolve também se o gerador parou sozinho. Cada frase tenta os
3 estilos sorteados, em ordem, até um parar com uma linha não vazia; o tempo é somado. Retomável:
``geracao.json`` guarda cada frase pronta. Ambiente ``emuru``.

Uso: ``python gen.py --only-pilot`` ou ``python gen.py --n 6000``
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
from collections.abc import Callable
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

WORK = Path("D:/Leitorum-DI/trabalho/exp-056")
EXP055 = Path(__file__).resolve().parents[2] / "EXP-055-linhas-geradas-pelo-emuru" / "harness"
MIN_WIDTH = 8


def attempts(run_one: Callable[[int, str], tuple], style_ids: list[str]) -> dict:
    """Tenta cada estilo em ordem (``run_one(tentativa, estilo) -> (imagem, parou, segundos)``) até
    um parar com pelo menos 8 px de largura. Sem nenhum, a frase falha (``image`` é ``None``)."""
    total = 0.0
    for index, style in enumerate(style_ids):
        image, stopped, seconds = run_one(index, style)
        total += seconds
        if stopped and image.width >= MIN_WIDTH:
            return {
                "image": image,
                "parou": True,
                "tentativas": index + 1,
                "estilo": style,
                "s": round(total, 2),
            }
    return {
        "image": None,
        "parou": False,
        "tentativas": len(style_ids),
        "estilo": None,
        "s": round(total, 2),
    }


def generate_stop(model, style_text: str, gen_text: str, style_img, max_new_tokens: int):
    """O ``generate_cached`` do EXP-055, devolvendo ``(imagem, parou)``."""
    import torch
    from einops import repeat
    from torchvision.transforms import functional as tvf

    with torch.inference_mode():
        if style_img.ndim == 3:
            style_img = style_img.unsqueeze(0)
        input_ids = model.tokenizer([style_text + " " + gen_text], return_tensors="pt").input_ids
        _, z_sequence, _ = model._img_encode(style_img)
        length = int(torch.tensor(style_img.size(-1) / 8).ceil().item())
        canvas = z_sequence[:, :length]
        sos = repeat(model.sos.weight, "1 d -> b 1 d", b=1)
        pad_token = repeat(model.padding_token, "1 d -> b 1 d", b=1)
        stop = -1
        t5 = model.T5
        encoder_outputs = t5.encoder(input_ids=input_ids)
        embeds = torch.cat([sos, model.vae_to_t5(canvas)], dim=1)
        past = None
        stopping_after, patience = 10, 1
        for _ in range(length, length + max_new_tokens):
            out = t5(
                encoder_outputs=encoder_outputs,
                decoder_inputs_embeds=embeds,
                past_key_values=past,
                use_cache=True,
            )
            past = out.past_key_values
            new = model.t5_to_vae(out.logits[:, -1:])
            canvas = torch.cat([canvas, new], dim=1)
            embeds = model.vae_to_t5(new)
            similarity = torch.nn.functional.cosine_similarity(canvas, pad_token, dim=-1)
            windows = (similarity > model.padding_token_threshold).unfold(
                1, min(stopping_after, similarity.size(-1)), 1
            )
            sums = windows.to(torch.int).sum(dim=2)
            idx = (sums[0] > (stopping_after - patience)).nonzero(as_tuple=True)[0]
            if idx.numel() > 0:
                stop = idx[0].item()
                break
        imgs = torch.clamp(model.vae.decode(model.z_rearrange(canvas)).sample, -1, 1)
        imgs = (imgs + 1) / 2
        image = tvf.to_pil_image(imgs[0, ..., style_img.size(-1) : stop * 8].detach().cpu())
    return image, stop >= 0


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


def main(argv: list[str] | None = None) -> int:
    import psutil
    import torch

    parser = argparse.ArgumentParser()
    parser.add_argument("--only-pilot", action="store_true")
    parser.add_argument("--n", type=int, default=0)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    spec = importlib.util.spec_from_file_location("exp055_generate", EXP055 / "generate.py")
    g55 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g55)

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
    print(f"{len(todo)} frases, {len(pending)} a gerar", flush=True)
    if pending:
        g55.check_hashes()
        g55.wait_ram(psutil, g55.MIN_FREE)
        model = g55.load_model()
        for count, f in enumerate(pending, 1):
            g55.wait_ram(psutil, g55.MIN_FREE_LINE)

            def run_one(index: int, style_id: str, f=f):
                style = styles[style_id]
                torch.manual_seed(_seed(f"{f['seed']}-{index}"))
                start = time.perf_counter()
                image, stopped = generate_stop(
                    model, style["text"], f["text"], g55.style_tensor(style["image"]), f["cap"]
                )
                return image, stopped, time.perf_counter() - start

            result = attempts(run_one, f["styles"])
            if result["image"] is not None:
                result["image"].convert("L").save(out / f"{f['id']}.png")
            log[f["id"]] = {
                "s": result["s"],
                "w": result["image"].width if result["image"] is not None else 0,
                "vazia": result["image"] is None,
                "parou": result["parou"],
                "tentativas": result["tentativas"],
                "estilo": result["estilo"],
            }
            tmp = log_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(log), "utf-8")
            tmp.replace(log_path)
            if count % 10 == 0 or count == len(pending):
                print(f"{count}/{len(pending)} última {result['s']} s", flush=True)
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
        "nao_pararam": sum(not d["parou"] for d in done),
        "com_nova_tentativa": sum(d["tentativas"] > 1 for d in done),
        "pico_gb": round(max(previous, peak or 0), 3),
    }
    summary_path.write_text(json.dumps(summary, indent=1), "utf-8")
    print(json.dumps(summary[key]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
