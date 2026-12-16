# QM Voice Studio
## Complete installation, development and operations manual
Version 4 | LabLap | 16 December 2026

**Purpose.** A fully local, GPU-accelerated Telugu narration studio for Quantum Mind video production, with reusable voice profiles, expressive pacing, audio/video reference imports, multi-section rendering and saved narration history.

**Read this first:** This is a record and recovery guide, not an instruction to reinstall the working machine. Commands marked historical describe how the project was built; only run the section appropriate to your task. The original Docker installation and early dependency setup are reconstructed from retained project context and official documentation, not a complete original terminal transcript. Later commands and measurements come from the supplied terminal logs. V4 source was inspected directly. The user confirmed V3 extraction and V4 history; every optional UI operation has not been individually verified.

### Contents
1. System and architecture
2. Docker installation on Ubuntu
3. Workspace and CPU container
4. Python, UV and IndicF5 dependencies
5. Model acquisition and voice references
6. CPU inference and optimization
7. NVIDIA Container Toolkit
8. Reusing the CPU environment on GPU
9. Checkpoint mismatch and GPU benchmarks
10. Offline operation and standalone generator
11. Expressive speech and dynamic voice library
12. Multi-section Studio engine
13. Volume, silence and mastering
14. Browser application V1–V4
15. CDI migration and stability
16. Everyday operation and voice management
17. Narration projects and history
18. Backup, recovery and troubleshooting
19. Verification ledger, source bundle and references

## 01 | System and architecture
**Recorded hardware and software**
- Ubuntu host: LabLap; exact host release not established in the available logs. Ubuntu 24.04 is the container base image, not necessarily the host OS.
- Intel Core i7-8850H, 6 physical cores / 12 threads; 32 GB installed RAM (about 30 GiB usable).
- NVIDIA Quadro P2000, 4,096 MiB VRAM, Pascal compute capability 6.1. Driver 580.196.07. `nvidia-smi` advertises CUDA 13.0 driver capability; PyTorch uses CUDA 12.4.
- Docker Engine 29.1.3; NVIDIA Container Toolkit 1.20.3; cgroup v2, systemd driver, default runtime runc.
- UV 0.13.15; Python 3.10.22; PyTorch/Torchaudio 2.6.0+cu124 (GPU) and 2.6.0+cpu (backup); NumPy 1.26.4; Transformers 4.49.0; x_transformers 2.31.20.
- IndicF5 package f5_tts 0.1.0; pinned Git commit 13f7c4d627cc10111aea8fe9c0039462cacacdc7. Model revision fb652a96e508091045890dae5bb99fe511facbcf. Vocos vocoder charactr/vocos-mel-24khz.

**Architecture:** Browser at 127.0.0.1:8765 -> host Python `studio/web.py` -> Docker exec -> `/studio/telugu/studio.py` -> IndicF5 + Vocos -> GPU -> WAV on shared host disk. The browser server is on the host, so the inference container can have `--network none`. FFmpeg also runs inside the container. No Compose, external TTS API or separate container per voice is needed.

Current containers: `qm-voice-telugu-gpu` (primary CDI GPU engine); `qm-voice-telugu-gpu-legacy` (stopped original GPU backup); `qm-voice-telugu` (stopped CPU backup). The local image is `qm-indicf5:gpu-v1`. English directories exist but no English engine is installed or selected.

**Command conventions:** HOST = Ubuntu terminal; CONTAINER = shell entered with docker exec. Do not copy shell prompts. A trailing backslash continues a command. `-i` is needed for piped/heredoc input, `-it` for an interactive terminal. The host project directory maps to `/studio` in both engine containers. Use absolute `/opt/indicf5/bin/python` for non-interactive commands; activation is optional.

## 02 | Docker installation on Ubuntu
**Reconstructed fresh-install procedure; skip on LabLap.** Docker isolates each voice engine and its Python libraries from the host. Use the official repository for the actual supported Ubuntu host release. If conflicting Docker packages are already installed, inspect the official instructions before removing anything; do not remove a working engine.

HOST — inspect OS and existing installation:
```bash
cat /etc/os-release
uname -m
docker --version
```
HOST — add the official Docker apt repository [1]:
```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF2
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF2
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin
sudo systemctl enable --now docker
sudo docker run --rm hello-world
```
What it does: adds the signing key and distribution-specific repository, installs the daemon/CLI/runtime and tests that an image can run. Buildx is optional for our CLI-only workflow; Compose is not required. This installs the repository's available version; it does not pin 29.1.3. To reproduce that version, inspect `apt-cache madison docker-ce` first.

HOST — allow the logged-in account to use Docker:
```bash
sudo usermod -aG docker "$USER"
newgrp docker
docker version
docker ps
```
Why: avoids repeated sudo for Studio's Docker commands. Docker group membership is effectively root-equivalent; do not grant it to untrusted users. Log out/in for other sessions to inherit the new group. `newgrp` starts a new shell; exit when done.

