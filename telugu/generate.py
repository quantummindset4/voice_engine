import os

os.environ["HF_HOME"] = "/studio/models/telugu/huggingface"
os.environ["TORCH_HOME"] = "/studio/models/telugu/torch"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ.pop("TORCHDYNAMO_DISABLE", None)

import argparse
import time
import torch
import numpy as np
import soundfile as sf
from pathlib import Path
from transformers import AutoModel

parser = argparse.ArgumentParser()
parser.add_argument("--voice")
parser.add_argument("--voices-root", type=Path,
                    default=Path("/studio/voices/telugu"))
parser.add_argument("--list-voices", action="store_true")
parser.add_argument("--mode", choices=["fast", "quality"], default="fast")
parser.add_argument("--text")
parser.add_argument("--output")
parser.add_argument("--speed", type=float, default=1.0)
args = parser.parse_args()
if not 0.75 <= args.speed <= 1.25:
    parser.error("Speed must be between 0.75 and 1.25")

root = args.voices_root.resolve()

if not root.is_dir():
    parser.error(f"Voice root not found: {root}")

def find_reference(folder):
    for name in ("reference.wav", f"{folder.name}_reference.wav"):
        audio = folder / name
        if audio.is_file():
            return audio
    return None

if args.list_voices:
    print("Voice root:", root)
    print("Available voices:")

    for transcript in sorted(root.rglob("reference.txt")):
        folder = transcript.parent
        if find_reference(folder):
            print(" -", folder.relative_to(root))

    raise SystemExit(0)

if not all([args.voice, args.text, args.output]):
    parser.error("--voice, --text and --output are required")

base = (root / args.voice).resolve()

if not base.is_relative_to(root):
    parser.error("Voice must be inside the voice root")

ref_audio = find_reference(base)

if ref_audio is None or not (base / "reference.txt").is_file():
    parser.error(f"Incomplete voice profile: {base}")

torch.set_num_threads(6)

assert torch.cuda.is_available(), "CUDA unavailable"

original_compile = torch.compile

def eager_compile(*args, **kwargs):
    kwargs["backend"] = "eager"
    return original_compile(*args, **kwargs)

torch.compile = eager_compile

print("Loading IndicF5...", flush=True)

model, info = AutoModel.from_pretrained(
    "ai4bharat/IndicF5",
    trust_remote_code=True,
    revision="fb652a96e508091045890dae5bb99fe511facbcf",
    local_files_only=True,
    output_loading_info=True
)

assert not info["missing_keys"]
assert not info["unexpected_keys"]
assert not info["mismatched_keys"]

model = model.to("cuda").eval()

assert {str(p.device) for p in model.parameters()} == {"cuda:0"}

steps = 16 if args.mode == "fast" else 32

scope = model.forward.__func__.__globals__
original_infer = scope["infer_process"]

def configured_infer(*infer_args, **kwargs):
    kwargs["nfe_step"] = steps
    kwargs["speed"] = args.speed
    return original_infer(*infer_args, **kwargs)

scope["infer_process"] = configured_infer



ref_text = (base / "reference.txt").read_text(
    encoding="utf-8"
).strip()

text = Path(args.text).read_text(encoding="utf-8").strip()

assert text, "Input text is empty"

print("Voice:", args.voice)
print("Mode:", args.mode)
print("Sampling steps:", steps)
print("Speaking speed:", args.speed)
print("Generating...", flush=True)

torch.cuda.synchronize()
torch.cuda.reset_peak_memory_stats()

start = time.perf_counter()

with torch.inference_mode():
    audio = model(
        text,
        ref_audio_path=str(ref_audio),
        ref_text=ref_text
    )

torch.cuda.synchronize()
elapsed = time.perf_counter() - start

audio = np.asarray(audio)

if audio.dtype == np.int16:
    audio = audio.astype(np.float32) / 32768.0

sf.write(args.output, audio, 24000)

print("Generation time:", round(elapsed, 2), "seconds")
print("Audio duration:", round(len(audio)/24000, 2), "seconds")
print("Peak VRAM:", round(torch.cuda.max_memory_reserved()/1024**2), "MiB")
print("SUCCESS:", args.output)
