import os

os.environ.setdefault("HF_HOME", "/studio/models/english/huggingface")
os.environ.setdefault("TORCH_HOME", "/studio/models/english/torch")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import argparse
import json
import time
import re
import subprocess
from pathlib import Path


SAMPLE_RATE = 24000
MAX_CHARS = 160

parser = argparse.ArgumentParser(
    description="QM English Multi-Section Voice Engine"
)

parser.add_argument("--job", required=True, type=Path)
parser.add_argument("--output", required=True, type=Path)

parser.add_argument(
    "--voices-root",
    type=Path,
    default=Path("/studio/voices/english")
)

parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
args = parser.parse_args()
if args.device == "cpu":
    os.environ["CUDA_VISIBLE_DEVICES"] = ""

import torch
import torchaudio
import numpy as np

from chatterbox.tts_turbo import ChatterboxTurboTTS

root = args.voices_root.resolve()
job = json.loads(args.job.read_text(encoding="utf-8"))
sections = job["sections"]

if not sections:
    raise ValueError("No narration sections")


# Sentence-aware text chunking.
# Keep bracketed expression tags together.

def split_text(text, limit=MAX_CHARS):

    words = re.findall(
        r"(?:\[[^\]\r\n]+\]|[^\s\[]|\[)+",
        text
    )

    if any(len(word) > limit for word in words):
        raise ValueError("An individual text token is too long")

    chunks = []
    i = 0

    while i < len(words):

        length = 0
        j = i
        boundary = None

        while j < len(words):

            extra = len(words[j]) + (1 if j > i else 0)

            if length + extra > limit:
                break

            length += extra
            j += 1

            if words[j - 1].rstrip("\"')").endswith(
                (".", "!", "?")
            ):
                boundary = j

        if j < len(words) and boundary is not None:
            end = boundary
        else:
            end = j

        chunks.append(" ".join(words[i:end]))
        i = end

    return chunks


# Pitch-preserving speed adjustment using FFmpeg.