## 03 | Workspace and CPU container
HOST — create the persistent directory tree (safe to repeat):
```bash
mkdir -p ~/egit/VOICE_ENGINES
cd ~/egit/VOICE_ENGINES
mkdir -p telugu english studio models/{telugu,english}
mkdir -p voices/{telugu,english}/{male,female}
mkdir -p output/{telugu,english}
mkdir -p voices/{telugu,english}/{people,famous_voices,emotions,custom}
```
Layout:
```text
VOICE_ENGINES/
  telugu/          generate.py, studio.py, test jobs, start/stop
  english/         Reserved for future engine
  studio/          web.py, start.sh, web version backups
    jobs/          Saved narration JSON files
    voice_backups/ Previous reference files + profile.json
  models/telugu/   huggingface/ and torch/ caches
  models/english/  Reserved
  voices/telugu/   male/, female/, people/, custom/, ...
  voices/english/  Reserved profiles
  output/telugu/   Generated WAV files
  output/english/  Reserved output
```
HOST — historical CPU container creation (only if rebuilding from scratch):
```bash
docker pull ubuntu:24.04
docker run -dit --name qm-voice-telugu --hostname qm-voice \
  -v "$HOME/egit/VOICE_ENGINES:/studio" \
  -w /studio ubuntu:24.04 bash
docker exec -it qm-voice-telugu bash
```
`-d` detaches; `-i` keeps stdin open; `-t` allocates a TTY; `--name` gives a predictable identity; `-v` shares the real host files; `-w` sets the working directory. `bash` stays alive for later exec calls. A container is not a VM; host GPU drivers remain on the host. The bind mount is the reason models and outputs survive container replacement. Inspect it using `docker inspect qm-voice-telugu`.

CONTAINER — install system dependencies (historical):
```bash
apt update
apt install -y git curl wget ca-certificates ffmpeg \
  libsndfile1 espeak-ng build-essential
ffmpeg -version
```
Why: Git fetches source, curl/wget fetch dependencies, certificates enable HTTPS, FFmpeg converts media, libsndfile supports audio I/O, espeak-ng/build tools provide speech/dependency utilities. Some may not be required for every inference run. Do not confuse `ca-certificates` with misspelled package names.

## 04 | Python, UV and IndicF5 dependencies
**Historical reconstruction** based on recorded environment versions; the exact original pip resolver transcript is unavailable. Prefer the saved working Docker image for recovery. A fresh install may require resolving additional transitive dependencies.

CONTAINER — install UV and isolated Python [3]:
```bash
curl -LsSf https://astral.sh/uv/0.13.15/install.sh | \
  env UV_INSTALL_DIR=/usr/local/bin sh
uv --version
uv python install 3.10.22
uv venv --python 3.10.22 --seed /opt/indicf5
source /opt/indicf5/bin/activate
python --version
```
Why: UV manages a separate Python interpreter, avoiding dependency conflicts with Ubuntu's system Python. `--seed` installs pip into the virtual environment. Recorded interpreter directory: `/root/.local/share/uv/python/`. The venv's Python symlink depends on this directory, so copying only `/opt/indicf5` is insufficient.

CONTAINER — CPU wheels and pinned constraints [4, 5]:
```bash
python -m pip install torch==2.6.0+cpu torchaudio==2.6.0+cpu \
  --index-url https://download.pytorch.org/whl/cpu
cat > /studio/telugu/constraints.txt <<'EOF2'
torch==2.6.0+cpu
torchaudio==2.6.0+cpu
numpy==1.26.4
transformers==4.49.0
x_transformers==2.31.20
EOF2
python -m pip install -c /studio/telugu/constraints.txt \
  'git+https://github.com/AI4Bharat/IndicF5.git@13f7c4d627cc10111aea8fe9c0039462cacacdc7' \
  numpy transformers soundfile x_transformers
python -m pip check
python -c 'import torch,torchaudio,numpy,soundfile,transformers,f5_tts; print(torch.__version__)'
```
CPU wheels deliberately avoid NVIDIA CUDA packages. Constraints prevent pip from unexpectedly replacing key versions. This is a reconstructed minimal dependency command, not a full lockfile. If resolution fails, inspect the exact error and upstream requirements; do not blindly upgrade Torch. On the working machine, export the real installed inventory for recovery:
```bash
docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python \
  -m pip freeze > telugu/requirements-gpu-recorded.txt
```
The freeze is an inventory, not a guarantee that every version remains downloadable. Do not apply CPU constraints to GPU installation.

## 05 | Model acquisition and reference recordings
**Historical online stage.** IndicF5 is a gated Hugging Face model. Access was approved and a fine-grained token was used in the CPU container. Never put an actual token in a document, Git repository, shared workspace or shell command history. Review model terms and obtain explicit permission for speaker cloning and intended commercial use. Gated access alone does not grant all rights.

CONTAINER — set cache locations and authenticate interactively (reconstructed):
```bash
source /opt/indicf5/bin/activate
export HF_HOME=/studio/models/telugu/huggingface
export TORCH_HOME=/studio/models/telugu/torch
export HF_TOKEN_PATH=/root/.cache/huggingface/token
export CUDA_VISIBLE_DEVICES=""
huggingface-cli login
```
`HF_HOME` keeps the large model cache on the shared host drive. `HF_TOKEN_PATH` keeps the credential outside `/studio`. Empty CUDA_VISIBLE_DEVICES forces CPU for this experiment; do not use it on GPU. If the installed CLI differs, use its help or the installed huggingface_hub login API. Accept the model access conditions on its official page [5].

CONTAINER — initial download/load (reconstructed; internet required):
```bash
python - <<'PY'
from transformers import AutoModel
m = AutoModel.from_pretrained(
    'ai4bharat/IndicF5', trust_remote_code=True,
    revision='fb652a96e508091045890dae5bb99fe511facbcf')
print('Loaded')
PY
```
`trust_remote_code=True` executes repository Python; only use a trusted reviewed revision. Pinning the model revision prevents silent model-code changes. IndicF5 downloads its vocoder during initialization. Observed caches: roughly 1.4 GB model weights and 54.4 MB Vocos. Preserve the entire cache (including blobs, snapshots and modules), not just the symlinked weights file.

