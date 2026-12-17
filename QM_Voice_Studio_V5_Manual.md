# QM Voice Studio V5

**Installation, recovery and operations manual**
Stable bilingual baseline | 18 December 2026

QM Voice Studio is a local narration application for Telugu and English, using IndicF5 and Chatterbox Turbo in independent Docker containers on a shared NVIDIA GPU. V5 extends the working V4 application with language-aware voice management, generation and saved history.

**Read first:** This manual records the working V5 configuration and provides recovery instructions, not a request to reinstall a healthy system. The existing `QM_Voice_Studio_Manual.md` and PDF remain the historical V4 installation record. For a fresh Telugu build, use their chapters 2–10 and 15; use this V5 manual for the current application and English engine. Prefer restoring the tested local Docker images to rebuilding environments from the internet.

## 01 | Architecture and baseline

| Component | Telugu | English |
|---|---|---|
| Model | AI4Bharat IndicF5 + Vocos | Resemble AI Chatterbox Turbo |
| Container | `qm-voice-telugu-gpu` | `qm-voice-english-gpu` |
| Local image | `qm-indicf5:gpu-v1` | `qm-chatterbox-turbo:gpu-v1` |
| Interpreter | `/opt/indicf5/bin/python` | `/opt/chatterbox/bin/python` |
| Python | 3.10.22 | 3.11.18 |
| PyTorch / Torchaudio | 2.6.0+cu124 | 2.6.0+cu124 |
| Network mode | none | none |
| Voice root | `voices/telugu` | `voices/english` |
| Output root | `output/telugu` | `output/english` |

Recorded host: Ubuntu Linux (host release not established), Intel i7-8850H (6 cores/12 threads), 32 GB RAM, NVIDIA Quadro P2000 (4096 MiB, Pascal compute capability 6.1), driver 580.196.07, Docker 29.1.3 and NVIDIA Container Toolkit 1.20.3. Driver CUDA capability 13.0 does not mean that the Torch environment uses CUDA 13; both engines use CUDA 12.4 wheels. Container base: Ubuntu 24.04.

```text
Browser: http://127.0.0.1:8765
    |
Host Python: studio/web.py (standard library HTTP server)
    |  one active job across the server
    +-- Docker exec --> telugu/studio.py --> IndicF5
    +-- Docker exec --> english/studio.py --> Turbo
                              |
                     Shared Quadro P2000
    |
Shared bind mount: host workspace --> /studio
    |-- models/     weights and caches (private/local)
    |-- voices/     authorized reference recordings
    |-- output/     generated 24 kHz mono PCM16 WAVs
    +-- studio/jobs/  saved narration JSON files
```

Both containers can be running while idle; do not run inference concurrently. The server lock applies within one server process, not to direct CLI jobs or other server instances. No cloud TTS call is required during normal offline operation.

## 02 | Everyday operation

Run from the operational workspace on the host (not the Git-only checkout):

```bash
cd ~/egit/VOICE_ENGINES
./studio/start.sh
```

Open `http://127.0.0.1:8765`. The launcher starts both existing containers, checks NVIDIA GPU access and runs the host Python server. Keep the terminal open. No additional ports are exposed from either engine container. Use one server instance and keep it bound to loopback; it is a local, unauthenticated application with Docker access.

To stop everything when idle, press Ctrl+C in the server terminal, then run:

```bash
./studio/stop.sh
```

To manage an individual engine: `./english/start.sh`, `./english/stop.sh`, `./telugu/start.sh`, `./telugu/stop.sh`. Do not stop a container or web server during a job. Stopping the host server alone does not stop the containers.

Health checks (host):

```bash
docker ps --format 'table {{.Names}}\t{{.Status}}'
docker inspect --format '{{.Name}} {{.HostConfig.NetworkMode}}' \
  qm-voice-telugu-gpu qm-voice-english-gpu
nvidia-smi
```

Both network modes should be `none`. At the end of the English stress test GPU usage returned to 58 MiB and 0% utilization. The exact idle reading may vary. `nvidia-smi` checks device visibility, not full inference health.

### Narration workflow

