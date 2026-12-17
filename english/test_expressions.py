import time
import torch
import torchaudio
from pathlib import Path
from chatterbox.tts_turbo import ChatterboxTurboTTS

torch.set_num_threads(6)

reference = "/studio/voices/english/male/reference.wav"
output_dir = Path("/studio/output/english/expressions")
output_dir.mkdir(parents=True, exist_ok=True)

print("Loading Chatterbox Turbo...")

model = ChatterboxTurboTTS.from_local(
    Path("/studio/models/english/chatterbox-turbo"),
    device="cuda"
)

tests = {
    "01_normal":
        "The universe is full of surprises. "
        "What we discover next might change everything.",

    "02_chuckle":
        "You thought quantum physics was simple? "
        "[chuckle] Well, think again.",

    "03_surprise":
        "[gasp] Wait a minute! "
        "This particle exists in two states at once?",

    "04_sigh":
        "[sigh] Sometimes, the universe raises more "
        "questions than it answers.",

    "05_laugh":
        "Even Einstein struggled with this idea. "
        "[laugh] So don't worry if it seems confusing.",

    "06_clear_throat":
        "[clear throat] Now, let us explore "
        "the science behind this extraordinary discovery.",

    "07_mixed":
        "What if everything you knew about reality was wrong? "
        "[chuckle] Sounds impossible, doesn't it? "
        "[gasp] But quantum physics tells us otherwise."
}

for name, text in tests.items():

    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)
    torch.cuda.reset_peak_memory_stats()

    print("\nGenerating:", name)
    print("Text:", text)

    torch.cuda.synchronize()
    start = time.perf_counter()

    with torch.inference_mode():
        wav = model.generate(
            text,
            audio_prompt_path=reference
        )

    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    assert wav.numel() > 0
    assert torch.isfinite(wav).all()

    output = output_dir / f"{name}.wav"

    torchaudio.save(
        str(output),
        wav.cpu(),
        model.sr,
        encoding="PCM_S",
        bits_per_sample=16
    )

    duration = wav.shape[-1] / model.sr

    print("Duration:", round(duration, 2), "seconds")
    print("Generation:", round(elapsed, 2), "seconds")
    print("Peak VRAM:",
          round(torch.cuda.max_memory_allocated() / 1024**2, 2),
          "MiB")
    print("Saved:", output)

    del wav

print("\nExpression testing: SUCCESS")