HOST — reference preparation, originally done using FFmpeg (example for existing male MP3):
```bash
docker exec qm-voice-telugu ffmpeg -n \
  -i /studio/voices/telugu/male/maleref.mp3 -t 10 \
  -ar 24000 -ac 1 -c:a pcm_s16le \
  /studio/voices/telugu/male/male_reference.wav
```
Repeat for `female/femaleref.mp3` -> `female/female_reference.wav`. `-t 10` selects ten seconds, `-ar` sample rate, `-ac` mono, PCM signed 16-bit; `-n` avoids overwriting. Write the exact spoken text as UTF-8 `reference.txt` in each folder. Choose authorized, clean, single-speaker audio without music. The original transcripts are not reproduced in this manual.

## 06 | CPU inference and optimization
CPU was tested first to prove the model, cache and reference recordings work independently of NVIDIA. The first two voice tests produced WAVs. Use 4 or 6 threads rather than all 12 logical threads. On CPU, use the original checkpoint-compatible model loading behavior; the GPU eager workaround was introduced later.

CONTAINER — reconstructed offline CPU example, after cache exists:
```bash
export HF_HOME=/studio/models/telugu/huggingface
export TORCH_HOME=/studio/models/telugu/torch
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=6 MKL_NUM_THREADS=6
/opt/indicf5/bin/python - <<'PY'
import torch, numpy as np, soundfile as sf
from pathlib import Path
from transformers import AutoModel
torch.set_num_threads(6)
m = AutoModel.from_pretrained('ai4bharat/IndicF5',
    trust_remote_code=True, local_files_only=True,
    revision='fb652a96e508091045890dae5bb99fe511facbcf')
b = Path('/studio/voices/telugu/male')
text = Path('/studio/telugu/test.txt').read_text(encoding='utf-8')
with torch.inference_mode():
    audio = m(text, ref_audio_path=str(b/'male_reference.wav'),
              ref_text=(b/'reference.txt').read_text(encoding='utf-8').strip())
audio = np.asarray(audio)
if audio.dtype == np.int16:
    audio = audio.astype(np.float32)/32768.0
sf.write('/studio/output/telugu/cpu_example.wav', audio, 24000)
PY
```
The above reads an existing text file; supply a UTF-8 Telugu script if rebuilding. `torch.inference_mode` disables training/autograd overhead. PCM normalization prevents treating int16 amplitudes as float audio.

Optimization: the installed inference routine accepts `nfe_step`. The default 32 was reduced to 16 by temporarily wrapping `model.forward.__func__.__globals__['infer_process']` and setting `kwargs['nfe_step']=16`. This preserves the pretrained model and halves the denoising steps. It is an internal API workaround pinned to this version, not a universal stable API.

Recorded same 3.48-second sample: 4 CPU threads: 168.68 s; 6 CPU threads: 133.45 s; 6-thread 16-step fast mode: 65.72 s. CPU was too slow for frequent full-video production, motivating GPU experiments. CPU container remains a backup; current `studio.py` and `generate.py` are GPU-only, so CPU fallback is manual, not automatic.

## 07 | NVIDIA Container Toolkit
**Historical setup.** Host NVIDIA driver was already working; do not reinstall it. Verify the driver first. Toolkit allows Docker to expose the host GPU devices and driver libraries inside a container. CUDA toolkit installation on the host is not required for the PyTorch wheels used here.

HOST — driver and apt repository (official reconstructed procedure [2]):
```bash
nvidia-smi
sudo apt install -y curl gpg
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt update
sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```
Repository/key commands are long but each continued line is part of one pipeline. Toolkit version recorded was 1.20.3; current apt candidate may differ. Restarting Docker may stop other workloads; do this only when safe. The runtime registration updated `/etc/docker/daemon.json`; no global default NVIDIA runtime was needed.

HOST — original diagnostic:
```bash
docker info --format '{{range $n, $r := .Runtimes}}{{$n}} {{end}}'
docker run --rm --runtime=nvidia --gpus all \
  ubuntu:24.04 nvidia-smi
```
Expected: nvidia runtime is listed and Quadro P2000 appears. This was verified. The legacy GPU mechanism later proved unstable; the final deployment uses native CDI (chapter 15), not this diagnostic flag.

## 08 | Reusing the CPU environment on GPU
Instead of repeating all Python installations, we copied the existing UV interpreter and venv to a new GPU container. Models/voices are already shared via `/studio`. The CPU backup stays unchanged.

HOST — historical GPU creation and copy:
```bash
docker run -dit --name qm-voice-telugu-gpu \
  --hostname qm-voice-gpu --gpus all \
  -v "$HOME/egit/VOICE_ENGINES:/studio" \
  -w /studio ubuntu:24.04 bash
docker exec qm-voice-telugu-gpu nvidia-smi
# Inspect the source venv before copying.
docker exec qm-voice-telugu cat /opt/indicf5/pyvenv.cfg
docker exec qm-voice-telugu readlink -f /opt/indicf5/bin/python
set -o pipefail
docker exec qm-voice-telugu tar -C / -cf - \
  opt/indicf5 root/.local/share/uv/python usr/local/bin/uv | \
  docker exec -i qm-voice-telugu-gpu tar -C / -xf -
docker exec -it qm-voice-telugu-gpu bash
```
Tar streams the files directly between containers, including the interpreter the venv points to. No Hugging Face token was copied. System packages are not copied by this command.