def adjust_speed(audio, speed):

    if speed == 1.0:
        return audio

    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-f", "f32le",
        "-ar", str(SAMPLE_RATE),
        "-ac", "1",
        "-i", "pipe:0",
        "-af", f"atempo={speed}",
        "-f", "f32le",
        "pipe:1"
    ]

    result = subprocess.run(
        command,
        input=audio.astype("<f4").tobytes(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True
    )

    adjusted = np.frombuffer(
        result.stdout,
        dtype="<f4"
    ).copy()

    if not adjusted.size:
        raise ValueError("Speed adjustment returned empty audio")

    return adjusted


# Validate all sections before loading the model.

prepared = []

for section in sections:

    voice = section["voice"]
    folder = (root / voice).resolve()

    if not folder.is_relative_to(root):
        raise ValueError(f"Invalid voice path: {voice}")

    reference = folder / "reference.wav"

    if not reference.is_file():
        reference = folder / f"{folder.name}_reference.wav"

    if not reference.is_file():
        raise ValueError(f"Missing reference audio: {voice}")

    reference = reference.resolve()

    if not reference.is_relative_to(root):
        raise ValueError(f"Invalid reference path: {voice}")

    text = section["text"].strip()
    speed = float(section.get("speed", 1.0))
    volume_db = float(section.get("volume_db", 0.0))
    pause = int(section.get("pause_ms", 0))
    mode = section.get("mode", "fast")

    if not text:
        raise ValueError("Empty narration section")

    if not 0.75 <= speed <= 1.25:
        raise ValueError(f"Invalid speed: {speed}")

    if not -12 <= volume_db <= 6:
        raise ValueError(f"Invalid volume: {volume_db}")

    if not 0 <= pause <= 10000:
        raise ValueError(f"Invalid pause: {pause}")

    if mode not in ("fast", "quality"):
        raise ValueError(f"Invalid mode: {mode}")

    prepared.append({
        "voice": voice,
        "reference": str(reference),
        "chunks": split_text(text),
        "speed": speed,
        "volume_db": volume_db,
        "pause_ms": pause,
        "mode": mode
    })


# Initialize selected device and load the model only once.

# QM portable compute mode v1
if args.device == "auto":
    args.device = "cuda" if torch.cuda.is_available() else "cpu"
if args.device == "cuda" and not torch.cuda.is_available():
    parser.error("CUDA requested but unavailable inside this container; use --device cpu or auto")
print("Device:", args.device.upper(), flush=True)

torch.set_num_threads(6)
torch.set_num_interop_threads(2)


torch.manual_seed(42)
if args.device == "cuda":
    torch.cuda.manual_seed_all(42)

if args.device == "cuda":
    torch.cuda.reset_peak_memory_stats()

print("QM English Voice Studio")
print("Model: Chatterbox Turbo")
print("Sections:", len(prepared))
print("Chunk character limit:", MAX_CHARS)
print("Loading Chatterbox Turbo once...", flush=True)

load_start = time.perf_counter()

model = ChatterboxTurboTTS.from_local(
    Path("/studio/models/english/chatterbox-turbo"),
    device=args.device
)

if args.device == "cuda":
    torch.cuda.synchronize()

assert model.sr == SAMPLE_RATE, "Unexpected sample rate"

print("Model loading time:",
      round(time.perf_counter() - load_start, 2))

parts = []
current_reference = None
total_chunks = 0

start = time.perf_counter()


# Generate each narration section.

for i, section in enumerate(prepared, 1):

    print(f"\nSection {i}/{len(prepared)}", flush=True)
    print("Voice:", section["voice"])
    print("Speed:", section["speed"])
    print("Volume:", section["volume_db"], "dB")
    print("Pause:", section["pause_ms"], "ms")
    print("Requested mode:", section["mode"])
    print("Inference mode: Turbo")
    print("Chunks:", len(section["chunks"]))

    section_start = time.perf_counter()
    section_parts = []

    for j, chunk in enumerate(section["chunks"], 1):

        print(f"\nChunk {j}/{len(section['chunks'])}")
        print("Text:", chunk, flush=True)

        chunk_start = time.perf_counter()

        kwargs = {}

        # Reuse conditioning when the voice has not changed.
        if current_reference != section["reference"]:

            kwargs["audio_prompt_path"] = section["reference"]

            print("Preparing voice reference...")

        with torch.inference_mode():
            wav = model.generate(chunk, **kwargs)

        current_reference = section["reference"]

        if args.device == "cuda":
            torch.cuda.synchronize()

        audio = wav.detach().cpu().numpy()

        if audio.ndim != 2 or audio.shape[0] != 1:
            raise ValueError("Unexpected generated audio shape")

        audio = audio[0].astype(np.float32)

        if not audio.size or not np.isfinite(audio).all():
            raise ValueError("Invalid generated audio")

        section_parts.append(audio)
        total_chunks += 1

        print("Chunk duration:",
              round(len(audio) / SAMPLE_RATE, 2))

        print("Chunk generation time:",
              round(time.perf_counter() - chunk_start, 2))

        del wav

        # Release unused cached GPU allocations.
        if args.device == "cuda":
            torch.cuda.empty_cache()


    # Merge the chunks belonging to this section.

    section_audio = np.concatenate(section_parts)

    original_duration = len(section_audio) / SAMPLE_RATE


    # Apply requested playback speed.

    section_audio = adjust_speed(
        section_audio,
        section["speed"]
    )


    # Apply requested volume adjustment.

    section_audio *= 10 ** (section["volume_db"] / 20)

    if not np.isfinite(section_audio).all():
        raise ValueError("Invalid processed audio")

    parts.append(section_audio)


    # Add the requested silence after the section.

    pause_samples = round(
        SAMPLE_RATE * section["pause_ms"] / 1000
    )

    if pause_samples:
        parts.append(
            np.zeros(pause_samples, dtype=np.float32)
        )

    print("\nOriginal duration:", round(original_duration, 2))

    print("Adjusted duration:",
          round(len(section_audio) / SAMPLE_RATE, 2))

    print("Section generation time:",
          round(time.perf_counter() - section_start, 2))


# Merge the complete narration.

combined = np.concatenate(parts)

if not combined.size or not np.isfinite(combined).all():
    raise ValueError("Invalid final narration")


# Protect the final output against digital clipping.

peak = float(np.max(np.abs(combined)))
ceiling = 10 ** (-1.0 / 20)

if peak > ceiling:
    combined *= ceiling / peak

final_peak = float(np.max(np.abs(combined)))

print("\nFinal peak dBFS:",
      round(20 * np.log10(max(final_peak, 1e-10)), 2))


# Export 24 kHz mono PCM16 WAV.

args.output.parent.mkdir(parents=True, exist_ok=True)

torchaudio.save(
    str(args.output),
    torch.from_numpy(combined).unsqueeze(0),
    SAMPLE_RATE,
    encoding="PCM_S",
    bits_per_sample=16
)

elapsed = time.perf_counter() - start
duration = len(combined) / SAMPLE_RATE

print("\n================================")
print("JOB COMPLETE")
print("================================")
print("Sections:", len(prepared))
print("Total chunks:", total_chunks)
print("Total generation time:", round(elapsed, 2))
print("Total audio duration:", round(duration, 2))
print("Real-time factor:", round(elapsed / duration, 2))

if args.device == "cuda":
    print("Peak allocated VRAM:",
          round(torch.cuda.max_memory_allocated()/1024**2, 2),
          "MiB")

if args.device == "cuda":
    print("Peak reserved VRAM:",
          round(torch.cuda.max_memory_reserved()/1024**2, 2),
          "MiB")

print("SUCCESS:", args.output)