1. Choose Telugu or English in the language selector. Switching languages can clear the current editor after confirmation; save a generated job or preserve unsaved text separately first.
2. Refresh the voice library. Select the voice per section and preview its reference. Add sections as necessary; a job has one language but may have multiple speakers.
3. Enter spoken text. Set speed, volume and pause after each section. Telugu has fast and quality modes; English has fixed Turbo inference. Use the English expression buttons to insert supported tags at the cursor.
4. Generate narration, monitor the log, listen for missing words, unnatural transitions or expression problems, then download the WAV.
5. Use history to reopen saved scripts and play or download existing output. Older jobs are treated as Telugu. If a root is missing in an old job, the interface asks for a root. Changing a reference affects future generation, not an existing saved WAV.

The V5 acceptance checklist was completed by the operator (11/11), including both language engines, English reference import and transcript-free saving, Telugu management, playback, restart persistence and unified startup/shutdown.

## 03 | Voice profiles and expressive delivery

Use only recordings you have permission to clone and use in the intended production. An open-source code license is not permission to impersonate a speaker or redistribute recordings; verify model terms and applicable rights before commercial use.

```text
voices/telugu/male/reference.wav
voices/telugu/male/reference.txt
voices/english/female/reference.wav
voices/english/people/narrator/calm/reference.wav
```

Nested paths are voice IDs relative to the selected root (for example `people/narrator/calm`). Both engines recognize `reference.wav` and the legacy `<folder>_reference.wav` name. Telugu requires a nonempty exact reference transcript; English does not require one. Optional English transcript metadata is not used as model conditioning.

In Manage voice profiles, enter a profile path, choose an audio/video file, set start time and duration, extract and preview, enter the transcript if required, confirm permission, and save. Updating an existing profile requires explicit replacement permission and creates a backup under `studio/voice_backups/<UUID>/`. Use a clean single-speaker recording, typically around 10–15 seconds, with no music or competing speech. New imports are converted to 24 kHz mono PCM16. Existing English WAVs may have a different rate or stereo; a 48 kHz stereo reference was successfully used in direct inference.

Media import limits: 200 MB input, start 0–86400 seconds, duration 1–30 seconds, at least one second of extracted audio, first audio stream, 120-second FFmpeg timeout. It does not transcribe or remove background music. The backend restricts profile modifications to the workspace voices directory and rejects path traversal and symlink-based updates.

### Delivery settings

| Setting | Telugu | English |
|---|---|---|
| Speed | 0.75–1.25 native | 0.75–1.25 FFmpeg atempo |
| Volume | -12 to +6 dB | -12 to +6 dB |
| Pause after section | 0–10000 ms | 0–10000 ms |
| Quality | Fast 16 / quality 32 steps | Fixed Turbo; compatibility mode accepted |
| Peak protection | -1 dBFS ceiling | -1 dBFS ceiling |

The ceiling attenuates the combined output only if needed; it does not boost quieter audio. English speed processing changes duration while aiming to preserve pitch. Telugu delivery presets set pacing, not a learned emotion class.

English expression tags tested with both male and female references:

`[chuckle]` · `[gasp]` · `[sigh]` · `[laugh]` · `[clear throat]` · `[cough]` · `[groan]` · `[sniff]` · `[shush]`

Use tags sparingly in natural context. They are paralinguistic actions, not a complete emotional speech control system. Emotional reference experiments and fine-tuning are future phases. Turbo's installed generate method ignores positive CFG, exaggeration and min_p settings; it has no exposed native speed control. The V5 application does not offer pretend quality or exaggeration modes.

## 04 | CLI and job format

Run from the operational workspace. Only one GPU job at a time, including manual generation outside the server.

```bash
docker exec qm-voice-english-gpu /opt/chatterbox/bin/python \
  /studio/english/generate.py --list-voices

docker exec qm-voice-english-gpu /opt/chatterbox/bin/python -u \
  /studio/english/generate.py --voice female \
  --text /studio/english/test.txt \
  --output /studio/output/english/female_generated.wav

docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python \
  /studio/telugu/generate.py --list-voices
```

The English generator also accepts `--device cpu` or `cuda` (default CUDA), `--seed` (default 42), and `--voices-root`. The Telugu generator supports `--mode fast|quality` and `--speed`. Use UTF-8 input files. The single-text English generator does not apply Studio chunking; use the multi-section engine for longer text.