GPU CONTAINER — install the missing runtime tools and replace only Torch wheels:
```bash
apt update
apt install -y ffmpeg ca-certificates
source /opt/indicf5/bin/activate
uv --version
python --version
python -m pip install torch==2.6.0+cu124 \
  torchaudio==2.6.0+cu124 \
  --index-url https://download.pytorch.org/whl/cu124
python -m pip check
```
The installation automatically uninstalled CPU Torch/Torchaudio and added CUDA 12.4, cuDNN 9.1, cuBLAS and other NVIDIA libraries plus Triton 3.2.0. No need to manually remove the CPU wheels first. GPU pip check reported no broken requirements. These large wheels explain image size.

GPU CONTAINER — verify a real computation (not only detection):
```bash
python - <<'PY'
import torch, torchaudio
print(torch.__version__, torchaudio.__version__, torch.version.cuda)
assert torch.cuda.is_available()
print(torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))
x = torch.rand(1000,1000,device='cuda')
y = x @ x
torch.cuda.synchronize()
print('GPU computation: SUCCESS')
PY
```
Observed: 2.6.0+cu124, CUDA 12.4, Quadro P2000, capability (6,1), success. Older Pascal hardware is why we preserved this working wheel combination.

## 09 | Checkpoint mismatch and GPU benchmark
First GPU inference completed but its result was rejected as a valid quality benchmark: Torch compilation had been disabled using `TORCHDYNAMO_DISABLE=1`, removing `_orig_mod` prefixes that the saved checkpoint expected. The loader reported unused pretrained keys and newly initialized weights. That is not an acceptable inference checkpoint.

GPU CONTAINER — corrected loading verification:
```bash
unset TORCHDYNAMO_DISABLE
export HF_HOME=/studio/models/telugu/huggingface
export TORCH_HOME=/studio/models/telugu/torch
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
python - <<'PY'
import torch
from transformers import AutoModel
original_compile = torch.compile
def eager_compile(*a, **kw):
    kw['backend'] = 'eager'
    return original_compile(*a, **kw)
torch.compile = eager_compile
model, info = AutoModel.from_pretrained(
    'ai4bharat/IndicF5', trust_remote_code=True,
    revision='fb652a96e508091045890dae5bb99fe511facbcf',
    local_files_only=True, output_loading_info=True)
for key in ('missing_keys','unexpected_keys','mismatched_keys'):
    print(key, len(info[key]))
    assert not info[key]
model = model.to('cuda').eval()
print({str(p.device) for p in model.parameters()})
PY
```
Why: the eager backend retains the compiled wrapper's parameter naming without generating optimized Triton kernels. The verified loader reported zero missing, unexpected and mismatched keys. Initially the model was CPU-resident; explicit `.to('cuda').eval()` moved it to the GPU. This workaround is process-local and does not alter installed packages or model weights.

Recorded valid benchmark, same short 3.48-second narration:
| Mode | Seconds | Steps |
| --- | --- | --- |
| CPU quality (6 threads) | 133.45 | 32 |
| CPU fast | 65.72 | 16 |
| GPU quality | 34.28 | 32 |
| GPU fast | 17.28 | 16 |
GPU quality was 3.89x faster than CPU quality; GPU fast was 7.72x faster (87.05% reduction). Peak GPU reservation about 1,452–1,456 MiB. The earlier 34.42 s result had checkpoint mismatch and is excluded. Peak reservation is PyTorch allocator memory, not total GPU usage. Benchmarks are single runs and not full-length projections.

## 10 | Offline operation and standalone generator
The validated GPU generator was saved as `telugu/generate.py`. Its final version includes speed and arbitrary voice roots. A reconstructed copy is in the source bundle. The real local script should be retained if it differs.

What the generator does: sets cache/offline environment variables, validates arguments, finds `reference.wav` or the legacy `<folder>_reference.wav` plus `reference.txt`, verifies CUDA and checkpoint keys, applies the eager backend and sampling/speed wrapper, reads UTF-8 input and exports 24 kHz WAV. The pinned model is never redownloaded during normal inference.

HOST — list profiles and generate a single voice:
```bash
cd ~/egit/VOICE_ENGINES
docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python \
  /studio/telugu/generate.py --list-voices
docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python \
  /studio/telugu/generate.py --voice male --mode fast \
  --speed 1.0 --text /studio/telugu/test.txt \
  --output /studio/output/telugu/male_example.wav
```
`--text` is a file path, not the literal narration. `--voice` is relative to `--voices-root` (default `/studio/voices/telugu`). `--mode fast` = 16 steps; `quality` = 32. `--speed` accepts 0.75–1.25.

Historical true-offline test: the original bridge network was disconnected and generation still succeeded (49.64 s for 14.78 s audio). The replacement CDI container now has `--network none` from creation. Do not reconnect its network for ordinary use.
```bash
# Inspect the current final configuration.
docker inspect qm-voice-telugu-gpu \
  --format '{{.HostConfig.NetworkMode}}'
# Expected: none
```
The message `Download Vocos from huggingface ...` is a loader message, not proof of a network transfer. Successful generation without networking confirmed cache use. Inference flags plus isolation are both valuable. If a cache file is missing, restore it from backup or arrange a controlled authenticated download outside the normal offline engine.

