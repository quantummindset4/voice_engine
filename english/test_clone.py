import time
import torch
import torchaudio
from pathlib import Path
from chatterbox.tts_turbo import ChatterboxTurboTTS

torch.set_num_threads(6)
torch.manual_seed(42)
torch.cuda.manual_seed_all(42)

assert torch.cuda.is_available()

reference = Path("/studio/voices/english/male/reference.wav")
assert reference.is_file(), "Reference audio missing"

torch.cuda.reset_peak_memory_stats()

print("Loading Chatterbox Turbo...")

model = ChatterboxTurboTTS.from_local(
    Path("/studio/models/english/chatterbox-turbo"),
    device="cuda"
)

text = (
    "Have you ever wondered how the universe really works? "
    "Welcome to Quantum Mind. "
    "Today, we begin an extraordinary journey into science."
)

print("Reference:", reference)
print("Generating cloned speech...")

torch.cuda.synchronize()
start = time.perf_counter()

with torch.inference_mode():
    wav = model.generate(
        text,
        audio_prompt_path=str(reference)
    )

torch.cuda.synchronize()
elapsed = time.perf_counter() - start

assert wav.numel() > 0
assert torch.isfinite(wav).all()

output = "/studio/output/english/clone_test.wav"

torchaudio.save(
    output,
    wav.cpu(),
    model.sr,
    encoding="PCM_S",
    bits_per_sample=16
)

duration = wav.shape[-1] / model.sr

print("\n----- Voice Cloning Results -----")
print("Audio duration:", round(duration, 2), "seconds")
print("Generation time:", round(elapsed, 2), "seconds")
print("Real-time factor:", round(elapsed / duration, 2))
print("Peak allocated VRAM:",
      round(torch.cuda.max_memory_allocated() / 1024**2, 2),
      "MiB")
print("Peak reserved VRAM:",
      round(torch.cuda.max_memory_reserved() / 1024**2, 2),
      "MiB")
print("Output:", output)
print("Voice cloning: SUCCESS")
