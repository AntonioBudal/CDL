"""EXP-055 — cópia exata do Emuru no D:, com a revisão fixada e o SHA-256 de cada arquivo.

``--code-only`` baixa só o código e a configuração (para ler antes de qualquer execução);
sem a opção, baixa os pesos do ``emuru`` e do ``emuru_vae``, só o tokenizador do ``byt5-small`` e só
o ``config.json`` do ``t5-large``, e grava o ``MODEL.json``. Ambiente ``emuru``.

Uso: ``python fetch_model.py [--code-only]``
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

DEST = Path("D:/Leitorum-DI/modelos/emuru")
REPOS = {
    "emuru": ("blowing-up-groundhogs/emuru", None),
    "emuru_vae": ("blowing-up-groundhogs/emuru_vae", None),
    "byt5-small": (
        "google/byt5-small",
        ["config.json", "special_tokens_map.json", "tokenizer_config.json", "added_tokens.json"],
    ),
    "t5-large": ("google-t5/t5-large", ["config.json"]),
}
CODE = ["config.json", "configuration_emuru.py", "modeling_emuru.py", "__init__.py", "README.md"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    from huggingface_hub import HfApi, snapshot_download

    parser = argparse.ArgumentParser()
    parser.add_argument("--code-only", action="store_true")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    api = HfApi()
    manifest = {"repos": {}}
    names = ["emuru"] if args.code_only else list(REPOS)
    for name in names:
        repo, patterns = REPOS[name]
        info = api.model_info(repo)
        if args.code_only:
            patterns = CODE
        elif name == "emuru":
            patterns = [*CODE, "model.safetensors"]
        elif name == "emuru_vae":
            patterns = ["config.json", "*.safetensors", "README.md"]
        local = DEST / name
        snapshot_download(repo, revision=info.sha, local_dir=local, allow_patterns=patterns)
        files = {
            str(p.relative_to(local)).replace("\\", "/"): {
                "bytes": p.stat().st_size,
                "sha256": sha256(p),
            }
            for p in sorted(local.rglob("*"))
            if p.is_file() and ".cache" not in p.parts
        }
        manifest["repos"][name] = {
            "repo": repo,
            "revision": info.sha,
            "license": getattr(info.card_data, "license", None) if info.card_data else None,
            "files": files,
        }
        print(name, info.sha, len(files), sum(f["bytes"] for f in files.values()))
    out = DEST / ("CODE.json" if args.code_only else "MODEL.json")
    out.write_text(json.dumps(manifest, indent=1), "utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