## 11 | Expressive speech and dynamic voice library
User goal: energetic hooks, slower clear explanations, varied pacing for viewer engagement, and future named or emotion-specific profiles. IndicF5 does not provide guaranteed instruction-based emotions; reference prosody, text punctuation, speed, pauses and section gain shape delivery. Do not insert stage directions such as [ANGRY] into spoken text.

Verified installed signature (inspect anytime):
```bash
docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python -c \
  'import inspect; from f5_tts.infer.utils_infer import infer_process; print(inspect.signature(infer_process))'
```
Observed defaults: target_rms=0.1, cross_fade_duration=0.15, nfe_step=32, cfg_strength=2.0, sway_sampling_coef=-1.0, speed=1.0, fix_duration=None, device='cuda' (GPU). Our code overrides only speed and nfe_step. Original patch bug: `def configured_infer(*args, **kwargs)` shadowed CLI args; fixed by renaming local `*infer_args` and retaining `args.speed`. No reinstall required.

| Male sample speed | Audio duration | Inference |
| --- | --- | --- |
| 0.85 | 18.30 s | 53.71 s |
| 1.00 | 15.83 s | 49.64 s |
| 1.15 | 13.74 s | 47.39 s |
Female speed 1.15 produced 9.45 s in 30.16 s. Natural speaking rates differ; shorter duration is not proof of correct pronunciation.

Voice profiles are directories under a configurable root, not models. For instance `voices/telugu/people/my_narrator/energetic/` and `.../calm/` may contain different authorized recordings of the same speaker. Arbitrary nesting is supported, including the user's `male/neslin/scene` path. The root can be relative to workspace or an absolute path inside it in the browser. New profiles require canonical `reference.wav` + `reference.txt`; legacy male/female names still work. For future emotional variants, record expressive examples of the same consenting speaker and use their exact transcripts. Folder labels do not independently create emotional speech.

## 12 | Multi-section Studio engine
The initial mixed-speed experiment called `generate.py` twice, then concatenated two mono WAV arrays with 12,000 zero samples = 500 ms at 24 kHz. It worked but reloaded the model twice. `telugu/studio.py` was then created to load once per entire job, not once per section. Each job validates profiles and settings, then performs sequential GPU inference with a different reference and speed/steps per section. It inserts requested silence and merges the arrays. A reconstructed complete script is supplied separately.

HOST — create a reusable test job from the existing `test.txt`:
```bash
python3 - <<'PY'
import json
from pathlib import Path
base = Path('telugu')
text = (base/'test.txt').read_text(encoding='utf-8').strip()
s = [x.strip()+'.' for x in text.split('.') if x.strip()]
assert len(s) >= 3
job = {'sections': [
    dict(voice='male', text=' '.join(s[:2]), speed=1.15,
         mode='fast', pause_ms=500, volume_db=2),
    dict(voice='female', text=' '.join(s[2:]), speed=0.85,
         mode='fast', pause_ms=0, volume_db=0)]}
(base/'manual_test_job.json').write_text(
    json.dumps(job, ensure_ascii=False, indent=2), encoding='utf-8')
PY
docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python \
  /studio/telugu/studio.py --voices-root /studio/voices/telugu \
  --job /studio/telugu/manual_test_job.json \
  --output /studio/output/telugu/manual_test.wav
```
This is a new example derived from the tested job, with mixed voices and volume settings. It assumes a multi-sentence Telugu test file. The simple period split is only for this sample; use manually separated natural sections for production. The job schema is a JSON object with `sections`, each holding `voice`, `text`, `speed`, `mode`, `pause_ms` and `volume_db`. The browser also stores `root` for history.

Verified: two male sections rendered in 53.65 s for 16.36 s audio, peak 1,528 MiB. Nested test copied the female reference to a temporary `custom/profile_test_*` directory and generated a male-to-female transition in 45.35 s for 13.59 s audio, peak 1,516 MiB; temporary profile was removed. Both succeeded with a single model load. No need for a model per speaker.

## 13 | Volume, silence and mastering
The Studio engine accepts per-section gain of -12 to +6 dB. The patch multiplies each float waveform by `10 ** (volume_db / 20)`. Pauses use `round(24000 * pause_ms / 1000)` zero samples. At export, a global peak ceiling of -1 dBFS is applied only if needed, preserving the relative volume between sections:
```python
combined = np.concatenate(parts)
peak = float(np.max(np.abs(combined)))
ceiling = 10 ** (-1.0 / 20)
if peak > ceiling:
    combined *= ceiling / peak
sf.write(output, combined, 24000, subtype='PCM_16')
```
Why: avoids export overload and preserves headroom. This is sample-peak attenuation, not a compressor, true-peak limiter, loudness normalization or clipping restoration. If the model already clipped samples, scaling cannot repair the original distortion. Gain may be attenuated along with the entire job, so a +5 dB setting is not guaranteed to remain +5 dB absolute loudness.

Verified volume test: opening +3 dB, explanation -2 dB; 54.63 s generation; 16.95 s output; log final peak -1.0 dBFS; peak VRAM 1,528 MiB.

