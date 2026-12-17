import time
import argparse
import torch
import torchaudio
from pathlib import Path
from chatterbox.tts_turbo import ChatterboxTurboTTS

parser = argparse.ArgumentParser()
parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
args = parser.parse_args()

device = args.device

torch.set_num_threads(6)
torch.set_num_interop_threads(2)
torch.manual_seed(42)

if device == "cuda":
    assert torch.cuda.is_available(), "CUDA unavailable"
    torch.cuda.manual_seed_all(42)
    torch.cuda.reset_peak_memory_stats()

model_path = Path("/studio/models/english/chatterbox-turbo")
output_path = Path(f"/studio/output/english/{device}_test.wav")

print("Device:", device)
print("CPU threads:", torch.get_num_threads())
print("Loading Chatterbox Turbo...")

start = time.perf_counter()

model = ChatterboxTurboTTS.from_local(
    model_path,
    device=device
)

if device == "cuda":
    torch.cuda.synchronize()

print("Model loading time:", round(time.perf_counter() - start, 2), "seconds")

text = (
    "Welcome to Quantum Mind. Today, we are going to "
    "explore the fascinating world of quantum physics."
)

print("Generating speech...")
print("Text:", text)

start = time.perf_counter()

with torch.inference_mode():
    wav = model.generate(text)

if device == "cuda":
    torch.cuda.synchronize()

elapsed = time.perf_counter() - start

assert wav.numel() > 0, "Empty audio"
assert torch.isfinite(wav).all(), "Invalid audio samples"

torchaudio.save(
    str(output_path),
    wav.cpu(),
    model.sr,
    encoding="PCM_S",
    bits_per_sample=16
)

duration = wav.shape[-1] / model.sr

print("\n----- Generation Results -----")
print("Device:", device)
print("Sample rate:", model.sr)
print("Audio duration:", round(duration, 2), "seconds")
print("Generation time:", round(elapsed, 2), "seconds")
print("Real-time factor:", round(elapsed / duration, 2))

if device == "cuda":
    print("Peak allocated VRAM:",
          round(torch.cuda.max_memory_allocated() / 1024**2, 2),
          "MiB")
    print("Peak reserved VRAM:",
          round(torch.cuda.max_memory_reserved() / 1024**2, 2),
          "MiB")

print("Output:", output_path)
print("Speech generation: SUCCESS")