Example Studio job (the backend also records language and root):

```json
{
  "language": "english",
  "root": "voices/english",
  "sections": [
    {"voice": "male", "text": "Welcome to Quantum Mind.",
     "speed": 1.0, "mode": "fast", "volume_db": 0,
     "pause_ms": 500},
    {"voice": "female", "text": "[gasp] Imagine the possibilities!",
     "speed": 0.9, "mode": "fast", "volume_db": 2,
     "pause_ms": 0}
  ]
}
```

```bash
docker exec qm-voice-english-gpu /opt/chatterbox/bin/python -u \
  /studio/english/studio.py --job /studio/english/test_job.json \
  --output /studio/output/english/studio_test.wav

docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python -u \
  /studio/telugu/studio.py --job /studio/telugu/test_job.json \
  --output /studio/output/telugu/studio_test.wav
```

Direct Studio commands use the engine's default voice root unless `--voices-root` is supplied. The engine loads the model once, then processes sections sequentially. English uses a sentence-aware 160-character chunk limit, preserving bracketed tags as tokens; an individual token longer than the limit raises an error. Consecutive chunks reuse the same voice conditioning, with reconditioning on a voice change. FFmpeg adjusts speed after section chunks are merged. Both engines add requested silence and export PCM16 mono 24 kHz audio. English retains the model's watermarking call; detectability after post-processing has not been measured.

## 05 | English environment: historical installation

**Recovery/build reference only.** The following reconstructs the successful December 2026 installation from recorded commands and package versions. It is not a new clean-install test. Do not execute against an existing working container. Prefer image restore (chapter 07). Internet is needed during initial acquisition only.

Host: ensure compatible NVIDIA driver, Docker and native CDI device support (see V4 manual chapters 2, 7 and 15). Create an installation container with a unique name, on a prepared operational workspace with source code and directories:

```bash
cd ~/egit/VOICE_ENGINES
mkdir -p models/english voices/english/{male,female} output/english
nvidia-ctk cdi list
docker run -dit --name qm-voice-english-build \
  --runtime=runc --device nvidia.com/gpu=all --network bridge \
  -v "$PWD:/studio" -w /studio ubuntu:24.04 bash
docker exec -it qm-voice-english-build bash
```

Inside the build container:

```bash
apt update
apt install -y curl ca-certificates git ffmpeg libsndfile1 build-essential
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH=/root/.local/bin:$PATH
uv python install 3.11.18
uv venv --python 3.11.18 /opt/chatterbox
source /opt/chatterbox/bin/activate
UV_HTTP_TIMEOUT=300 uv pip install nvidia-cusparselt-cu12==0.6.2 \
  --index-url https://pypi.org/simple
UV_HTTP_TIMEOUT=300 uv pip install torch==2.6.0 torchaudio==2.6.0 \
  --index-url https://download.pytorch.org/whl/cu124
UV_HTTP_TIMEOUT=300 uv pip install chatterbox-tts==0.1.7 \
  --constraint /studio/english/constraints.txt \
  --index-url https://pypi.org/simple
uv pip install setuptools==80.9.0 --index-url https://pypi.org/simple
uv pip check
```

Recorded constraints: torch 2.6.0+cu124, torchaudio 2.6.0+cu124, numpy 1.26.4, setuptools 80.9.0. The original install needed `setuptools==80.9.0` to restore `pkg_resources` for Perth; without it the watermarker class was unavailable. If missing, install this exact version, then check again. The `english/requirements.lock.txt` is the 125-entry installed inventory, not a universal cross-platform solver lock. Review it for version fidelity when reconstructing; dependencies can change or disappear upstream. Other observed versions: transformers 5.2.0, diffusers 0.29.0, huggingface-hub 1.33.0, resemble-perth 1.0.1, uv 0.13.17. Do not upgrade a stable environment just to silence deprecation warnings.

Verify actual CUDA execution (inside container):

```bash
python -c "import torch; assert torch.cuda.is_available(); print(torch.ones(1,device='cuda'))"
```

## 06 | English model acquisition and offline validation

Inside the build container, download the exact recorded model revision into the bind mount:

```bash
export HF_HOME=/studio/models/english/huggingface
export TORCH_HOME=/studio/models/english/torch
export HF_HUB_DOWNLOAD_TIMEOUT=300 HF_HUB_ETAG_TIMEOUT=60
python - <<'PY'
from huggingface_hub import snapshot_download
from pathlib import Path
revision = '749d1c1a46eb10492095d68fbcf55691ccf137cd'
root = Path('/studio/models/english/chatterbox-turbo')
snapshot_download(repo_id='ResembleAI/chatterbox-turbo',
    revision=revision, local_dir=str(root), max_workers=2,
    allow_patterns=['ve.safetensors','t3_turbo_v1.safetensors',
    's3gen_meanflow.safetensors','conds.pt','*.json','*.txt',
    '*.yaml','README.md'])
(root/'revision.txt').write_text(revision+'\n')
PY
```

The recorded snapshot occupies about 2.8 GiB. Key weights: `t3_turbo_v1.safetensors` (~1.8 GiB), `s3gen_meanflow.safetensors` (~1016 MiB), `ve.safetensors`, `conds.pt`; tokenizer/config files and revision record also required. No HF token was needed during the recorded English download. Do not put any tokens into a public repository or image intended for sharing. IndicF5 is a separate gated model; follow its access requirements and preserve its cache.

Exit the build shell. On the host, disconnect the bridge and run CPU/GPU inference tests with offline flags:

```bash
docker network disconnect bridge qm-voice-english-build
docker exec -e HF_HOME=/studio/models/english/huggingface \
  -e TORCH_HOME=/studio/models/english/torch \
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 \
  qm-voice-english-build /opt/chatterbox/bin/python -u \
  /studio/english/test_inference.py --device cuda
```

For CPU test substitute `--device cpu`. Validate male/female references with authorized WAVs before running `test_clone.py`, `test_expressions.py`, `test_all_expressions.py`. The original offline suite completed 22 files (11 each for male and female), with 103.24 seconds of audio in 83.29 seconds of generation. The operator rated the expression and consistency checks good. Commit only after testing, and only under a new image tag if a working tag already exists. The final production container should be created using `--network none` rather than merely disconnecting the build container.

## 07 | Image recovery and backups

The working images were committed from tested containers. Image IDs recorded: IndicF5 `b7a30052ba8623f12c08e1c671b6b21a4c1a157f488a764f5e85fc8e2b8ecd58`; Chatterbox `0451ce71dfe5808c7203a3bdca023eb9655d3fe95d61435acf2bdd3b2d3f21d7`. Reported image disk sizes 14.5 GB and 12.1 GB respectively. Local images are not registry downloads; Git alone cannot restore model weights or installed dependencies.

Recommended private backup procedure (not a newly tested restore). Stop server and engines when idle; select storage outside the workspace with enough space. Inspect for sensitive data first, keep archives private, preserve permissions/symlinks and copy to separate storage.

```bash
mkdir -p "$HOME/qm-backup"
sudo tar -czf "$HOME/qm-backup/workspace.tar.gz" \
  -C "$HOME/egit" VOICE_ENGINES
docker image save -o "$HOME/qm-backup/indicf5.tar" qm-indicf5:gpu-v1
docker image save -o "$HOME/qm-backup/chatterbox.tar" qm-chatterbox-turbo:gpu-v1
cd "$HOME/qm-backup"
sha256sum workspace.tar.gz indicf5.tar chatterbox.tar > SHA256SUMS
```

A Docker commit/save excludes bind-mounted model weights, scripts, voices and outputs. Restore both workspace and images. Verify checksums, inspect archive paths, restore to an empty destination on a compatible host and load images with `docker image load -i <image.tar>`. Ensure both primary names are free (never remove a working container blindly). Then recreate using the recorded configuration, with `WS` set to the actual restored workspace:

```bash
WS="$HOME/egit/VOICE_ENGINES"
docker run -dit --name qm-voice-telugu-gpu \
  --hostname qm-voice-gpu --runtime=runc --network none \
  --device nvidia.com/gpu=all -v "$WS:/studio" -w /studio \
  qm-indicf5:gpu-v1 bash

docker run -dit --name qm-voice-english-gpu \
  --hostname qm-voice-english --runtime=runc --network none \
  --device nvidia.com/gpu=all \
  -e HF_HOME=/studio/models/english/huggingface \
  -e TORCH_HOME=/studio/models/english/torch \
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 \
  -e OMP_NUM_THREADS=6 -e MKL_NUM_THREADS=6 \
  -v "$WS:/studio" -w /studio qm-chatterbox-turbo:gpu-v1 bash
```

Run `nvidia-smi` inside both, short inference tests sequentially and the browser acceptance checks. Keep original CPU/legacy containers stopped if retained. Avoid indiscriminate Docker prune commands. The V4 historical UI remains `studio/web_v4.py`; if a rollback is required, stop the V5 server, start Telugu and launch that file directly. V4 is not a bilingual history browser; preserve V5 jobs and output unchanged and do not use V4 to modify English records.

## 08 | Backend, limits and troubleshooting

The host server is Python standard library only. Its language map selects container, interpreter and `/studio/<language>/studio.py`. The server validates paths, reference existence, section values and request lengths. A shared in-process active-job lock rejects another submitted generation while one runs. Profile writes are blocked during generation. Language-specific clip conversion runs inside the selected container. Actual V5 browser and API generation are verified; rejection of overlapping live requests was not separately exercised on the host.

| API | Purpose |
|---|---|
| GET `/api/voices?language=english` | Discover profiles (default Telugu) |
| GET `/api/profile`, `/api/reference` | Profile details and audio; root, voice, language |
| POST `/api/profiles`, `/api/clip` | Save reference or extract media |
| POST `/api/jobs` | Submit language, root and sections |
| GET `/api/jobs/<id>` | Live job status and logs |
| GET `/api/output/<id>` | Completed live-job audio |
| GET `/api/history?language=all` | Combined persisted history |
| GET `/api/history/<id>` | Saved script and language |
| GET `/api/history-audio/<id>` | Saved WAV, including after restart |

POSTs require `X-QM-Local: 1`, allowed host/origin, and JSON for jobs/profiles or raw media for clip extraction. Limits: 1–100 sections, 1–20000 characters each, 4 MB job request and 12 MB profile request. Saved job JSON files are under `studio/jobs/`; logs are in memory, not a permanent log archive. History validates WAV header and data length, not narration fidelity.

**Troubleshooting:**

- CUDA unavailable: check host and container `nvidia-smi`, `nvidia-ctk cdi list` and actual Torch CUDA tensor. Restart the affected idle container if needed. Do not reinstall Torch first. Legacy NVIDIA hook failures prompted the migration to native CDI; retain `--device nvidia.com/gpu=all`.
- GPU OOM: stop other inference, shorten text, use English Studio chunking rather than standalone long input. The 160-character cap is an empirical choice, not a model guarantee. Telugu long sections also need testing.
- English Perth `NoneType` failure: verify setuptools 80.9.0 and Perth import; do not bypass watermarking. Recorded pkg_resources and LoRA deprecation warnings did not stop inference.
- Telugu checkpoint key mismatch: reject output; verify pinned IndicF5 revision, eager compile wrapper and loading-info assertions (V4 manual chapter 9). A cached Vocos log saying "Download" does not by itself prove network access.
- Missing voices: verify selected language/root, filenames and Telugu transcript. In the transitional V4 frontend, an English root without a language query returned HTTP 400; V5 resolves this by sending language explicitly.
- Permission denied: inspect the affected file/directory ownership. Root-owned bind-mounted files can prevent host writes; fix only the appropriate source directory. Do not use `chmod 777` or run Git as root.
- Port 8765 busy: stop the previous server when idle, or run `python3 studio/web.py --port 8766` and open that port. Avoid parallel server instances submitting GPU jobs.

## 09 | Benchmarks and release acceptance

Measurements from the installation and testing logs. Generation excludes model loading where separately logged; figures are not controlled identical-text comparisons across engines. GPU memory below is PyTorch peak reserved, not total device usage, unless noted.