HOST — check output without altering it:
```bash
docker exec qm-voice-telugu-gpu ffprobe -v error \
  -show_entries stream=codec_name,sample_rate,channels:format=duration \
  /studio/output/telugu/volume_test.wav
```
Recommended output: 24 kHz mono PCM 16-bit. Listen to every section for correct words, naturalness and speaker consistency. For long videos, use manageable section sizes and avoid assuming the 1–100 section / 20,000 character UI limits are safe GPU inference limits. Full-length production stress testing remains pending.

## 14 | Browser application: versions 1–4
The browser server uses Python's standard library (`ThreadingHTTPServer`), runs on the Ubuntu host and listens only on 127.0.0.1. No Flask, Gradio, additional packages or exposed Docker port is needed. A worker invokes `docker exec` with an argument list (no shell interpolation); jobs run one at a time. The GPU container remains offline.

| Version | Development milestone |
| --- | --- |
| V1 | Voice selection, multi-section editor, speed, gain, pauses, quality, log polling and WAV playback/download |
| V2 | Create/load/update nested profiles, exact transcript, permission confirmation, reference backups; strict WAV input |
| V3 | Raw audio/video upload, clip start/duration, FFmpeg conversion, preview, then save |
| V4 | Persistent narration history, reopen scripts, playback/download saved audio; saves voice root |

The real four version files are included in the source bundle. The user's browser tests verified generation, new nested profile creation and generation, V3 working and V4 narration history. The user specifically left loading the existing male and female profiles unchecked earlier; do not claim those individual operations were tested.

HOST — historical installation and upgrade pattern:
```bash
cd ~/egit/VOICE_ENGINES
mkdir -p studio
# Initial install (historical):
cp ~/Downloads/qm_voice_web.py studio/web.py
# Later V1 -> V2 -> V3 -> V4, when server is stopped:
cp studio/web.py studio/web_v1.py
cp ~/Downloads/qm_voice_web_v2.py studio/web.py
cp studio/web.py studio/web_v2.py
cp ~/Downloads/qm_voice_web_v3.py studio/web.py
cp studio/web.py studio/web_v3.py
cp ~/Downloads/qm_voice_web_v4.py studio/web.py
python3 studio/web.py
```
Do not rerun this historical sequence on V4. For future upgrades, save a unique backup of current `web.py`, syntax-check the new file, replace it, restart and test. The current V4 `--workspace` defaults to the parent of the studio directory; `--port` defaults to 8765. Keep the workspace at the same bind-mount location.

V4 API map: GET `/api/voices`, `/api/profile`, `/api/reference`, `/api/jobs/<id>`, `/api/output/<id>`, `/api/history`, `/api/history/<id>`, `/api/history-audio/<id>`; POST `/api/clip`, `/api/profiles`, `/api/jobs`. Jobs use UUID hex IDs. Normal HTTP codes: 200 success, 202 accepted, 206 partial audio response. Favicon 404 is harmless. 400 is validation/read error; 409 conflict (e.g. busy). See the actual code for full validation.

## 15 | CDI migration and GPU stability
Original GPU container used `--gpus all`. After working inference, the engine repeatedly failed with `AssertionError: CUDA unavailable`; in-container `nvidia-smi` returned `Failed to initialize NVML: Unknown Error` while host `nvidia-smi` still worked. Restarting the container restored access temporarily. The host uses systemd cgroup v2, consistent with NVIDIA's documented legacy GPU access issue [2, 6]; the exact original trigger was not established.

HOST — diagnosis and CDI compatibility (verified):
```bash
nvidia-smi
docker exec qm-voice-telugu-gpu nvidia-smi
docker info --format 'Cgroup: {{.CgroupDriver}} {{.CgroupVersion}}'
nvidia-ctk cdi list
systemctl status nvidia-cdi-refresh.service --no-pager
docker run --rm --pull never --network none \
  --device nvidia.com/gpu=all ubuntu:24.04 nvidia-smi
```
CDI device discovery reported three names (index, UUID, all). Refresh service completed with 0/SUCCESS; inactive (dead) is normal for a one-shot service. The temporary CDI test passed. CDI provides native device injection without relying on the legacy GPU hook.

HOST — historical migration (already done; do not repeat on current system):
```bash
# Stop the web server when idle first (Ctrl+C).
df -h /var/lib/docker
docker ps -s
docker stop qm-voice-telugu-gpu
docker commit qm-voice-telugu-gpu qm-indicf5:gpu-v1
docker images qm-indicf5
docker rename qm-voice-telugu-gpu qm-voice-telugu-gpu-legacy
docker run -dit --name qm-voice-telugu-gpu \
  --hostname qm-voice-gpu --runtime=runc --network none \
  --device nvidia.com/gpu=all \
  -v "$HOME/egit/VOICE_ENGINES:/studio" \
  -w /studio qm-indicf5:gpu-v1 bash
```
Commit produced image ID b7a30052ba86 (14.5 GB disk usage, 5.38 GB content size reported); the original container filesystem changes were 9.07 GB. No progress bar during commit is normal. Docker commit excludes bind-mounted data; models, profiles and scripts stay on host. Retained old name for new primary so web and launcher need no changes. Original container retained as backup. Check image space before snapshotting.

HOST — final verified stability test (only when no workloads would be disrupted):
```bash
sudo systemctl daemon-reload
docker exec qm-voice-telugu-gpu nvidia-smi
docker exec qm-voice-telugu-gpu /opt/indicf5/bin/python -c \
  "import torch; assert torch.cuda.is_available(); print(torch.ones(1, device='cuda')); print('CUDA: OK')"
```
Passed after daemon reload; user then completed three consecutive browser generations without refresh. CDI addresses the known failure mechanism; long-term reliability is not guaranteed. Keep backups until confidence is established.

