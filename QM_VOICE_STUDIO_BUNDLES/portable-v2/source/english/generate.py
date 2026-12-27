import argparse
import os
import time
from pathlib import Path

os.environ.setdefault("HF_HOME", "/studio/models/english/huggingface")
os.environ.setdefault("TORCH_HOME", "/studio/models/english/torch")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

parser = argparse.ArgumentParser(
    description="QM English Voice Engine - Chatterbox Turbo"
)

parser.add_argument("--voice")
parser.add_argument("--text", type=Path)
parser.add_argument("--output", type=Path)
parser.add_argument("--voices-root", type=Path,
                    default=Path("/studio/voices/english"))
parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
parser.add_argument("--seed", type=int, default=42)
parser.add_argument("--list-voices", action="store_true")

args = parser.parse_args()
if args.device == "cpu":
    os.environ["CUDA_VISIBLE_DEVICES"] = ""

root = args.voices_root.resolve()

def discover_voices(root):
    profiles = {}

    for folder in root.rglob("*"):
        if not folder.is_dir():
            continue

        if not folder.resolve().is_relative_to(root):
            continue

        candidates = [
            folder / "reference.wav",
            folder / f"{folder.name}_reference.wav"
        ]

        for reference in candidates:
            if (reference.is_file()
                and reference.resolve().is_relative_to(root)):
                name = folder.relative_to(root).as_posix()
                profiles[name] = reference.resolve()
                break

    return profiles

voices = discover_voices(root)

if args.list_voices:
    print("Available English voices:")
    for name in sorted(voices):
        print(name)
    print("Total voices:", len(voices))
    raise SystemExit(0)

if not args.voice or not args.text or not args.output:
    parser.error("--voice, --text and --output are required")

if args.voice not in voices:
    parser.error(f"Unknown voice: {args.voice}")

if not args.text.is_file():
    parser.error("Text file does not exist")

text = args.text.read_text(encoding="utf-8").strip()

if not text:
    parser.error("Text file is empty")

reference = voices[args.voice]

import torch
import torchaudio
from chatterbox.tts_turbo import ChatterboxTurboTTS

# QM portable compute mode v1
if args.device == "auto":
    args.device = "cuda" if torch.cuda.is_available() else "cpu"
if args.device == "cuda" and not torch.cuda.is_available():
    parser.error("CUDA requested but unavailable inside this container; use --device cpu or auto")
print("Device:", args.device.upper(), flush=True)

torch.set_num_threads(6)
torch.set_num_interop_threads(2)
torch.manual_seed(args.seed)

if args.device == "cuda":
    torch.cuda.manual_seed_all(args.seed)
    torch.cuda.reset_peak_memory_stats()

def synchronize():
    if args.device == "cuda":
        torch.cuda.synchronize()

print("QM English Voice Engine")
print("Model: Chatterbox Turbo")
print("Voice:", args.voice)
print("Reference:", reference)
print("Loading model...")

start = time.perf_counter()

model = ChatterboxTurboTTS.from_local(
    Path("/studio/models/english/chatterbox-turbo"),
    device=args.device
)

synchronize()

print("Model loading time:",
      round(time.perf_counter() - start, 2), "seconds")

print("Generating speech...")
print("Text:", text)

synchronize()
start = time.perf_counter()

with torch.inference_mode():
    wav = model.generate(
        text,
        audio_prompt_path=str(reference)
    )

synchronize()
elapsed = time.perf_counter() - start

assert wav.numel() > 0, "Empty audio"
assert torch.isfinite(wav).all(), "Invalid audio"

args.output.parent.mkdir(parents=True, exist_ok=True)

torchaudio.save(
    str(args.output),
    wav.cpu(),
    model.sr,
    encoding="PCM_S",
    bits_per_sample=16
)

duration = wav.shape[-1] / model.sr

print("\n----- Generation Results -----")
print("Voice:", args.voice)
print("Sample rate:", model.sr)
print("Audio duration:", round(duration, 2), "seconds")
print("Generation time:", round(elapsed, 2), "seconds")
print("Real-time factor:", round(elapsed / duration, 2))

if args.device == "cuda":
    print("Peak allocated VRAM:",
          round(torch.cuda.max_memory_allocated() / 1024**2, 2),
          "MiB")
    print("Peak reserved VRAM:",
          round(torch.cuda.max_memory_reserved() / 1024**2, 2),
          "MiB")

print("Output:", args.output)
print("English generation: SUCCESS")