| Test | Audio (s) | Generation (s) | Peak reserved (MiB) |
|---|---:|---:|---:|
| Telugu GPU fast short | 3.48 | 17.28 | 1456 |
| Telugu GPU quality short | 3.48 | 34.28 | 1452 |
| Telugu multi-section | 16.36 | 53.65 | 1528 |
| English CPU default | 5.44 | 22.84 | n/a |
| English GPU default | 5.28 | 4.85 | 3084 |
| English GPU clone | 7.52 | 10.64 | 3236 |
| English standalone female | 18.96 | 15.29 | 3716 |
| English multi-section | 33.54 | 23.30 | 3330 |
| English stress test | 205.23 | 138.08 | 3416 |
| English backend job | 5.02 | 4.42 | 2972 |
| Telugu backend job | 6.40 | 23.74 | 1466 |

The English stress test completed 18 sections and 30 chunks with one model load (7.92 s), no reported OOM, 2978.55 MiB peak allocated, 3416 MiB reserved and -7.44 dBFS final peak. `ffprobe` verified 205.233250 seconds, PCM16 mono 24 kHz. GPU returned to 58 MiB. Real-time factor 0.67 (generation/audio duration); about 1.49x real time, excluding model load. This does not establish stability for hour-long scripts or all possible inputs.

Live common backend tests passed both languages and preserved old history. The operator reported 9/9 frontend tests and 11/11 final acceptance tests passed, including actual browser generation, media importing, new English profile without transcript, existing Telugu management, downloads and restart persistence. These are reported acceptance results, not independent new listening or GPU tests by the documentation author.

**Open limitations:** longer and diverse production scripts, full cross-chunk listening/transcript accuracy, post-processed watermark detectability, live concurrent request rejection, and backup/restore rehearsal remain unverified. A single job is single-language; code-switching within one job is not established. No complete commercial license audit or training/fine-tuning capability is claimed. V5 is a baseline, not a guarantee of production reliability.

## 10 | Source repository and next phase

Keep the private operational workspace separate from the public source-only repository. The public checkout is not an operational backup. Publish only reviewed code, dependency constraints/inventories, generic test scripts and documentation. Never copy models, cache, reference recordings, generated media, job history, backups, credentials or private scripts into the public Git tree. Test fixtures and dependency inventories also require a manual privacy review before committing.

```text
voice_engine/                  source-only repository
  english/                     Turbo generator, Studio, tests, lock
  telugu/                      IndicF5 generator, Studio, tests
  studio/web.py                permanent bilingual V5
  studio/web_v1.py ... web_v4.py historical interfaces
  studio/start.sh, stop.sh     common container launcher
  README.md
  QM_Voice_Studio_V5_Manual.md / .pdf
  QM_Voice_Studio_Manual.md / .pdf  historical V4
```

Before staging, run `git status --short --untracked-files=all`, review diffs, verify `git ls-files -ci --exclude-standard` is empty and check for large files. Stage an explicit allowlist, then review the staged diff and size of all new Git objects before any push. Do not force-push or publish backup refs. The V5 GitHub push and release tag are pending at the time of this manual.

**Roadmap:** freeze V5 after source and documentation publication. Phase 5: emotional reference conditioning and prosody experiments in both languages. Phase 6: advanced engines. Phase 7: authorized emotional datasets. Phase 8: fine-tuning, constrained by 4 GB GPU memory. Phase 9: custom Quantum Mind narrator. Keep experiments separate from the stable environments and integrate only measured improvements. No extra frontend development unless required by engine changes.

### Reference materials

The historical V4 Markdown manual documents the original Telugu build, checkpoint correction and CDI migration. V5 backend source was inspected directly; English build/version details, benchmarks and acceptance results come from the project logs and operator reports. The build and backup instructions are recovery guidance, not a new installation or restore test.

Upstream reference links for verifying current requirements before a fresh installation: [Docker Ubuntu installation](https://docs.docker.com/engine/install/ubuntu/), [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), [UV](https://docs.astral.sh/uv/), [PyTorch previous versions](https://pytorch.org/get-started/previous-versions/), [IndicF5 source](https://github.com/AI4Bharat/IndicF5), [IndicF5 model](https://huggingface.co/ai4bharat/IndicF5), [Chatterbox source](https://github.com/resemble-ai/chatterbox), [Turbo model](https://huggingface.co/ResembleAI/chatterbox-turbo). The links are references, not a new upstream availability or license audit.