## 16 | Everyday operation and voice management
HOST — the verified one-command launcher (already exists):
```bash
cd ~/egit/VOICE_ENGINES
cat > studio/start.sh <<'EOF2'
#!/bin/bash
set -e
cd "$(dirname "$0")/.."
docker start qm-voice-telugu-gpu
echo "Checking GPU..."
docker exec qm-voice-telugu-gpu nvidia-smi > /dev/null
echo "GPU ready"
echo "Starting QM Voice Studio..."
exec python3 studio/web.py
EOF2
chmod +x studio/start.sh
./studio/start.sh
```
Open http://127.0.0.1:8765. Start script checks NVML (not a full tensor computation), then replaces the shell with the web server. Keep terminal open. Ctrl+C when idle stops the web server but leaves GPU container running. To stop everything when idle: Ctrl+C then `./telugu/stop.sh` (or `docker stop qm-voice-telugu-gpu`). `./telugu/start.sh` starts only the engine. CPU and legacy GPU backups should remain stopped in normal use.

**Add a voice from audio or video (V4):** Expand Manage voice profiles; choose New profile; enter a relative path such as `people/my_narrator/energetic`; select MP3/WAV/MP4 or supported media; set start in seconds and duration (default 10); click Extract & preview clip; listen; enter the exact transcript; confirm rights; save. New profiles automatically appear after refresh. For existing profiles, choose Load profile and edit; allow updating only when intentional. Leaving the media file empty updates transcript only. Editing an existing reference creates backup under `studio/voice_backups/<UUID>/` with original files and profile.json. Do not put multiple unrelated speakers in one reference.

**V4 actual media limits:** 200 MB input, start 0–86,400 seconds, duration 1–30 s, minimum extracted audio 1 s; 120 s FFmpeg timeout. Uses first audio stream, rejects no-audio or invalid clips, does not remove music or transcribe. Local temporary files live under `studio/clip_*` and are normally cleaned up. Format whitelist includes MOV/MP4, MP3, WAV, Matroska/WebM, FLAC, AAC, OGG, AVI and others supported by installed FFmpeg. Profile path segments allow alphanumeric, spaces, underscores, hyphens and dots (no hidden/dot traversal names). Writes restricted to workspace `voices/`. All processing remains local.

## 17 | Narration projects and history
**Create a video narration:** choose voice root (`voices/telugu`) and Refresh voices. Add sections; paste only spoken Telugu text. Select the voice and quality per section, preview the reference and set pacing. V4's delivery presets set speed and pause only; they do not synthesize true emotion independently of reference audio.

| Section | Speed | Gain | Pause after |
| --- | --- | --- | --- |
| Energetic hook | 1.15 | +2 dB | 300–500 ms |
| Friendly intro | 1.00 | 0 dB | 400 ms |
| Clear explanation | 0.85–0.90 | 0 dB | 500–600 ms |
| Suspense/reveal | 0.90 | 0 dB | 900 ms |
| Conclusion | 1.00–1.05 | 0 dB | 0 ms |
These are suggested starting settings, not verified emotion classes. Use fast 16-step mode for drafts, quality 32-step mode when listening comparison warrants it. Click Generate narration, follow live logs, listen to combined audio, download WAV. For multiple sections, set zero pause on the final section unless trailing silence is desired.

**History:** V4 stores scripts as `studio/jobs/<UUID>.json` and output as `output/telugu/<UUID>.wav`. It reconstructs history from these files after restart, newest first. Select a job, reopen the saved script (replaces current editor after confirmation), or play/download completed audio. Old V1–V3 jobs without root metadata ask for the current root. Missing or renamed profiles prevent reopening until repaired. History does not snapshot reference audio; reopening and regenerating after a voice replacement may sound different. The old WAV remains unchanged. Current job logs/status are in memory; after restart, missing/invalid audio shows as `no saved audio`, not a complete persisted failure log. Avoid stopping the server during a job.

Actual V4 server limits: one active job, 1–100 sections, non-empty text up to 20,000 characters per section, speed 0.75–1.25, gain -12 to +6 dB, pause integer 0–10,000 ms. JSON submission max 4 MB, profile request max 12 MB. Do not expose this local unauthenticated server to the internet or LAN. It can invoke Docker with host-user permissions. For privacy, keep reference media and generated scripts out of public Git repos.

## 18 | Backup, recovery and troubleshooting
**Recommended backup procedure (new operational guidance; not yet executed on LabLap).** Stop the web server and wait until no jobs are running. Choose a private backup location on a separate drive with sufficient space. Model cache may include symlinks; tar preserves them. Avoid distributing model weights or recordings without rights. The Docker image and workspace are separate backups.
```bash
cd ~/egit/VOICE_ENGINES
mkdir -p "$HOME/qm-backup"
# Backup all shared project data, including hidden files and symlinks.
tar -czf "$HOME/qm-backup/workspace-$(date +%F).tar.gz" \
  -C "$HOME/egit" VOICE_ENGINES
# Save the working committed GPU image (not running container state).
docker image save -o "$HOME/qm-backup/qm-indicf5-gpu-v1.tar" \
  qm-indicf5:gpu-v1
sha256sum "$HOME/qm-backup/"*.tar* > "$HOME/qm-backup/SHA256SUMS"
```
Copy backups to separate storage. Review credentials/private files before archiving; HF token originally stored outside workspace in CPU container. The committed GPU image was made from a container whose interpreter copy excluded that token, but inspect for other secrets before sharing. A fresh snapshot is required if later package changes must be captured. Never use `docker export` as a substitute for `docker image save` when preserving image layers/configuration.

