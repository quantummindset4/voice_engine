# QM Voice Studio V5

Local, offline Telugu and English voice-cloning narration studio for Quantum Mind. One browser interface, two independent Docker engines, one shared NVIDIA GPU.

## Features

- Telugu: AI4Bharat IndicF5, exact reference transcript, native speed and 16/32-step inference.
- English: Chatterbox Turbo, optional transcript, nine tested expression tags, sentence-aware chunking and FFmpeg tempo adjustment.
- Nested voice profiles, audio/video import and reference preview, multi-speaker sections, volume and pauses, merged 24 kHz mono PCM16 WAV output.
- Language-aware history, saved scripts, playback and downloads; one active generation job per server.
- Offline production containers using native NVIDIA CDI device access.

## Quick start (existing configured workspace)

The repository contains source code, not a ready-to-run Docker image or model bundle. Install or restore the engines and models first using the manual. On the configured host:

```bash
cd ~/egit/VOICE_ENGINES
./studio/start.sh
```

Open http://127.0.0.1:8765. When idle, stop the web server with Ctrl+C, then run `./studio/stop.sh`. Keep the application local-only. Do not run concurrent manual inference or multiple server instances sharing the same GPU.

## Documentation

- [V5 manual (Markdown)](QM_Voice_Studio_V5_Manual.md) — English installation, bilingual use, recovery, benchmarks and limitations.
- [V5 manual (PDF)](QM_Voice_Studio_V5_Manual.pdf).
- [Historical V4 manual](QM_Voice_Studio_Manual.md) — original Telugu setup and CDI migration; some operation instructions are superseded by V5.

## Source layout

`english/` and `telugu/`: engine scripts, dependency records, tests and container start/stop scripts. `studio/web.py`: current application; `studio/web_v1.py` through `studio/web_v4.py`: historical interfaces. `studio/start.sh` and `studio/stop.sh`: common launcher.

## Verified baseline

Recorded environment: Ubuntu host, NVIDIA Quadro P2000 4 GB, 32 GB RAM; CUDA 12.4 PyTorch 2.6.0 wheels, separate Python 3.10/3.11 environments. English stress test: 205.23 s output, 138.08 s generation excluding 7.92 s load, 3416 MiB peak reserved, 18 sections/30 chunks. Both engines passed live backend generation; the operator reported 9/9 browser and 11/11 final acceptance checks passed. Long production scripts, post-processing watermark detectability, live overlap rejection and restore rehearsal are not yet verified. No full commercial license audit is claimed.

## Privacy and rights

Keep model weights, voices, outputs, job history, caches, tokens and private recordings outside Git. Use authorized reference audio and check model terms and intended-use rights. This project uses upstream models and libraries under their respective terms; the source repository does not grant rights to a person's voice.

## Roadmap

Freeze V5 as the stable bilingual baseline; next focus is emotional speech and prosody, then advanced models, authorized datasets, fine-tuning and a custom narrator.
