import os
import sys
from pathlib import Path

from huggingface_hub import hf_hub_download

ROOT = Path("/studio/models")

ENGLISH_REV = "749d1c1a46eb10492095d68fbcf55691ccf137cd"
TELUGU_REV = "fb652a96e508091045890dae5bb99fe511facbcf"
VOCOS_REV = "0feb3fdd929bcd6649e0e7c5a688cf7dd012ef21"


def download(repo, revision, files, **kwargs):
    print(f"\nRepository: {repo}", flush=True)
    print(f"Revision: {revision}", flush=True)

    for filename, expected_size in files.items():
        print(f"\nChecking: {filename}", flush=True)

        options = dict(
            repo_id=repo,
            revision=revision,
            filename=filename,
            **kwargs,
        )

        try:
            path = Path(hf_hub_download(
                **options, local_files_only=True
            ))
        except Exception:
            path = None

        if path is None or path.stat().st_size != expected_size:
            path = Path(hf_hub_download(
                **options,
                force_download=path is not None,
            ))

        if path.stat().st_size != expected_size:
            raise RuntimeError(f"Incorrect file size: {filename}")

        print(f"VERIFIED: {filename}", flush=True)


def english():
    target = ROOT / "english/chatterbox-turbo"
    target.mkdir(parents=True, exist_ok=True)

    download(
        "ResembleAI/chatterbox-turbo",
        ENGLISH_REV,
        {
            "added_tokens.json": 418,
            "conds.pt": 169454,
            "merges.txt": 456318,
            "README.md": 9544,
            "s3gen_meanflow.safetensors": 1064875036,
            "special_tokens_map.json": 470,
            "t3_turbo_v1.safetensors": 1915480052,
            "t3_turbo_v1.yaml": 8457,
            "tokenizer_config.json": 3878,
            "ve.safetensors": 5695784,
            "vocab.json": 999186,
        },
        local_dir=str(target),
    )

    (target / "revision.txt").write_text(ENGLISH_REV + "\n")


def telugu():
    cache = ROOT / "telugu/huggingface/hub"
    cache.mkdir(parents=True, exist_ok=True)

    download(
        "ai4bharat/IndicF5",
        TELUGU_REV,
        {
            "checkpoints/vocab.txt": 11283,
            "config.json": 350,
            "model.py": 5774,
            "model.safetensors": 1402789408,
        },
        cache_dir=str(cache),
    )

    download(
        "charactr/vocos-mel-24khz",
        VOCOS_REV,
        {
            "config.yaml": 461,
            "pytorch_model.bin": 54365991,
        },
        cache_dir=str(cache),
    )

    for repo, revision in [
        ("models--ai4bharat--IndicF5", TELUGU_REV),
        ("models--charactr--vocos-mel-24khz", VOCOS_REV),
    ]:
        refs = cache / repo / "refs"
        refs.mkdir(parents=True, exist_ok=True)
        (refs / "main").write_text(revision)


if __name__ == "__main__":
    edition = sys.argv[1]

    if edition == "english":
        english()
    elif edition == "telugu":
        telugu()
    else:
        raise SystemExit("Expected english or telugu")

    print(f"\nMODEL DOWNLOAD COMPLETE: {edition.upper()}")