**Restore on a compatible host:** install Docker + NVIDIA toolkit, verify CDI, restore workspace to correct location (review tar contents first), load image with `docker load -i <backup-image.tar>`, recreate using chapter 15 CDI command, verify CUDA and generate a short job. Do not overwrite a working workspace or reuse a container name that exists without reviewing backups. CPU image/container backup is separate from GPU image. Legacy container can be retained stopped; deletion is optional and not performed by this manual. Avoid `docker system prune -a` or `docker volume prune` indiscriminately.

### Troubleshooting quick reference
- CUDA unavailable / NVML unknown error: compare host and container `nvidia-smi`, run tensor check (chapter 15), check `docker inspect` device configuration and CDI list. If idle, `docker restart qm-voice-telugu-gpu` can recover. Do not reinstall Torch first. If CDI fails after driver update, inspect NVIDIA CDI refresh service/spec and regenerate per official docs [6].
- Missing/unexpected checkpoint keys: reject output; unset TORCHDYNAMO_DISABLE and use the eager wrapper, pinned revision and loading_info assertions (chapter 9).
- Profile file cannot be read: browser file handle may be stale or permissions insufficient. Copy to a readable local folder and reselect. V3/V4 converts sources; check first audio stream, duration, 200 MB limit. If server returns 400, inspect exact error, host permissions and file format. Do not chmod 777 the project.
- No voices: check correct root, nonempty reference.txt and recognized WAV name; refresh. Voice IDs are relative paths and case-sensitive. For read/write ownership failures inspect `ls -l` before adjusting specific files.
- Port 8765 in use: stop the old server when idle or run `python3 studio/web.py --port 8766` and open that port. Do not kill unrelated processes blindly.
- OOM: shorten sections, ensure no parallel GPU jobs, inspect `nvidia-smi`; do not assume reducing steps halves VRAM. Long scripts not yet validated.
- Garbled Telugu terminal echo: the observed octal sequences were terminal display; actual UTF-8 input generated speech. Use UTF-8 text files and browser, not pasted escape sequences.
- Failed output: review log; do not treat an existing filename as success. History validates WAV header and declared data length but is not an audio-quality test.

## 19 | Verification ledger and references
**Measured milestones from supplied logs:**
| Test | Inference / output | Peak reserved |
| --- | --- | --- |
| GPU quality, short | 34.28 s / 3.48 s | 1452 MiB |
| GPU fast, short | 17.28 s / 3.48 s | 1456 MiB |
| Male fast, longer | 49.64 s / 15.83 s | 1486 MiB |
| Female fast, longer | 33.38 s / 10.87 s | 1496 MiB |
| Network disconnected | 49.64 s / 14.78 s | 1486 MiB |
| Single-load two sections | 53.65 s / 16.36 s | 1528 MiB |
| Nested multi-voice | 45.35 s / 13.59 s | 1516 MiB |
| Volume test | 54.63 s / 16.95 s | 1528 MiB |
| Browser female quality | 49.65 s / 8.41 s | 1492 MiB |
Browser example output duration includes 900 ms pause. GPU test passed after systemd reload; three consecutive jobs completed; launcher verified; user confirmed V3 extraction and V4 history. These are recorded observations, not a new benchmark. Remaining: individual existing-profile load verification, longer production scripts, expressive reference listening comparison, automatic transcription, independent project saves, per-section regeneration, history enhancements and English engine selection. User approved current voice quality. No full production/commercial license audit is claimed.

**Source bundle:** `QM_Voice_Studio_Source_Bundle.zip` contains actual available V1–V4 web downloads, V4 as studio/web.py, reconstructed final `telugu/generate.py` and `telugu/studio.py`, and launch scripts. These reconstructed files are syntax-checked, not exact copies of host files and not freshly GPU-tested. Use as reference; compare against your working local scripts before overwriting. No voice recordings, transcripts, credentials, model weights, job history, Docker image or dependencies are included. The ZIP alone cannot run the engine.

**References for fresh installation and troubleshooting** (official resources; consulted for reconstruction, not proof of your original commands):
[1] Docker Engine on Ubuntu: https://docs.docker.com/engine/install/ubuntu/
[2] NVIDIA Container Toolkit installation: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html
[3] UV installation and Python management: https://docs.astral.sh/uv/getting-started/installation/ and https://docs.astral.sh/uv/guides/install-python/
[4] PyTorch previous versions: https://pytorch.org/get-started/previous-versions/
[5] IndicF5 source and model: https://github.com/AI4Bharat/IndicF5 and https://huggingface.co/ai4bharat/IndicF5
[6] NVIDIA CDI and troubleshooting: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html and https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/troubleshooting.html
[7] Docker commit, image save and device flags: https://docs.docker.com/reference/cli/docker/container/commit/ ; https://docs.docker.com/reference/cli/docker/image/save/ ; https://docs.docker.com/reference/cli/docker/container/run/

**End of current baseline:** QM Voice Studio V4, Telugu engine operational, 16 December 2026. Document new changes and measured tests before advancing to V5 or English.
