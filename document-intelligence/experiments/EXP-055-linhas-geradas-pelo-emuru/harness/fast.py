"""EXP-055 — a geração do Emuru com cache, para caber em CPU.

O ``_generate`` original recalcula o T5-large inteiro (codificador e todo o decodificador) a cada
fatia de 8 px. Aqui o codificador roda uma vez e o decodificador guarda o passado
(``past_key_values``); o resto é o mesmo laço: mesmos limites, mesmo critério de parada sobre a
tela inteira, mesma decodificação pelo VAE e o mesmo corte. ``check`` compara com o original.
Ambiente ``emuru``.

Uso: ``python fast.py --check 3`` (compara nas 3 primeiras frases do piloto)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time

import torch
from einops import repeat
from torchvision.transforms import functional as tvf


@torch.inference_mode()
def generate_cached(model, style_text: str, gen_text: str, style_img, max_new_tokens: int = 256):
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
    return tvf.to_pil_image(imgs[0, ..., style_img.size(-1) : stop * 8].detach().cpu())


def main(argv: list[str] | None = None) -> int:
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "exp055_generate", Path(__file__).with_name("generate.py")
    )
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)

    parser = argparse.ArgumentParser()
    parser.add_argument("--check", type=int, default=3)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    frases = [f for f in json.loads((gen.WORK / "frases.json").read_text("utf-8")) if f["pilot"]]
    styles = {s["id"]: s for s in json.loads((gen.WORK / "estilos.json").read_text("utf-8"))}
    gen.check_hashes()
    model = gen.load_model()
    rows = []
    for f in frases[: args.check]:
        style = styles[f["style"]]
        seed = int(hashlib.sha256(f["seed"].encode()).hexdigest()[:8], 16)
        tensor = gen.style_tensor(style["image"])
        torch.manual_seed(seed)
        t0 = time.perf_counter()
        fast = generate_cached(model, style["text"], f["text"], tensor)
        t_fast = time.perf_counter() - t0
        torch.manual_seed(seed)
        t0 = time.perf_counter()
        slow = model.generate(
            style_text=style["text"], gen_text=f["text"], style_img=tensor, max_new_tokens=256
        )
        t_slow = time.perf_counter() - t0
        a, b = tvf.to_tensor(fast.convert("L")), tvf.to_tensor(slow.convert("L"))
        same = a.shape == b.shape
        diff = float((a - b).abs().mean()) if same else None
        rows.append(
            {
                "id": f["id"],
                "largura": [fast.width, slow.width],
                "dif_media": diff,
                "s": [round(t_fast, 1), round(t_slow, 1)],
            }
        )
        print(json.dumps(rows[-1]), flush=True)
    (gen.WORK / "fast-check.json").write_text(json.dumps(rows, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
