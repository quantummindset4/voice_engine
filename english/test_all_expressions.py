import time
import torch
import torchaudio
from pathlib import Path
from chatterbox.tts_turbo import ChatterboxTurboTTS

torch.set_num_threads(6)
torch.set_num_interop_threads(2)

assert torch.cuda.is_available(), "CUDA unavailable"

model_path = Path("/studio/models/english/chatterbox-turbo")
voices_root = Path("/studio/voices/english")
output_root = Path("/studio/output/english/all_expressions")

voices = {
    "male": voices_root / "male/reference.wav",
    "female": voices_root / "female/reference.wav"
}

for voice, reference in voices.items():
    assert reference.is_file(), f"Missing reference: {reference}"

tests = {
    "01_normal":
        "The universe is full of surprises. "
        "What we discover next might change everything.",

    "02_chuckle":
        "You thought quantum physics was simple? "
        "[chuckle] Well, think again.",

    "03_gasp":
        "[gasp] Wait a minute! "
        "How is that even possible?",

    "04_sigh":
        "[sigh] Sometimes, the universe raises "
        "more questions than it answers.",

    "05_laugh":
        "Even Einstein struggled with this idea. "
        "[laugh] So don't worry if it seems confusing.",

    "06_clear_throat":
        "[clear throat] Now, let us explore "
        "the science behind this discovery.",

    "07_cough":
        "[cough] Excuse me. "
        "Let us continue our journey through science.",

    "08_groan":
        "[groan] This equation looks complicated. "
        "But there must be a simpler explanation.",

    "09_sniff":
        "[sniff] Alright, let us continue "
        "our exploration of the universe.",

    "10_shush":
        "[shush] Listen carefully. "
        "Something extraordinary is about to happen.",

    "11_mixed":
        "What if everything you knew about reality was wrong? "
        "[chuckle] Sounds impossible, doesn't it? "
        "[gasp] But quantum physics tells us otherwise."
}

print("Loading Chatterbox Turbo...")

start = time.perf_counter()

model = ChatterboxTurboTTS.from_local(
    model_path,
    device="cuda"
)

torch.cuda.synchronize()

print("Model loading time:",
      round(time.perf_counter() - start, 2), "seconds")

total_audio = 0
total_generation = 0
highest_vram = 0
completed = 0

for voice, reference in voices.items():

    output_dir = output_root / voice
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\n================================")
    print("VOICE:", voice.upper())
    print("REFERENCE:", reference)
    print("================================")

    for name, text in tests.items():

        torch.manual_seed(42)
        torch.cuda.manual_seed_all(42)
        torch.cuda.reset_peak_memory_stats()

        print("\nGenerating:", voice, name)
        print("Text:", text)

        torch.cuda.synchronize()
        start = time.perf_counter()

        with torch.inference_mode():
            wav = model.generate(
                text,
                audio_prompt_path=str(reference)
            )

        torch.cuda.synchronize()
        elapsed = time.perf_counter() - start

        assert wav.numel() > 0, "Empty audio"
        assert torch.isfinite(wav).all(), "Invalid samples"

        output = output_dir / f"{name}.wav"

        torchaudio.save(
            str(output),
            wav.cpu(),
            model.sr,
            encoding="PCM_S",
            bits_per_sample=16
        )

        duration = wav.shape[-1] / model.sr
        peak_vram = torch.cuda.max_memory_allocated() / 1024**2

        total_audio += duration
        total_generation += elapsed
        highest_vram = max(highest_vram, peak_vram)
        completed += 1

        print("Duration:", round(duration, 2), "seconds")
        print("Generation:", round(elapsed, 2), "seconds")
        print("Real-time factor:", round(elapsed / duration, 2))
        print("Peak VRAM:", round(peak_vram, 2), "MiB")
        print("Saved:", output)
        print("Completed:", completed, "/", len(voices) * len(tests))

        del wav

print("\n================================")
print("FINAL BENCHMARK")
print("================================")
print("Total recordings:", completed)
print("Total audio:", round(total_audio, 2), "seconds")
print("Total generation:", round(total_generation, 2), "seconds")
print("Overall real-time factor:",
      round(total_generation / total_audio, 2))
print("Highest allocated VRAM:", round(highest_vram, 2), "MiB")
print("Output directory:", output_root)
print("Complete expression testing: SUCCESS")
