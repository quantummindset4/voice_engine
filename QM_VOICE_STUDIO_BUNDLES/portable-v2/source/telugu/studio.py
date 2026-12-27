import os

os.environ.setdefault("HF_HOME", "/studio/models/telugu/huggingface")
os.environ.setdefault("TORCH_HOME", "/studio/models/telugu/torch")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ.pop("TORCHDYNAMO_DISABLE", None)

import argparse
import json
import time
from pathlib import Path


parser = argparse.ArgumentParser()
parser.add_argument("--job", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)
parser.add_argument(
    "--voices-root",
    type=Path,
    default=Path("/studio/voices/telugu")
)
parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
args = parser.parse_args()
if args.device == "cpu":
    os.environ["CUDA_VISIBLE_DEVICES"] = ""

import torch
import numpy as np
import soundfile as sf
from transformers import AutoModel

root = args.voices_root.resolve()
job = json.loads(args.job.read_text(encoding="utf-8"))
sections = job["sections"]

if not sections:
    raise ValueError("No narration sections")

# Validate all voice profiles before loading the model.

prepared = []

for section in sections:
    voice = section["voice"]
    folder = (root / voice).resolve()

    if not folder.is_relative_to(root):
        raise ValueError(f"Invalid voice path: {voice}")

    ref_audio = folder / "reference.wav"

    if not ref_audio.is_file():
        ref_audio = folder / f"{folder.name}_reference.wav"

    ref_text = folder / "reference.txt"

    if not ref_audio.is_file() or not ref_text.is_file():
        raise ValueError(f"Incomplete voice profile: {voice}")

    speed = float(section.get("speed", 1.0))
    volume_db = float(section.get("volume_db", 0.0))

    if not -12 <= volume_db <= 6:
        raise ValueError("Volume must be between -12 and +6 dB")
    pause = int(section.get("pause_ms", 0))
    mode = section.get("mode", "fast")
    text = section["text"].strip()

    if not 0.75 <= speed <= 1.25:
        raise ValueError(f"Invalid speed: {speed}")

    if not 0 <= pause <= 10000:
        raise ValueError(f"Invalid pause: {pause}")

    if mode not in ("fast", "quality"):
        raise ValueError(f"Invalid mode: {mode}")

    transcript = ref_text.read_text(encoding="utf-8").strip()

    if not text or not transcript:
        raise ValueError("Empty narration or reference text")

    prepared.append({
        "voice": voice,
        "text": text,
        "ref_audio": str(ref_audio),
        "ref_text": transcript,
        "speed": speed,
        "volume_db": volume_db,
        "pause_ms": pause,
        "steps": 16 if mode == "fast" else 32
    })

# Load IndicF5 only once.

# QM portable compute mode v1
if args.device == "auto":
    args.device = "cuda" if torch.cuda.is_available() else "cpu"
if args.device == "cuda" and not torch.cuda.is_available():
    parser.error("CUDA requested but unavailable inside this container; use --device cpu or auto")
print("Device:", args.device.upper(), flush=True)

torch.set_num_threads(6)


original_compile = torch.compile

def eager_compile(*a, **kw):
    kw["backend"] = "eager"
    return original_compile(*a, **kw)

torch.compile = eager_compile

print("Loading IndicF5 once...", flush=True)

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

model = model.to(args.device).eval()

assert {p.device.type for p in model.parameters()} == {args.device}

print("Checkpoint verification: PASSED")

# Configure inference separately for every section.

scope = model.forward.__func__.__globals__
original_infer = scope["infer_process"]

settings = {"speed": 1.0, "steps": 16}

def configured_infer(*a, **kw):
    kw["speed"] = settings["speed"]
    kw["nfe_step"] = settings["steps"]
    return original_infer(*a, **kw)

scope["infer_process"] = configured_infer

parts = []

if args.device == "cuda":
    torch.cuda.synchronize()
if args.device == "cuda":
    torch.cuda.reset_peak_memory_stats()

start = time.perf_counter()

for i, section in enumerate(prepared, 1):
    settings["speed"] = section["speed"]
    settings["steps"] = section["steps"]

    print(f"\nSection {i}/{len(prepared)}", flush=True)
    print("Voice:", section["voice"])
    print("Speed:", settings["speed"])
    print("Steps:", settings["steps"])

    section_start = time.perf_counter()

    with torch.inference_mode():
        audio = model(
            section["text"],
            ref_audio_path=section["ref_audio"],
            ref_text=section["ref_text"]
        )

    if args.device == "cuda":
        torch.cuda.synchronize()

    audio = np.asarray(audio)

    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0
    else:
        audio = audio.astype(np.float32)

    if audio.ndim != 1 or not audio.size:
        raise ValueError("Invalid generated audio")

    if not np.isfinite(audio).all():
        raise ValueError("Non-finite audio samples")

    audio *= 10 ** (section["volume_db"] / 20)
    parts.append(audio)

    pause_samples = round(24000 * section["pause_ms"] / 1000)

    if pause_samples:
        parts.append(np.zeros(pause_samples, dtype=np.float32))

    print("Audio duration:", round(len(audio)/24000, 2))
    print("Generation time:",
          round(time.perf_counter()-section_start, 2))

# Merge and export.

combined = np.concatenate(parts)

peak = float(np.max(np.abs(combined)))
ceiling = 10 ** (-1.0 / 20)

if peak > ceiling:
    combined *= ceiling / peak

final_peak = float(np.max(np.abs(combined)))

print("Final peak dBFS:",
      round(20 * np.log10(max(final_peak, 1e-10)), 2))

args.output.parent.mkdir(parents=True, exist_ok=True)

sf.write(args.output, combined, 24000, subtype="PCM_16")

print("\nJOB COMPLETE")
print("Sections:", len(prepared))
print("Total generation time:", round(time.perf_counter()-start, 2))
print("Total audio duration:", round(len(combined)/24000, 2))
if args.device == "cuda":
    print("Peak VRAM:", round(torch.cuda.max_memory_reserved()/1024**2), "MiB")
print("SUCCESS:", args.output)
