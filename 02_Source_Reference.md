# Volume 2 | Tracked file and function reference

Source baseline: main and RELEASE-1, uploaded Git snapshots; Dev3 commit 4a05958.

## .gitignore

Exclude generated/private/local artifacts from Git tracking.

Size: 672 bytes. SHA256: 759ec8e5650752e48aa6d3ad65d386529ffb9e387f4f7ac250e77e303599aad7.

Source length: 58 lines.

```text
# AI models and caches
/models/
/.cache/

# Private voice recordings and generated audio
/voices/
/output/
*.wav
*.mp3
*.mp4
*.flac
*.m4a

# Studio runtime data
/studio/jobs/
/studio/voice_backups/

# Python environment
__pycache__/
*.pyc
.venv/
venv/

# Credentials
.env
.env.*
*.pem
*.key

# Temporary and backup files
*.bak
*.tmp
*.py.before-*

# Additional model and checkpoint protection
*.safetensors
*.ckpt
*.pt
*.pth
*.onnx
*.gguf
*.bin

# Additional audio and video formats
*.ogg
```

## QM_VOICE_STUDIO_BUNDLES/SHA256SUMS

Integrity manifest: expected digest and relative artifact path.

Size: 2,393 bytes. SHA256: 724fbf7cd2a040ea08b29a523e4e8e36b6de2335192f35298385b5252c466560.

Source length: 24 lines.

Manifest entries: 24. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/branding/icon-256.png

Branding or browser/desktop icon asset; not executable source.

Size: 17,474 bytes. SHA256: 414adf25591baff43bc9a8c5d0ccea1f3897b950b161525751294b1b465dac15.

## QM_VOICE_STUDIO_BUNDLES/branding/icon-32.png

Branding or browser/desktop icon asset; not executable source.

Size: 1,645 bytes. SHA256: 8f2250ccd198f901997f887f4a5b05fbcbaf006bba2ef4a3f2a9e37db394ff36.

## QM_VOICE_STUDIO_BUNDLES/branding/icon.ico

Branding or browser/desktop icon asset; not executable source.

Size: 35,251 bytes. SHA256: e810394e0a83f7722fe642b187ae7cdd3f0719b4b63a68d7670cdcb956e16722.

## QM_VOICE_STUDIO_BUNDLES/branding/logo.png

Branding or browser/desktop icon asset; not executable source.

Size: 124,213 bytes. SHA256: 0deec83b3125ac93a4a02c8df980d2b7586c40581bccbc485aee26c9cbacc0da.

## QM_VOICE_STUDIO_BUNDLES/docs/v2/QM_Voice_Studio_V2_Technical_Manual.md

Project documentation or component README.

Size: 12,681 bytes. SHA256: 57656dfa8943eba4b02ff12c5a87bb6cfe77e1c8997cd64c15f24588e4b38d51.

Source length: 124 lines.

## QM_VOICE_STUDIO_BUNDLES/docs/v2/QM_Voice_Studio_V2_User_Manual.md

Project documentation or component README.

Size: 12,161 bytes. SHA256: 66bcb54b1094f17935b70e80bddd62acecc48eaace167e49006d6131c19a35a8.

Source length: 99 lines.

## QM_VOICE_STUDIO_BUNDLES/engines/Dockerfile

Container build recipe; inspect instructions below for exact role.

Size: 2,047 bytes. SHA256: 8d8aced8a51be7fce10ae453ed406c62bb2672ec18098eed1e0e3cbe1b235032.

Source length: 72 lines.

Code landmarks (actual source lines; read in order):
L1: ARG UV_VERSION
L3: FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv_source
L5: FROM ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391
L7: ARG PYTHON_VERSION
L8: ARG VENV_PATH
L10: ENV DEBIAN_FRONTEND=noninteractive
L11: ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python
L12: ENV UV_HTTP_TIMEOUT=300
L13: ENV UV_LINK_MODE=copy
L14: ENV PYTHONUNBUFFERED=1
L16: # System dependencies
L17: RUN apt-get update && \
L27: # Pinned UV package manager
L28: COPY --from=uv_source /uv /uvx /usr/local/bin/
L30: # Exact Python environment
L31: ENV VIRTUAL_ENV=${VENV_PATH}
L32: ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"
L34: RUN --mount=type=cache,target=/root/.cache/uv \
L38: # Verified dependency inventory
L39: COPY requirements.lock.txt /tmp/requirements.lock.txt
L41: # Separate CUDA-specific PyTorch packages
L42: RUN grep -vE '^(torch|torchaudio)==' \
L46: # Install the exact captured dependencies
L47: RUN --mount=type=cache,target=/root/.cache/uv \
L54: # Install CUDA 12.4 PyTorch binaries
L55: RUN --mount=type=cache,target=/root/.cache/uv \
L63: # Validate installed dependencies
L64: RUN uv pip check --python "${VIRTUAL_ENV}/bin/python"
L66: # Validate runtime imports
L67: RUN python --version && \
L70: WORKDIR /studio
L72: CMD ["bash"]

Execution excerpt:

```text
ARG UV_VERSION

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv_source

FROM ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391

ARG PYTHON_VERSION
ARG VENV_PATH

ENV DEBIAN_FRONTEND=noninteractive
ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python
ENV UV_HTTP_TIMEOUT=300
ENV UV_LINK_MODE=copy
ENV PYTHONUNBUFFERED=1

# System dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        git \
        ffmpeg \
        libsndfile1 \
        build-essential && \
    rm -rf /var/lib/apt/lists/*

# Pinned UV package manager
COPY --from=uv_source /uv /uvx /usr/local/bin/

# Exact Python environment
ENV VIRTUAL_ENV=${VENV_PATH}
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"

RUN --mount=type=cache,target=/root/.cache/uv \
    uv python install "${PYTHON_VERSION}" && \
```

## QM_VOICE_STUDIO_BUNDLES/engines/english/requirements.lock.txt

Dependency version constraints or frozen package inventory for reproducible environments.

Size: 2,321 bytes. SHA256: c3da0e1b45ad8dab07ddab152d23b177f84f1c2c7750150a6fb9af1ae05b7747.

Source length: 125 lines.

## QM_VOICE_STUDIO_BUNDLES/engines/telugu/requirements.lock.txt

Dependency version constraints or frozen package inventory for reproducible environments.

Size: 2,919 bytes. SHA256: 57cbb9cac99d42fe16edcfadf57b0410e51bf620aba0a7eddd4da8a2cb097cce.

Source length: 147 lines.

## QM_VOICE_STUDIO_BUNDLES/image-inventory.txt

Project text inventory or test input.

Size: 398 bytes. SHA256: 47eb0e4d5be66a9895b0ac281e249352a54a5a19394dce9afce456d4ed5bc8c3.

Source length: 4 lines.

## QM_VOICE_STUDIO_BUNDLES/installers/common/install_progress.py

Estimate download completion from manifest and log evidence.

Size: 4,195 bytes. SHA256: f5cddde7b0b034f45304583f1a69f29f5e576582efbf13e765835c2f955358ba.

Source length: 185 lines.

Imports: import argparse; import ast; import re; from pathlib import Path

Lines 9-41: manifest(path, edition). Read selected model manifest. Calls: ast.parse, ast.walk, ValueError, path.read_text, isinstance, ast.literal_eval, ast.literal_eval(call.args[2]).items.

Lines 44-141: progress(log, files). Compute progress from observed log/file information. Calls: set, log.splitlines, min, raw.strip, re.fullmatch, sum, max, int, done.clear, files.values, line.startswith, len, done.add.

Lines 144-181: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, manifest, progress, args.log.exists, args.log.read_text, print, Path(__file__).resolve, text.replace, Path.

## QM_VOICE_STUDIO_BUNDLES/installers/common/prepare_runtime.sh

Prepare or reuse engine and Studio images; verify model store and download missing resources.

Size: 4,288 bytes. SHA256: dc2552a6a5e323a3c0224c38e5200697c8086b80cad9d9d94753d1a0105c7718.

Source length: 78 lines.

Code landmarks (actual source lines; read in order):
L2: # Common runtime preparation for Linux/WSL on AMD64.
L4: BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
L5: CORE="$BASE/portable-v2"
L6: EDITION="${1:-mixed}"
L7: MODELS="${2:?Supply the model directory}"
L8: MODE="${3:---reuse-only}"
L16: MODELS="$(realpath -m "$MODELS")"
L44: STUDIO=qm-studio:portable-v2
L45: CONTEXT="$CORE/source/studio"
L46: FP="$(cd "$CONTEXT"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
L63: # Only automatically populate missing/empty language stores. Avoid silently repairing existing data.

Execution excerpt:

```text
#!/usr/bin/env bash
# Common runtime preparation for Linux/WSL on AMD64.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
EDITION="${1:-mixed}"
MODELS="${2:?Supply the model directory}"
MODE="${3:---reuse-only}"
fail(){ echo "[ERROR] $*" >&2; exit 1; }
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in --reuse-only|--install) ;; *) fail 'Use --reuse-only or --install';; esac
[[ "$(uname -m)" == x86_64 ]] || fail 'Current CUDA-enabled engine build is AMD64 only'
for cmd in docker sha256sum realpath flock; do command -v "$cmd" >/dev/null || fail "Missing $cmd"; done
docker info >/dev/null || fail 'Docker unavailable'
(cd "$BASE"; sha256sum -c SHA256SUMS)
MODELS="$(realpath -m "$MODELS")"
case "$MODELS" in *,*|*$'\n'*) fail 'Unsupported model path';; esac
if [[ "$MODE" == --install ]]; then
    mkdir -p "$MODELS"
else
    test -d "$MODELS" || fail 'Model directory missing'
fi
echo '===== PREPARE ENGINE IMAGES ====='
for lang in "${LANGS[@]}"; do
    case "$lang" in
        english) IMG=qm-chatterbox-turbo:bundle-v1; UV=0.13.17; PYVER=3.11.18; VENV=/opt/chatterbox;;
        telugu) IMG=qm-indicf5:bundle-v1; UV=0.13.15; PYVER=3.10.22; VENV=/opt/indicf5;;
    esac
    if docker image inspect "$IMG" >/dev/null 2>&1; then
        echo "[REUSE] $IMG"
    else
        [[ "$MODE" == --install ]] || fail "Missing $IMG"
        docker buildx build --platform linux/amd64 --load --progress=plain \
            --build-arg "UV_VERSION=$UV" --build-arg "PYTHON_VERSION=$PYVER" \
            --build-arg "VENV_PATH=$VENV" -f "$BASE/engines/Dockerfile" \
```

## QM_VOICE_STUDIO_BUNDLES/installers/common/v2/build_common_payload.sh

Package common source and generate checksums.

Size: 3,047 bytes. SHA256: 80f10d5247775241f716a6acfe900912722a13321c721c62b14a2e2d84d3943a.

Source length: 74 lines.

Code landmarks (actual source lines; read in order):
L2: # Run from the bundle project root; packaging never builds or downloads images/models.
L4: KIT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
L5: BASE="$(cd "${1:-$PWD}" && pwd -P)"
L6: DIST="$BASE/dist/common"
L8: STAGE="$(mktemp -d)"
L10: PAYLOAD="$STAGE/qm-voice-studio"
L11: FILES=(
L47: FP="$(cd "$PAYLOAD/portable-v2/source/studio"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
L63: ARCHIVE=qm-voice-studio-portable-v2-dev1.tar.gz
L68: # Reuse-only acceptance from extracted payload, not development tree.

Execution excerpt:

```text
#!/usr/bin/env bash
# Run from the bundle project root; packaging never builds or downloads images/models.
set -euo pipefail
KIT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
BASE="$(cd "${1:-$PWD}" && pwd -P)"
DIST="$BASE/dist/common"
mkdir -p "$DIST"
STAGE="$(mktemp -d)"
trap 'rm -rf -- "$STAGE"' EXIT
PAYLOAD="$STAGE/qm-voice-studio"
FILES=(
 portable-v2/source/english/generate.py
 portable-v2/source/english/studio.py
 portable-v2/source/telugu/generate.py
 portable-v2/source/telugu/studio.py
 portable-v2/source/common/engine_api.py
 portable-v2/source/studio/web_container.py
 portable-v2/source/studio/Dockerfile
 portable-v2/runtime/launcher.sh
 engines/Dockerfile
 engines/english/requirements.lock.txt
 engines/telugu/requirements.lock.txt
 model_manager/download.sh
 model_manager/download_models.py
 model_manager/check_integrity.sh
 model_manager/models.sha256
 installers/common/validate_hf.py
 installers/common/install_progress.py
 branding/icon-32.png
 branding/icon-256.png
 branding/icon.ico
 branding/logo.png
)
for f in "${FILES[@]}"; do
    test -f "$BASE/$f"
```

## QM_VOICE_STUDIO_BUNDLES/installers/common/v2/prepare_runtime.sh

Prepare or reuse engine and Studio images; verify model store and download missing resources.

Size: 4,288 bytes. SHA256: dc2552a6a5e323a3c0224c38e5200697c8086b80cad9d9d94753d1a0105c7718.

Source length: 78 lines.

Code landmarks (actual source lines; read in order):
L2: # Common runtime preparation for Linux/WSL on AMD64.
L4: BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
L5: CORE="$BASE/portable-v2"
L6: EDITION="${1:-mixed}"
L7: MODELS="${2:?Supply the model directory}"
L8: MODE="${3:---reuse-only}"
L16: MODELS="$(realpath -m "$MODELS")"
L44: STUDIO=qm-studio:portable-v2
L45: CONTEXT="$CORE/source/studio"
L46: FP="$(cd "$CONTEXT"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
L63: # Only automatically populate missing/empty language stores. Avoid silently repairing existing data.

Execution excerpt:

```text
#!/usr/bin/env bash
# Common runtime preparation for Linux/WSL on AMD64.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
EDITION="${1:-mixed}"
MODELS="${2:?Supply the model directory}"
MODE="${3:---reuse-only}"
fail(){ echo "[ERROR] $*" >&2; exit 1; }
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in --reuse-only|--install) ;; *) fail 'Use --reuse-only or --install';; esac
[[ "$(uname -m)" == x86_64 ]] || fail 'Current CUDA-enabled engine build is AMD64 only'
for cmd in docker sha256sum realpath flock; do command -v "$cmd" >/dev/null || fail "Missing $cmd"; done
docker info >/dev/null || fail 'Docker unavailable'
(cd "$BASE"; sha256sum -c SHA256SUMS)
MODELS="$(realpath -m "$MODELS")"
case "$MODELS" in *,*|*$'\n'*) fail 'Unsupported model path';; esac
if [[ "$MODE" == --install ]]; then
    mkdir -p "$MODELS"
else
    test -d "$MODELS" || fail 'Model directory missing'
fi
echo '===== PREPARE ENGINE IMAGES ====='
for lang in "${LANGS[@]}"; do
    case "$lang" in
        english) IMG=qm-chatterbox-turbo:bundle-v1; UV=0.13.17; PYVER=3.11.18; VENV=/opt/chatterbox;;
        telugu) IMG=qm-indicf5:bundle-v1; UV=0.13.15; PYVER=3.10.22; VENV=/opt/indicf5;;
    esac
    if docker image inspect "$IMG" >/dev/null 2>&1; then
        echo "[REUSE] $IMG"
    else
        [[ "$MODE" == --install ]] || fail "Missing $IMG"
        docker buildx build --platform linux/amd64 --load --progress=plain \
            --build-arg "UV_VERSION=$UV" --build-arg "PYTHON_VERSION=$PYVER" \
            --build-arg "VENV_PATH=$VENV" -f "$BASE/engines/Dockerfile" \
```

## QM_VOICE_STUDIO_BUNDLES/installers/common/validate_hf.py

Check Hugging Face token/model access using HTTP.

Size: 1,286 bytes. SHA256: d812e23b76295ff21c4544467a2568dd34adcbd03d2402f512e09fc44e362588.

Source length: 49 lines.

Imports: import sys; import urllib.request; import urllib.error; import re

Lines 14-22: check(url, method='GET'). Perform HTTP access check. Calls: urllib.request.Request, urllib.request.urlopen.

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/README.md

Project documentation or component README.

Size: 1,641 bytes. SHA256: 4900894595b96014af94fb3dc602ac7499d42b6a3f58de470662b283bc41e598.

Source length: 10 lines.

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/build_deb.sh

Assemble Linux Debian installer package.

Size: 2,396 bytes. SHA256: e28cd821f0ba69c51dd975e0c7e28605bc28ee41759390200365d022c2b5fd9b.

Source length: 50 lines.

Code landmarks (actual source lines; read in order):
L3: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L4: BASE=$(cd "${1:-$PWD}" && pwd -P)
L5: DIST="$BASE/dist/linux"; COMMON="$BASE/dist/common"; ARCH=qm-voice-studio-portable-v2-dev1.tar.gz
L7: STAGE=$(mktemp -d); trap 'rm -rf -- "$STAGE"' EXIT
L11: APP="$STAGE/pkg/opt/qm-voice-studio-v2"
L32: Section: sound
L43: PKG=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)
DIST="$BASE/dist/linux"; COMMON="$BASE/dist/common"; ARCH=qm-voice-studio-portable-v2-dev1.tar.gz
(cd "$COMMON"; sha256sum -c "$ARCH.sha256")
STAGE=$(mktemp -d); trap 'rm -rf -- "$STAGE"' EXIT
mkdir -p "$STAGE/payload" "$STAGE/pkg/DEBIAN" "$STAGE/pkg/opt" "$STAGE/pkg/usr/share/applications" "$STAGE/pkg/usr/bin" "$DIST"
tar -xzf "$COMMON/$ARCH" -C "$STAGE/payload"
(cd "$STAGE/payload/qm-voice-studio"; sha256sum -c SHA256SUMS)
APP="$STAGE/pkg/opt/qm-voice-studio-v2"
mv "$STAGE/payload/qm-voice-studio" "$APP"
for f in setup.sh run.sh open.sh; do install -D -m 755 "$KIT/$f" "$APP/installers/linux/$f"; done
for f in qm-voice-studio-v2.service qm-voice-studio-v2.desktop; do install -m 644 "$KIT/$f" "$APP/installers/linux/$f"; done
cat > "$STAGE/pkg/usr/bin/qm-voice-studio-v2-setup" <<'SH'
#!/bin/sh
exec /opt/qm-voice-studio-v2/installers/linux/setup.sh "$@"
SH
chmod 755 "$STAGE/pkg/usr/bin/qm-voice-studio-v2-setup"
cat > "$STAGE/pkg/usr/share/applications/qm-voice-studio-v2-setup.desktop" <<'DESKTOP'
[Desktop Entry]
Name=QM Voice Studio V2 Setup
Exec=qm-voice-studio-v2-setup
Icon=/opt/qm-voice-studio-v2/branding/icon-256.png
Type=Application
Terminal=false
Categories=AudioVideo;Audio;
DESKTOP
cat > "$STAGE/pkg/DEBIAN/control" <<'CONTROL'
Package: qm-voice-studio-v2-setup
Version: 0.2.0~beta2
Section: sound
Priority: optional
Architecture: amd64
Maintainer: Quantum Mind
```

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/open.sh

Open Linux Studio via desktop/service integration.

Size: 950 bytes. SHA256: 8df1e71a919bb434ffaf5178851d4aa963cbd6bb6265acc6a4e6559201b1c8e0.

Source length: 13 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
error(){ zenity --error --title='QM Voice Studio V2' --text="$1" || true; exit 1; }
[[ -f "$HOME/.config/qm-voice-studio-v2/settings" ]] || error 'Run QM Voice Studio V2 Setup first.'
systemctl --user start qm-voice-studio-v2.service || error 'Could not start Studio. See journalctl --user -u qm-voice-studio-v2.service.'
for ((i=0;i<180;i++)); do
    systemctl --user is-active --quiet qm-voice-studio-v2.service || error 'Studio stopped during startup. Check the service journal.'
    if [[ "$(docker inspect -f '{{index .Config.Labels "org.qm.runtime"}} {{.State.Running}}' qm-portable-v2-web 2>/dev/null || true)" == 'qm-portable-v2 true' ]] && curl --noproxy '*' -fsS --max-time 2 http://127.0.0.1:8770/api/health >/dev/null 2>&1; then
        exec xdg-open http://127.0.0.1:8770
    fi
    sleep 2
done
error 'Studio has not become ready. Inspect the service journal; no containers were forcibly stopped.'
```

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/qm-voice-studio-v2.desktop

Desktop application entry and launch metadata.

Size: 255 bytes. SHA256: d2f5561d49cfd49fdf40669e15bec855de17910afc0ccf49784f7c8c7a5247cf.

Source length: 9 lines.

```text
[Desktop Entry]
Name=QM Voice Studio V2
Comment=Local AI voice studio
Exec=/opt/qm-voice-studio-v2/installers/linux/open.sh
Icon=/opt/qm-voice-studio-v2/branding/icon-256.png
Terminal=false
Type=Application
Categories=AudioVideo;Audio;
StartupNotify=true
```

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/qm-voice-studio-v2.service

systemd user service configuration.

Size: 190 bytes. SHA256: b7e20f85e0633e7605b9d2f3e4b9a3414de4f1a7f830707214cdbf7a8a64ec97.

Source length: 8 lines.

```text
[Unit]
Description=QM Voice Studio V2 container launcher
[Service]
Type=simple
ExecStart=/opt/qm-voice-studio-v2/installers/linux/run.sh
Restart=no
KillSignal=SIGINT
TimeoutStopSec=infinity
```

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/run.sh

Read Linux settings and start portable launcher.

Size: 453 bytes. SHA256: 03972ce7c012db63da89da21815ec0da590797c21ea16fa56d33393d5e2bd4a1.

Source length: 10 lines.

Code landmarks (actual source lines; read in order):
L3: BASE=/opt/qm-voice-studio-v2
L4: CONF="$HOME/.config/qm-voice-studio-v2/settings"

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
BASE=/opt/qm-voice-studio-v2
CONF="$HOME/.config/qm-voice-studio-v2/settings"
[[ -f "$CONF" ]] || { echo 'Run QM Voice Studio V2 Setup first'; exit 1; }
mapfile -t settings < "$CONF"
[[ ${#settings[@]} == 3 ]] || exit 1
export QM_MODELS_ROOT="${settings[2]}"
export QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
exec bash "$BASE/portable-v2/runtime/launcher.sh" start "${settings[0]}" "${settings[1]}"
```

## QM_VOICE_STUDIO_BUNDLES/installers/linux/v2/setup.sh

Linux Zenity setup, prerequisite checks, model location selection, runtime preparation and desktop integration.

Size: 6,918 bytes. SHA256: 7a4e59948058dd9a3f6ffb67dfdf131237e361c2303b40882e5c0833241198bc.

Source length: 85 lines.

Code landmarks (actual source lines; read in order):
L4: BASE=/opt/qm-voice-studio-v2
L5: TITLE='QM Voice Studio V2 Setup'
L6: ICON="$BASE/branding/icon-256.png"
L7: STATE="$HOME/.config/qm-voice-studio-v2"
L8: WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
L9: LOGDIR="$HOME/QM_VOICE_STUDIO/portable-v2/logs"
L19: # Share the normal launch lock during installation, preventing a concurrent V2 launch.
L20: LOCKDIR="$HOME/.local/state/qm-voice-studio"; mkdir -p "$LOCKDIR"
L28: EDITION=$(z --list --radiolist --width=540 --height=300 --text='Choose the installed language edition.' --column='' --column=Edition --column=Description FALSE english 'English only' FALSE telugu 'Telugu only' TRUE mixed 'English 
L30: MODE=$(z --list --radiolist --width=560 --height=300 --text='Choose compute mode. Auto probes actual CUDA computation at startup.' --column='' --column=Mode --column=Description TRUE auto 'Recommended: GPU if compatible, otherwise
L32: DEFAULT="$HOME/QM_VOICE_STUDIO/portable-v2/models"
L34: MODELS=$(z --entry --width=620 --text='Model directory (existing verified store or new empty directory). Existing models will not be overwritten.' --entry-text="$DEFAULT") || exit 0
L36: MODELS=$(realpath -m -- "$MODELS")
L38: WORK=$(realpath -m -- "$WORK")
L40: LOG="$LOGDIR/install-$(date +%Y%m%d-%H%M%S)-$$.log"
L41: MODEFLAG=--reuse-only
L42: NEED_TOKEN=no
L55: TOKEN=''
L65: # Run once, no retry loop and no token persisted. The downloader may receive the token in its environment.
L67: PID=$!; unset TOKEN HF_TOKEN
L68: # Progress is deliberately indeterminate: neither Docker build nor download speed is guessed.
L72: TMP=$(mktemp "$STATE/settings.XXXXXX")
L77: DESKTOP=$(xdg-user-dir DESKTOP)
L83: # Release both locks before opening Studio. Do not leave locks with the browser.

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
umask 077
BASE=/opt/qm-voice-studio-v2
TITLE='QM Voice Studio V2 Setup'
ICON="$BASE/branding/icon-256.png"
STATE="$HOME/.config/qm-voice-studio-v2"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
LOGDIR="$HOME/QM_VOICE_STUDIO/portable-v2/logs"
z(){ zenity --title="$TITLE" --window-icon="$ICON" "$@"; }
fail(){ z --error --width=550 --text="$*" || true; exit 1; }
[[ $EUID != 0 ]] || fail 'Run Setup as your normal desktop user, not root.'
[[ $(uname -m) == x86_64 ]] || fail 'This beta supports AMD64 Linux only.'
for c in docker flock systemctl python3 sha256sum realpath curl xdg-open xdg-user-dir; do command -v "$c" >/dev/null || fail "Missing prerequisite: $c. Install a compatible Docker Engine and Linux desktop dependencies first."; done
docker info >/dev/null 2>&1 || fail 'Docker is unavailable to your user. Start Docker and configure authorized access, then reopen Setup.'
systemctl --user show-environment >/dev/null 2>&1 || fail 'A working systemd user session is required.'
mkdir -p "$STATE" "$LOGDIR"
exec 9>"$STATE/setup.lock"; flock -n 9 || fail 'Setup is already open.'
# Share the normal launch lock during installation, preventing a concurrent V2 launch.
LOCKDIR="$HOME/.local/state/qm-voice-studio"; mkdir -p "$LOCKDIR"
exec 8>"$LOCKDIR/portable-v2.lock"; flock -n 8 || fail 'Exit Portable V2 when idle before installing.'
for ed in english telugu mixed; do
    if systemctl --user is-active --quiet "qm-voice-studio-$ed.service"; then fail "Exit Linux Beta 1 ($ed) when idle first."; fi
done
for name in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
    if docker container inspect "$name" >/dev/null 2>&1; then fail "Previous runtime container exists: $name. Inspect it before installing."; fi
done
EDITION=$(z --list --radiolist --width=540 --height=300 --text='Choose the installed language edition.' --column='' --column=Edition --column=Description FALSE english 'English only' FALSE telugu 'Telugu only' TRUE mixed 'English and Telugu') || exit 0
case "$EDITION" in english|telugu|mixed) ;; *) exit 1;; esac
MODE=$(z --list --radiolist --width=560 --height=300 --text='Choose compute mode. Auto probes actual CUDA computation at startup.' --column='' --column=Mode --column=Description TRUE auto 'Recommended: GPU if compatible, otherwise CPU' FALSE cpu 'CPU only' FALSE cuda 'Require compatible NVIDIA GPU') || exit 0
case "$MODE" in auto|cpu|cuda) ;; *) exit 1;; esac
DEFAULT="$HOME/QM_VOICE_STUDIO/portable-v2/models"
if [[ -d "$HOME/QM_VOICE_STUDIO/mixed/models" ]]; then DEFAULT="$HOME/QM_VOICE_STUDIO/mixed/models"; fi
MODELS=$(z --entry --width=620 --text='Model directory (existing verified store or new empty directory). Existing models will not be overwritten.' --entry-text="$DEFAULT") || exit 0
[[ -n "$MODELS" && "$MODELS" == /* ]] || fail 'Enter a nonempty absolute directory path.'
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/Dockerfile.arm64-cpu

ARM64 CPU engine image recipe.

Size: 1,548 bytes. SHA256: 46587434329b697f005c3ffe96c6e2aa61e157f1afc94ed42a9540b26ce6653d.

Source length: 19 lines.

Code landmarks (actual source lines; read in order):
L1: # Experimental native Linux ARM64 variant. Same application, no CUDA packages.
L2: ARG UV_VERSION
L3: FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv_source
L4: FROM ubuntu:24.04
L5: ARG PYTHON_VERSION
L6: ARG VENV_PATH
L7: ENV DEBIAN_FRONTEND=noninteractive UV_PYTHON_INSTALL_DIR=/opt/uv-python UV_HTTP_TIMEOUT=300 UV_LINK_MODE=copy PYTHONUNBUFFERED=1
L8: RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git ffmpeg libsndfile1 build-essential && rm -rf /var/lib/apt/lists/*
L9: COPY --from=uv_source /uv /uvx /usr/local/bin/
L10: ENV VIRTUAL_ENV=${VENV_PATH}
L11: ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"
L12: RUN uv python install "${PYTHON_VERSION}" && uv venv --python "${PYTHON_VERSION}" "${VIRTUAL_ENV}"
L13: COPY requirements.lock.txt /tmp/requirements.lock.txt
L14: # Retain captured non-CUDA dependencies; fail on unresolved platform-specific requirements.
L15: RUN grep -viE '^(torch|torchaudio|triton)==|^nvidia[-_]|^pytorch[-_]triton' /tmp/requirements.lock.txt > /tmp/requirements-other.txt && uv pip install --python "${VIRTUAL_ENV}/bin/python" --no-deps --index-url https://pypi.org/sim
L16: RUN uv pip install --python "${VIRTUAL_ENV}/bin/python" --no-deps --index-url https://download.pytorch.org/whl/cpu torch==2.6.0+cpu torchaudio==2.6.0 && uv pip check --python "${VIRTUAL_ENV}/bin/python"
L17: RUN python -c 'import platform,torch,torchaudio; assert platform.machine()=="aarch64"; assert torch.version.cuda is None; assert torch.ones(4).sum().item()==4; print(torch.__version__,torchaudio.__version__)'
L18: WORKDIR /studio
L19: CMD ["bash"]

Execution excerpt:

```text
# Experimental native Linux ARM64 variant. Same application, no CUDA packages.
ARG UV_VERSION
FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv_source
FROM ubuntu:24.04
ARG PYTHON_VERSION
ARG VENV_PATH
ENV DEBIAN_FRONTEND=noninteractive UV_PYTHON_INSTALL_DIR=/opt/uv-python UV_HTTP_TIMEOUT=300 UV_LINK_MODE=copy PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git ffmpeg libsndfile1 build-essential && rm -rf /var/lib/apt/lists/*
COPY --from=uv_source /uv /uvx /usr/local/bin/
ENV VIRTUAL_ENV=${VENV_PATH}
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"
RUN uv python install "${PYTHON_VERSION}" && uv venv --python "${PYTHON_VERSION}" "${VIRTUAL_ENV}"
COPY requirements.lock.txt /tmp/requirements.lock.txt
# Retain captured non-CUDA dependencies; fail on unresolved platform-specific requirements.
RUN grep -viE '^(torch|torchaudio|triton)==|^nvidia[-_]|^pytorch[-_]triton' /tmp/requirements.lock.txt > /tmp/requirements-other.txt && uv pip install --python "${VIRTUAL_ENV}/bin/python" --no-deps --index-url https://pypi.org/simple -r /tmp/requirements-other.txt
RUN uv pip install --python "${VIRTUAL_ENV}/bin/python" --no-deps --index-url https://download.pytorch.org/whl/cpu torch==2.6.0+cpu torchaudio==2.6.0 && uv pip check --python "${VIRTUAL_ENV}/bin/python"
RUN python -c 'import platform,torch,torchaudio; assert platform.machine()=="aarch64"; assert torch.version.cuda is None; assert torch.ones(4).sum().item()==4; print(torch.__version__,torchaudio.__version__)'
WORKDIR /studio
CMD ["bash"]
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/Launch.command

macOS launcher entry point.

Size: 107 bytes. SHA256: d8dc878eccaaefd283e747e7ced8891d74b463a70f940ff9fbdbf3e064770f9b.

Source length: 2 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/bin/bash
exec /bin/bash "$HOME/Library/Application Support/QM Voice Studio V2/mac-run.sh" "${1:-start}"
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/README.md

Project documentation or component README.

Size: 3,625 bytes. SHA256: be5a3f6136494ae40fa6db985bd6d1baee660970ba6588761335a6cd0c33d545.

Source length: 15 lines.

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/Setup.command

macOS interactive setup entry point.

Size: 3,976 bytes. SHA256: 0459848d4a1a3f50d150c75f8235ac9d05f2a984307a4e9448615073f07b899f.

Source length: 73 lines.

Code landmarks (actual source lines; read in order):
L4: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L6: PARENT="$HOME/Library/Application Support/QM Voice Studio V2"
L7: APP="$PARENT/app"
L8: WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
L9: MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
L29: MODELS=$(realpath -m -- "${REQUESTED:-$MODELS}")
L30: WORK=$(realpath -m -- "$WORK")
L34: A=qm-voice-studio-portable-v2-dev1.tar.gz
L36: S=$(mktemp -d "$PARENT/stage.XXXXXX")

Execution excerpt:

```text
#!/bin/bash
set -euo pipefail
umask 077
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
source "$KIT/mac-env.sh"
PARENT="$HOME/Library/Application Support/QM Voice Studio V2"
APP="$PARENT/app"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
mkdir -p "$PARENT" "$HOME/.local/state/qm-voice-studio"
exec 9>"$HOME/.local/state/qm-voice-studio/portable-v2.lock"
flock -n 9 || qm_fail 'Exit Studio before setup.'
echo 'QM Voice Studio V2 — macOS development setup (CPU only)'
docker context ls
read -rp 'Local Docker context [current]: ' CONTEXT
CONTEXT=${CONTEXT:-$(docker context show)}
qm_context "$CONTEXT"
docker buildx version >/dev/null || qm_fail 'Docker Buildx is missing. See README.'
for n in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
  if docker container inspect "$n" >/dev/null 2>&1; then qm_fail "Existing runtime container $n. Inspect before retrying."; fi
done
read -rp 'Edition (english/telugu/mixed) [mixed]: ' EDITION
EDITION=${EDITION:-mixed}
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) qm_fail 'Invalid edition';; esac
if [[ $QM_MAC_ARCH == arm64 ]]; then
  echo 'ARM64 build is experimental; other pinned dependencies may require adaptation. No x86 emulation is used.'
fi
read -rp "Model path [$MODELS]: " REQUESTED
MODELS=$(realpath -m -- "${REQUESTED:-$MODELS}")
WORK=$(realpath -m -- "$WORK")
case "$MODELS" in "$HOME"/*) ;; *) qm_fail 'For this beta use a model path under your home directory';; esac
case "$MODELS$WORK$PARENT" in *,*|*$'\n'*) qm_fail 'Paths cannot contain commas or newlines';; esac
[[ "$WORK" != "$MODELS" && "$WORK/" != "$MODELS/"* && "$MODELS/" != "$WORK/"* ]] || qm_fail 'Model and workspace directories must be separate'
A=qm-voice-studio-portable-v2-dev1.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256"; sha256sum -c MAC-SHA256SUMS)
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/build_macos_bundle.sh

Build macOS distribution archive.

Size: 1,668 bytes. SHA256: 3be518844c72a676bfd42bb762547cae078d3d55d4046a1936e1c173609f9e1c.

Source length: 29 lines.

Code landmarks (actual source lines; read in order):
L2: # Assemble transfer-only archive on Ubuntu; no Docker operations or model downloads.
L4: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L5: BASE=$(cd "${1:-$PWD}" && pwd -P)
L6: A=qm-voice-studio-portable-v2-dev1.tar.gz
L7: COMMON="$BASE/dist/common"; DIST="$BASE/dist/macos"
L9: S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
L13: # Confirm the known common prep version that the Mac adapter is based on.
L15: P="$S/QM_Voice_Studio_V2_macOS_Dev"
L17: FILES=(Setup.command Launch.command mac-env.sh mac-run.sh prepare_runtime_mac.sh Dockerfile.arm64-cpu README.md)
L22: OUT=QM_Voice_Studio_V2_macOS_Dev.tar.gz

Execution excerpt:

```text
#!/usr/bin/env bash
# Assemble transfer-only archive on Ubuntu; no Docker operations or model downloads.
set -euo pipefail
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)
A=qm-voice-studio-portable-v2-dev1.tar.gz
COMMON="$BASE/dist/common"; DIST="$BASE/dist/macos"
(cd "$COMMON"; sha256sum -c "$A.sha256")
S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
mkdir -p "$S/check" "$S/QM_Voice_Studio_V2_macOS_Dev" "$DIST"
tar -xzf "$COMMON/$A" -C "$S/check"
(cd "$S/check/qm-voice-studio"; sha256sum -c SHA256SUMS)
# Confirm the known common prep version that the Mac adapter is based on.
printf '%s  %s\n' dc2552a6a5e323a3c0224c38e5200697c8086b80cad9d9d94753d1a0105c7718 "$S/check/qm-voice-studio/installers/common/prepare_runtime.sh" | sha256sum -c -
P="$S/QM_Voice_Studio_V2_macOS_Dev"
cp -- "$COMMON/$A" "$COMMON/$A.sha256" "$P/"
FILES=(Setup.command Launch.command mac-env.sh mac-run.sh prepare_runtime_mac.sh Dockerfile.arm64-cpu README.md)
for f in "${FILES[@]}"; do
  case "$f" in *.sh|*.command) bash -n "$KIT/$f"; install -m 755 "$KIT/$f" "$P/$f";; *) install -m 644 "$KIT/$f" "$P/$f";; esac
done
(cd "$P"; sha256sum "${FILES[@]}" > MAC-SHA256SUMS; sha256sum -c MAC-SHA256SUMS)
OUT=QM_Voice_Studio_V2_macOS_Dev.tar.gz
tar -czf "$S/$OUT" -C "$S" QM_Voice_Studio_V2_macOS_Dev
mkdir "$S/verify"; tar -xzf "$S/$OUT" -C "$S/verify"
(cd "$S/verify/QM_Voice_Studio_V2_macOS_Dev"; sha256sum -c MAC-SHA256SUMS; sha256sum -c "$A.sha256")
mv -f "$S/$OUT" "$DIST/$OUT"
(cd "$DIST"; sha256sum "$OUT" > "$OUT.sha256"; sha256sum -c "$OUT.sha256")
ls -lh "$DIST/$OUT"*
echo 'MACOS DEVELOPMENT BUNDLE: BUILT (native Mac acceptance pending)'
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/mac-env.sh

Configure macOS runtime environment.

Size: 1,872 bytes. SHA256: c48ac75341ae3115a52a98ef8cfbc82ec629b61c03eb1cdfa9028fad5acd5c7a.

Source length: 29 lines.

Code landmarks (actual source lines; read in order):
L2: # Source only; locate native Mac tools and validate the selected local Linux daemon.
L7: GNUBIN="$(brew --prefix coreutils)/libexec/gnubin"

Execution excerpt:

```text
#!/usr/bin/env bash
# Source only; locate native Mac tools and validate the selected local Linux daemon.
qm_fail(){ printf '[ERROR] %s\n' "$*" >&2; exit 1; }
[[ $(uname -s) == Darwin && $EUID != 0 ]] || qm_fail 'Run as a normal macOS user.'
export PATH="$HOME/.docker/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
command -v brew >/dev/null || qm_fail 'Homebrew is required for the development adapter; see README.'
GNUBIN="$(brew --prefix coreutils)/libexec/gnubin"
export PATH="$GNUBIN:$PATH"
for c in docker sha256sum realpath flock tar curl; do command -v "$c" >/dev/null || qm_fail "Missing $c. See README."; done
[[ -x "$GNUBIN/sha256sum" && -x "$GNUBIN/realpath" ]] || qm_fail 'Install Homebrew coreutils.'
if [[ $(/usr/sbin/sysctl -n hw.optional.arm64 2>/dev/null || true) == 1 ]]; then
  QM_MAC_ARCH=arm64
  [[ $(uname -m) == arm64 ]] || qm_fail 'Use a native ARM64 terminal, not a translated shell.'
else
  [[ $(uname -m) == x86_64 ]] || qm_fail 'Unsupported Mac processor.'
  QM_MAC_ARCH=amd64
fi
export QM_MAC_ARCH DOCKER_DEFAULT_PLATFORM="linux/$QM_MAC_ARCH"
unset BUILDX_BUILDER
qm_context(){
  unset DOCKER_HOST DOCKER_TLS_VERIFY DOCKER_CERT_PATH
  export DOCKER_CONTEXT="$1"
  local endpoint actual
  endpoint=$(docker context inspect "$DOCKER_CONTEXT" --format '{{.Endpoints.docker.Host}}') || qm_fail 'Docker context unavailable'
  case "$endpoint" in unix:///*) ;; *) qm_fail 'Select a local Unix-socket Docker context, not a remote server';; esac
  [[ -S ${endpoint#unix://} ]] || qm_fail 'Start your selected local Docker runtime first.'
  actual=$(docker info --format '{{.OSType}}/{{.Architecture}}') || qm_fail 'Docker daemon unavailable'
  case "$QM_MAC_ARCH:$actual" in amd64:linux/x86_64|amd64:linux/amd64|arm64:linux/aarch64|arm64:linux/arm64) ;; *) qm_fail "Expected native Linux daemon, received $actual";; esac
}
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/mac-run.sh

Read macOS settings and invoke portable runtime.

Size: 751 bytes. SHA256: 170fb5eb92393a154e2fdfd6546ad1baa1a09ee835023ec91bb23d70919468a5.

Source length: 14 lines.

Code landmarks (actual source lines; read in order):
L3: PARENT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L9: RUN="$PARENT/app/portable-v2/runtime/launcher.sh"

Execution excerpt:

```text
#!/bin/bash
set -euo pipefail
PARENT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
source "$PARENT/mac-env.sh"
{ IFS= read -r EDITION; IFS= read -r MODELS; IFS= read -r CONTEXT; IFS= read -r INSTALLED_ARCH; } < "$PARENT/settings"
[[ $QM_MAC_ARCH == "$INSTALLED_ARCH" ]] || qm_fail 'Installed architecture differs from native host.'
qm_context "$CONTEXT"
export QM_MODELS_ROOT="$MODELS" QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
RUN="$PARENT/app/portable-v2/runtime/launcher.sh"
case "${1:-start}" in
  start) echo 'Open http://127.0.0.1:8770 when STUDIO READY appears. Use Exit Studio when idle.'; exec bash "$RUN" start "$EDITION" cpu;;
  stop|status) exec bash "$RUN" "$1";;
  *) qm_fail 'Use start, stop or status';;
esac
```

## QM_VOICE_STUDIO_BUNDLES/installers/macos/v2/prepare_runtime_mac.sh

Prepare macOS-compatible engine and Studio images and model store.

Size: 4,914 bytes. SHA256: fc1c4efa182d6b81ce0e2b50e4e1bd83ee861c2c0b49f431f3f82c679ceaea83.

Source length: 89 lines.

Code landmarks (actual source lines; read in order):
L2: # macOS adapter: preserve the common source and select a native Linux image architecture.
L4: BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
L5: CORE="$BASE/portable-v2"
L6: EDITION="${1:-mixed}"
L7: MODELS="${2:?Supply the model directory}"
L8: MODE="${3:---reuse-only}"
L13: ARCH="${QM_MAC_ARCH:?Run the macOS setup adapter first}"
L27: MODELS="$(realpath -m "$MODELS")"
L55: STUDIO=qm-studio:portable-v2
L56: CONTEXT="$CORE/source/studio"
L57: FP="$(cd "$CONTEXT"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
L74: # Only automatically populate missing/empty language stores. Avoid silently repairing existing data.

Execution excerpt:

```text
#!/usr/bin/env bash
# macOS adapter: preserve the common source and select a native Linux image architecture.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
EDITION="${1:-mixed}"
MODELS="${2:?Supply the model directory}"
MODE="${3:---reuse-only}"
fail(){ echo "[ERROR] $*" >&2; exit 1; }
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in --reuse-only|--install) ;; *) fail 'Use --reuse-only or --install';; esac
[[ "$(uname -s)" == Darwin ]] || fail 'Run on macOS only'
ARCH="${QM_MAC_ARCH:?Run the macOS setup adapter first}"
case "$ARCH" in amd64|arm64) ;; *) fail 'Unsupported architecture';; esac
export DOCKER_DEFAULT_PLATFORM="linux/$ARCH"
if [[ "$ARCH" == arm64 ]]; then
    ENGINE_DOCKERFILE="$BASE/installers/macos/Dockerfile.arm64-cpu"
    TORCH_VER=2.6.0+cpu; AUDIO_VER=2.6.0
else
    ENGINE_DOCKERFILE="$BASE/engines/Dockerfile"
    TORCH_VER=2.6.0+cu124; AUDIO_VER=2.6.0+cu124
fi
for cmd in docker sha256sum realpath flock; do command -v "$cmd" >/dev/null || fail "Missing $cmd"; done
docker info >/dev/null || fail 'Docker unavailable'
[[ $(docker info --format '{{.OSType}}') == linux ]] || fail 'Linux Docker runtime required'
(cd "$BASE"; sha256sum -c SHA256SUMS)
MODELS="$(realpath -m "$MODELS")"
case "$MODELS" in *,*|*$'\n'*) fail 'Unsupported model path';; esac
if [[ "$MODE" == --install ]]; then
    mkdir -p "$MODELS"
else
    test -d "$MODELS" || fail 'Model directory missing'
fi
echo '===== PREPARE ENGINE IMAGES ====='
for lang in "${LANGS[@]}"; do
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/README.md

Project documentation or component README.

Size: 783 bytes. SHA256: d89cf6f14a8daf1685a6b965fe58f414f53dec18224cb8247e4db9b6a0319794.

Source length: 1 lines.

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/bootstrap.sh

Prepare Docker inside Ubuntu and grant selected user Docker access.

Size: 725 bytes. SHA256: 885984db255c9f1cfa79057161b548e898c631f0b490f87e63e32649883c43f0.

Source length: 17 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
u=${1:?}
[[ $EUID == 0 && $u != root && $(uname -m) == x86_64 ]]
id "$u" >/dev/null
export DEBIAN_FRONTEND=noninteractive
if ! command -v docker >/dev/null; then
 apt-get update
 apt-get install -y docker.io docker-buildx curl ca-certificates python3
elif ! docker buildx version >/dev/null 2>&1; then
 apt-get update
 if dpkg-query -W -f='${Status}' docker-ce-cli 2>/dev/null | grep -q 'install ok installed'; then apt-get install -y docker-buildx-plugin; else apt-get install -y docker-buildx; fi
fi
if [[ $(ps -p 1 -o comm=) == systemd ]]; then systemctl enable --now docker; else service docker start; fi
getent group docker >/dev/null
usermod -aG docker "$u"
docker info >/dev/null
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/build_setup.sh

Assemble Windows executable from verified common payload and platform scripts.

Size: 1,684 bytes. SHA256: 7555dccdc767d1f9f3854fe1507c16e9f6f0160c3d2e0f1b78fad94d769f7254.

Source length: 31 lines.

Code landmarks (actual source lines; read in order):
L3: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L4: BASE=$(cd "${1:-$PWD}" && pwd -P)
L5: A=qm-voice-studio-portable-v2-dev1.tar.gz
L6: D=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
L7: COMMON="$BASE/dist/common"; LINUX="$BASE/dist/linux"; DIST="$BASE/dist/windows"
L10: # Freeze the tested Linux beta and the exact common payload without overwriting older archives.
L11: REL="$BASE/releases/linux/0.2.0-beta2"; mkdir -p "$REL" "$DIST"
L18: S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
L26: EXE=QM_Voice_Studio_V2_Windows_Dev2_Setup.exe

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)
A=qm-voice-studio-portable-v2-dev1.tar.gz
D=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
COMMON="$BASE/dist/common"; LINUX="$BASE/dist/linux"; DIST="$BASE/dist/windows"
(cd "$COMMON"; sha256sum -c "$A.sha256")
(cd "$LINUX"; sha256sum -c "$D.sha256")
# Freeze the tested Linux beta and the exact common payload without overwriting older archives.
REL="$BASE/releases/linux/0.2.0-beta2"; mkdir -p "$REL" "$DIST"
for f in "$COMMON/$A" "$COMMON/$A.sha256" "$LINUX/$D" "$LINUX/$D.sha256"; do
    dest="$REL/${f##*/}"
    if [[ -e "$dest" ]]; then cmp "$f" "$dest"; else cp -- "$f" "$dest"; fi
done
(cd "$REL"; sha256sum -c "$A.sha256"; sha256sum -c "$D.sha256")
command -v makensis >/dev/null || { echo 'Install NSIS: sudo apt install --no-install-recommends nsis'; exit 1; }
S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
mkdir "$S/check"; tar -xzf "$COMMON/$A" -C "$S/check"
(cd "$S/check/qm-voice-studio"; sha256sum -c SHA256SUMS)
cp "$S/check/qm-voice-studio/branding/icon.ico" "$S/icon.ico"
cp "$COMMON/$A" "$COMMON/$A.sha256" "$S/"
for f in setup.nsi bootstrap.sh setup.ps1 launch.ps1 launch.vbs install-runtime.sh windows-run.sh README.md; do cp "$KIT/$f" "$S/"; done
bash -n "$S/bootstrap.sh"; bash -n "$S/install-runtime.sh"; bash -n "$S/windows-run.sh"
(cd "$S"; makensis -V3 setup.nsi)
EXE=QM_Voice_Studio_V2_Windows_Dev2_Setup.exe
mv "$S/$EXE" "$DIST/$EXE"
(cd "$DIST"; sha256sum "$EXE" > "$EXE.sha256"; sha256sum -c "$EXE.sha256")
ls -lh "$DIST/$EXE"*
echo 'WINDOWS DEVELOPMENT SETUP: BUILT (Windows acceptance pending)'
docker system df; df -h /
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/install-runtime.sh

WSL application installation and upgrade; Dev3 stages payload and restores previous files on controlled failure.

Size: 2,778 bytes. SHA256: 469d88e039f712cbe554a82a32bafb547fb851de913656f1523a15eaefa7c83b.

Source length: 49 lines.

Code landmarks (actual source lines; read in order):
L4: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L11: PARENT="$HOME/.local/share/qm-voice-studio-v2"
L12: APP="$PARENT/app"; CONFIG="$PARENT/settings"
L13: MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
L14: WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
L21: A=qm-voice-studio-portable-v2-dev1.tar.gz
L23: S=$(mktemp -d "$PARENT/stage.XXXXXX"); trap 'rm -rf -- "$S"; unset HF_TOKEN' EXIT

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
umask 077
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
EDITION=${1:?edition required}; COMPUTE=${2:?compute mode required}
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) exit 2;; esac
case "$COMPUTE" in auto|cpu|cuda) ;; *) exit 2;; esac
[[ $(uname -m) == x86_64 && $EUID != 0 ]] || { echo 'Run as a normal AMD64 WSL user.'; exit 1; }
for c in docker sha256sum flock tar python3; do command -v "$c" >/dev/null || { echo "Missing prerequisite: $c"; exit 1; }; done
docker info >/dev/null || { echo 'Docker daemon/user access unavailable. See README.md.'; exit 1; }
PARENT="$HOME/.local/share/qm-voice-studio-v2"
APP="$PARENT/app"; CONFIG="$PARENT/settings"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
mkdir -p "$PARENT" "$HOME/.local/state/qm-voice-studio"
exec 9>"$HOME/.local/state/qm-voice-studio/portable-v2.lock"
flock -n 9 || { echo 'Exit Studio before setup.'; exit 1; }
for n in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
    if docker container inspect "$n" >/dev/null 2>&1; then echo "Existing container $n; inspect before retrying."; exit 1; fi
done
A=qm-voice-studio-portable-v2-dev1.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256")
S=$(mktemp -d "$PARENT/stage.XXXXXX"); trap 'rm -rf -- "$S"; unset HF_TOKEN' EXIT
tar -xzf "$KIT/$A" -C "$S"
(cd "$S/qm-voice-studio"; sha256sum -c SHA256SUMS)
if [[ -e "$APP" ]]; then
    cmp "$APP/SHA256SUMS" "$S/qm-voice-studio/SHA256SUMS" || { echo 'Different existing application version; upgrade is not implemented.'; exit 1; }
    (cd "$APP"; sha256sum -c SHA256SUMS)
else
    mv "$S/qm-voice-studio" "$APP"
fi
for lang in "${LANGS[@]}"; do
    if bash "$APP/model_manager/check_integrity.sh" "$lang" "$MODELS"; then continue; fi
    if [[ -d "$MODELS/$lang" && -n $(find "$MODELS/$lang" -mindepth 1 -print -quit) ]]; then echo "Incomplete existing $lang models; not overwritten."; exit 1; fi
    if [[ $lang == telugu ]]; then
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/launch.ps1

Windows launcher: mutex, Docker readiness, runtime process, health polling and browser opening.

Size: 2,395 bytes. SHA256: 17b0658d46d5b4aed6bbdd74b55386f459dd659a454b78a703f6b0acfe6e8a5a.

Source length: 33 lines.

Code landmarks (actual source lines; read in order):
L3: function Alert([string]$Text) { [void][Windows.Forms.MessageBox]::Show($Text,'QM Voice Studio V2') }

Execution excerpt:

```text
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Alert([string]$Text) { [void][Windows.Forms.MessageBox]::Show($Text,'QM Voice Studio V2') }
$mutex = New-Object System.Threading.Mutex($false,'Local\QMVoiceStudioV2Launcher')
$locked = $false
try {
    try { $locked = $mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $locked = $true }
    if (!$locked) { Alert 'Studio is already starting or running. Open http://127.0.0.1:8770 when ready.'; return }
    $url = 'http://127.0.0.1:8770'
    $client = New-Object Net.Sockets.TcpClient
    try { $client.Connect('127.0.0.1',8770); $occupied = $true } catch { $occupied = $false } finally { $client.Dispose() }
    if ($occupied) { throw 'Port 8770 is already in use. Close the other service before launching.' }
    $wsl = "$env:WINDIR\System32\wsl.exe"
    if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") { $wsl = "$env:WINDIR\Sysnative\wsl.exe" }
    & $wsl -d Ubuntu-24.04 -u root --exec bash -c 'if ! docker info >/dev/null 2>&1; then if test "$(ps -p 1 -o comm=)" = systemd; then systemctl start docker; else service docker start; fi; fi'
    if ($LASTEXITCODE -ne 0) { throw 'Docker startup failed.' }
    $log = Join-Path $PSScriptRoot 'runtime.log'
    $errLog = Join-Path $PSScriptRoot 'runtime-error.log'
    $p = Start-Process -FilePath $wsl -ArgumentList '-d Ubuntu-24.04 --cd ~ --exec bash .local/share/qm-voice-studio-v2/windows-run.sh' -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError $errLog -PassThru
    $ready = $false
    for ($i=0; $i -lt 180; $i++) {
        $p.Refresh()
        if ($p.HasExited) { throw "Studio exited. See $log and $errLog" }
        try {
            $h = Invoke-RestMethod -Uri "$url/api/health" -TimeoutSec 2 -ErrorAction Stop
            if ($h.status -eq 'ready' -and (Select-String -Path $log -SimpleMatch 'STUDIO READY:' -Quiet)) { $ready = $true; break }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if ($ready) { Start-Process $url } else { Alert "Startup is taking longer than expected. Review $log and $errLog. No containers were forcibly stopped. Use Exit Studio when ready." }
    $p.WaitForExit()
    if ($p.ExitCode -ne 0) { Alert "Studio exited with code $($p.ExitCode). See $log and $errLog" }
} catch { Alert ([string]$_) } finally { if ($locked) { $mutex.ReleaseMutex() }; $mutex.Dispose() }
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/launch.vbs

Windows script-host bridge to PowerShell launcher.

Size: 314 bytes. SHA256: 928bf0727ed881cdd6ab20517cfd2936fe5a6c0a456e974a48aeb15f79762c13.

Source length: 5 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
Set fs = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
base = fs.GetParentFolderName(WScript.ScriptFullName)
command = "powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -WindowStyle Hidden -File " & Chr(34) & base & "\launch.ps1" & Chr(34)
shell.Run command, 0, False
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/setup.nsi

NSIS graphical setup: edition/compute selection, package extraction and PowerShell execution.

Size: 2,715 bytes. SHA256: 43c9f2aa1abb180f6ba71a6de24385dc78efcba9ba35d4749939a2195e744100.

Source length: 75 lines.

Code landmarks (actual source lines; read in order):
L19: Function OptionsCreate
L45: Function OptionsLeave
L49: Section
L75: SectionEnd

Execution excerpt:

```text
Unicode True
!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
Name "QM Voice Studio V2 - Windows development beta"
OutFile "QM_Voice_Studio_V2_Windows_Dev2_Setup.exe"
InstallDir "$LOCALAPPDATA\QMVoiceStudioV2"
RequestExecutionLevel user
Icon "icon.ico"
ShowInstDetails show
Var EditionBox
Var ComputeBox
Var Edition
Var Compute
!insertmacro MUI_PAGE_WELCOME
Page custom OptionsCreate OptionsLeave
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function OptionsCreate
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  ${NSD_CreateLabel} 0 0 100% 23u "Setup prepares Ubuntu WSL2 and Docker automatically. Internet and administrator approval may be required."
  Pop $0
  ${NSD_CreateLabel} 0 30u 100% 12u "Language edition"
  Pop $0
  ${NSD_CreateDropList} 0 44u 100% 60u ""
  Pop $EditionBox
  ${NSD_CB_AddString} $EditionBox "english"
  ${NSD_CB_AddString} $EditionBox "telugu"
  ${NSD_CB_AddString} $EditionBox "mixed"
  ${NSD_CB_SelectString} $EditionBox "mixed"
  ${NSD_CreateLabel} 0 70u 100% 12u "Compute mode (auto recommended)"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/setup.ps1

Windows prerequisite orchestration, WSL setup, token dialog, runtime invocation and shortcut publication.

Size: 5,662 bytes. SHA256: 7d3f90fb301f0389664f268c010b87442106779afd7c5c5a9af3339362e89148.

Source length: 65 lines.

Code landmarks (actual source lines; read in order):
L4: function Ask($message) { return [Windows.Forms.MessageBox]::Show($message,'QM Voice Studio',[Windows.Forms.MessageBoxButtons]::YesNo) -eq 'Yes' }
L5: function Notice($message) { [void][Windows.Forms.MessageBox]::Show($message,'QM Voice Studio') }
L6: function Clean($value) { return (($value | Out-String).Replace([string][char]0,'')).Trim() }
L7: function Check($stage) { if ($LASTEXITCODE -ne 0) { throw "$stage failed (exit $LASTEXITCODE)." } }
L8: function TokenDialog {

Execution excerpt:

```text
param([ValidateSet('english','telugu','mixed')][string]$Edition='mixed', [ValidateSet('auto','cpu','cuda')][string]$Compute='auto')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Ask($message) { return [Windows.Forms.MessageBox]::Show($message,'QM Voice Studio',[Windows.Forms.MessageBoxButtons]::YesNo) -eq 'Yes' }
function Notice($message) { [void][Windows.Forms.MessageBox]::Show($message,'QM Voice Studio') }
function Clean($value) { return (($value | Out-String).Replace([string][char]0,'')).Trim() }
function Check($stage) { if ($LASTEXITCODE -ne 0) { throw "$stage failed (exit $LASTEXITCODE)." } }
function TokenDialog {
 $f=New-Object Windows.Forms.Form; $f.Text='Telugu model access'; $f.Width=490; $f.Height=210; $f.StartPosition='CenterScreen'
 $l=New-Object Windows.Forms.Label; $l.Text='Request access to ai4bharat/IndicF5, then enter your Hugging Face read token.'; $l.SetBounds(15,15,440,40); $f.Controls.Add($l)
 $t=New-Object Windows.Forms.TextBox; $t.UseSystemPasswordChar=$true; $t.SetBounds(15,60,440,25); $f.Controls.Add($t)
 $b=New-Object Windows.Forms.Button; $b.Text='Continue'; $b.SetBounds(350,100,105,30); $b.DialogResult='OK'; $f.Controls.Add($b); $f.AcceptButton=$b
 $link=New-Object Windows.Forms.LinkLabel; $link.Text='Request model access'; $link.SetBounds(15,105,200,25); $link.add_LinkClicked({Start-Process 'https://huggingface.co/ai4bharat/IndicF5'}); $f.Controls.Add($link)
 try { if ($f.ShowDialog() -ne 'OK' -or $t.Text -notmatch '^hf_[A-Za-z0-9]+$') { throw 'A valid Hugging Face read token is required.' }; return $t.Text } finally { $f.Dispose() }
}
$log=Join-Path $PSScriptRoot 'setup.log'
$transcribing=$false
try {
 Start-Transcript -Path $log -Append | Out-Null; $transcribing=$true
 $arch=if ($env:PROCESSOR_ARCHITEW6432) {$env:PROCESSOR_ARCHITEW6432} else {$env:PROCESSOR_ARCHITECTURE}
 if ($arch -ne 'AMD64') { throw 'AMD64 Windows required.' }
 $os=Get-CimInstance Win32_OperatingSystem
 if ([int]$os.BuildNumber -lt 22000) { throw 'Windows 11 required for this beta.' }
 $ram=(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory
 if ($ram -lt 15GB) { throw 'This beta requires a 16 GB class computer.' }
 $drive=Get-PSDrive -Name ([IO.Path]::GetPathRoot($env:LOCALAPPDATA).Substring(0,1))
 $need=if ($Edition -eq 'mixed') {60GB} else {35GB}
 if ($drive.Free -lt $need -and !(Ask 'Free space is below the fresh-install budget. Continue only if reusing existing resources?')) { throw 'Insufficient installation storage.' }
 $wsl="$env:WINDIR\System32\wsl.exe"; if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") {$wsl="$env:WINDIR\Sysnative\wsl.exe"}
 if (!(Ask 'Setup will prepare Ubuntu and Docker, grant the Linux user Docker administrative access, and download missing resources. Continue?')) { throw 'Setup cancelled.' }
 $list=''; if (Test-Path $wsl) { $list=Clean (& $wsl --list --verbose) }
 if ($list -notmatch '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+2\s*$') {
   if ($list -match '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+1\s*$') { & $wsl --set-version Ubuntu-24.04 2; Check 'WSL2 conversion' }
   else {
     $p=Start-Process -FilePath $wsl -ArgumentList '--install --no-distribution' -Verb RunAs -Wait -PassThru
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/dev2/windows-run.sh

Read installed settings and delegate to portable launcher.

Size: 358 bytes. SHA256: d9695410b2eca9344005737e970e1c39a94c31385c0806c53125c515e87dd47c.

Source length: 8 lines.

Code landmarks (actual source lines; read in order):
L3: BASE="$HOME/.local/share/qm-voice-studio-v2"

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/.local/share/qm-voice-studio-v2"
mapfile -t settings < "$BASE/settings"
[[ ${#settings[@]} == 3 ]] || exit 1
export QM_MODELS_ROOT="${settings[2]}"
export QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
exec bash "$BASE/app/portable-v2/runtime/launcher.sh" start "${settings[0]}" "${settings[1]}"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/README.md

Project documentation or component README.

Size: 2,911 bytes. SHA256: 4fc98e1b5d56ad763cd5d944033dc4beba506192593216cbcab9267c7170213b.

Source length: 11 lines.

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/build_setup.sh

Assemble Windows executable from verified common payload and platform scripts.

Size: 1,643 bytes. SHA256: 98a29f4ef84122d9943f603c34c84e2823fcf3e872279b8e798c3017e090a002.

Source length: 31 lines.

Code landmarks (actual source lines; read in order):
L3: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L4: BASE=$(cd "${1:-$PWD}" && pwd -P)
L5: A=qm-voice-studio-portable-v2-dev1.tar.gz
L6: D=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
L7: COMMON="$BASE/dist/common"; LINUX="$BASE/dist/linux"; DIST="$BASE/dist/windows"
L10: # Freeze the tested Linux beta and the exact common payload without overwriting older archives.
L11: REL="$BASE/releases/linux/0.2.0-beta2"; mkdir -p "$REL" "$DIST"
L18: S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
L26: EXE=QM_Voice_Studio_V2_Windows_Dev_Setup.exe

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)
A=qm-voice-studio-portable-v2-dev1.tar.gz
D=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
COMMON="$BASE/dist/common"; LINUX="$BASE/dist/linux"; DIST="$BASE/dist/windows"
(cd "$COMMON"; sha256sum -c "$A.sha256")
(cd "$LINUX"; sha256sum -c "$D.sha256")
# Freeze the tested Linux beta and the exact common payload without overwriting older archives.
REL="$BASE/releases/linux/0.2.0-beta2"; mkdir -p "$REL" "$DIST"
for f in "$COMMON/$A" "$COMMON/$A.sha256" "$LINUX/$D" "$LINUX/$D.sha256"; do
    dest="$REL/${f##*/}"
    if [[ -e "$dest" ]]; then cmp "$f" "$dest"; else cp -- "$f" "$dest"; fi
done
(cd "$REL"; sha256sum -c "$A.sha256"; sha256sum -c "$D.sha256")
command -v makensis >/dev/null || { echo 'Install NSIS: sudo apt install --no-install-recommends nsis'; exit 1; }
S=$(mktemp -d); trap 'rm -rf -- "$S"' EXIT
mkdir "$S/check"; tar -xzf "$COMMON/$A" -C "$S/check"
(cd "$S/check/qm-voice-studio"; sha256sum -c SHA256SUMS)
cp "$S/check/qm-voice-studio/branding/icon.ico" "$S/icon.ico"
cp "$COMMON/$A" "$COMMON/$A.sha256" "$S/"
for f in setup.nsi setup.ps1 launch.ps1 launch.vbs install-runtime.sh windows-run.sh README.md; do cp "$KIT/$f" "$S/"; done
bash -n "$S/install-runtime.sh"; bash -n "$S/windows-run.sh"
(cd "$S"; makensis -V3 setup.nsi)
EXE=QM_Voice_Studio_V2_Windows_Dev_Setup.exe
mv "$S/$EXE" "$DIST/$EXE"
(cd "$DIST"; sha256sum "$EXE" > "$EXE.sha256"; sha256sum -c "$EXE.sha256")
ls -lh "$DIST/$EXE"*
echo 'WINDOWS DEVELOPMENT SETUP: BUILT (Windows acceptance pending)'
docker system df; df -h /
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/README.md

Project documentation or component README.

Size: 988 bytes. SHA256: f6f0773eafeee8149f7105ef8e622e6f9062d3e2fa4d410c6aa567d427b53255.

Source length: 1 lines.

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/bootstrap.sh

Prepare Docker inside Ubuntu and grant selected user Docker access.

Size: 725 bytes. SHA256: 885984db255c9f1cfa79057161b548e898c631f0b490f87e63e32649883c43f0.

Source length: 17 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
u=${1:?}
[[ $EUID == 0 && $u != root && $(uname -m) == x86_64 ]]
id "$u" >/dev/null
export DEBIAN_FRONTEND=noninteractive
if ! command -v docker >/dev/null; then
 apt-get update
 apt-get install -y docker.io docker-buildx curl ca-certificates python3
elif ! docker buildx version >/dev/null 2>&1; then
 apt-get update
 if dpkg-query -W -f='${Status}' docker-ce-cli 2>/dev/null | grep -q 'install ok installed'; then apt-get install -y docker-buildx-plugin; else apt-get install -y docker-buildx; fi
fi
if [[ $(ps -p 1 -o comm=) == systemd ]]; then systemctl enable --now docker; else service docker start; fi
getent group docker >/dev/null
usermod -aG docker "$u"
docker info >/dev/null
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/build_setup.sh

Assemble Windows executable from verified common payload and platform scripts.

Size: 2,934 bytes. SHA256: ad4620cd0ccd89bd978315e1c37ff04e86c48eaf12da6eb94324a657f5b8837d.

Source length: 144 lines.

Code landmarks (actual source lines; read in order):
L4: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L5: BASE=$(cd "${1:-$PWD}" && pwd -P)
L7: OLD=qm-voice-studio-portable-v2-dev1.tar.gz
L8: A=qm-voice-studio-portable-v2-dev3.tar.gz
L9: EXE=QM_Voice_Studio_V2_Windows_Dev3_Setup.exe
L11: COMMON="$BASE/dist/common"
L12: DIST="$BASE/dist/windows"
L19: S=$(mktemp -d)
L30: APP="$S/payload/qm-voice-studio"
L76: P="$S/package"

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail

KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
BASE=$(cd "${1:-$PWD}" && pwd -P)

OLD=qm-voice-studio-portable-v2-dev1.tar.gz
A=qm-voice-studio-portable-v2-dev3.tar.gz
EXE=QM_Voice_Studio_V2_Windows_Dev3_Setup.exe

COMMON="$BASE/dist/common"
DIST="$BASE/dist/windows"

mkdir -p "$COMMON" "$DIST"

command -v makensis >/dev/null
command -v python3 >/dev/null

S=$(mktemp -d)
trap 'rm -rf -- "$S"' EXIT

echo '===== VERIFY DEV1 BASELINE ====='

(cd "$COMMON"; sha256sum -c "$OLD.sha256")

mkdir "$S/payload" "$S/package"

tar -xzf "$COMMON/$OLD" -C "$S/payload"

APP="$S/payload/qm-voice-studio"

(cd "$APP"; sha256sum -c SHA256SUMS)

echo '===== INTEGRATE DEV3 SOURCE ====='

```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/check-telugu.sh

Verify installed Telugu model files.

Size: 271 bytes. SHA256: a3db35cc6378785ea5a67c5b131a2b23c6acd2cbb1d0e0e295d4802bb3d599a2.

Source length: 10 lines.

Code landmarks (actual source lines; read in order):
L4: APP="$HOME/.local/share/qm-voice-studio-v2/app"
L5: MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail

APP="$HOME/.local/share/qm-voice-studio-v2/app"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"

[[ -f "$APP/model_manager/check_integrity.sh" ]] || exit 1

exec bash "$APP/model_manager/check_integrity.sh" \
    telugu "$MODELS"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/common/Dockerfile

Container build recipe; inspect instructions below for exact role.

Size: 355 bytes. SHA256: 48da12ba8935d7d3d12c14d65ebfbc1d44762c4c27828655e3ee7eae6a6b88cf.

Source length: 6 lines.

Code landmarks (actual source lines; read in order):
L1: FROM ubuntu:24.04
L2: RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 ffmpeg && rm -rf /var/lib/apt/lists/*
L3: WORKDIR /opt/qm-studio
L4: COPY --chmod=644 web_container.py favicon.png ./
L5: ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp

Execution excerpt:

```text
FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/qm-studio
COPY --chmod=644 web_container.py favicon.png ./
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp
ENTRYPOINT ["python3", "-u", "/opt/qm-studio/web_container.py"]
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/common/prepare_runtime.sh

Prepare or reuse engine and Studio images; verify model store and download missing resources.

Size: 5,353 bytes. SHA256: 9bc5bd4607b993eae343c2a597b432ffbb1f6bfa5bc13ce9c378eda527b93d08.

Source length: 139 lines.

Code landmarks (actual source lines; read in order):
L2: # Common runtime preparation for Linux/WSL on AMD64.
L4: BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
L5: CORE="$BASE/portable-v2"
L6: EDITION="${1:-mixed}"
L7: MODELS="${2:?Supply the model directory}"
L8: MODE="${3:---reuse-only}"
L16: MODELS="$(realpath -m "$MODELS")"
L44: STUDIO=qm-studio:portable-v2-dev3
L45: CONTEXT="$CORE/source/studio"
L46: FP="$(cd "$CONTEXT"; sha256sum Dockerfile web_container.py favicon.png | sha256sum | cut -d' ' -f1)"
L124: # Only automatically populate missing/empty language stores. Avoid silently repairing existing data.

Execution excerpt:

```text
#!/usr/bin/env bash
# Common runtime preparation for Linux/WSL on AMD64.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
EDITION="${1:-mixed}"
MODELS="${2:?Supply the model directory}"
MODE="${3:---reuse-only}"
fail(){ echo "[ERROR] $*" >&2; exit 1; }
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) fail 'Invalid edition';; esac
case "$MODE" in --reuse-only|--install) ;; *) fail 'Use --reuse-only or --install';; esac
[[ "$(uname -m)" == x86_64 ]] || fail 'Current CUDA-enabled engine build is AMD64 only'
for cmd in docker sha256sum realpath flock; do command -v "$cmd" >/dev/null || fail "Missing $cmd"; done
docker info >/dev/null || fail 'Docker unavailable'
(cd "$BASE"; sha256sum -c SHA256SUMS)
MODELS="$(realpath -m "$MODELS")"
case "$MODELS" in *,*|*$'\n'*) fail 'Unsupported model path';; esac
if [[ "$MODE" == --install ]]; then
    mkdir -p "$MODELS"
else
    test -d "$MODELS" || fail 'Model directory missing'
fi
echo '===== PREPARE ENGINE IMAGES ====='
for lang in "${LANGS[@]}"; do
    case "$lang" in
        english) IMG=qm-chatterbox-turbo:bundle-v1; UV=0.13.17; PYVER=3.11.18; VENV=/opt/chatterbox;;
        telugu) IMG=qm-indicf5:bundle-v1; UV=0.13.15; PYVER=3.10.22; VENV=/opt/indicf5;;
    esac
    if docker image inspect "$IMG" >/dev/null 2>&1; then
        echo "[REUSE] $IMG"
    else
        [[ "$MODE" == --install ]] || fail "Missing $IMG"
        docker buildx build --platform linux/amd64 --load --progress=plain \
            --build-arg "UV_VERSION=$UV" --build-arg "PYTHON_VERSION=$PYVER" \
            --build-arg "VENV_PATH=$VENV" -f "$BASE/engines/Dockerfile" \
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/create-user.sh

Create normal qmstudio user if needed.

Size: 159 bytes. SHA256: bf8687449af7ed82aebfe9ccc86f8115f6cadf493a9b19913ceb4dc41c3d39ed.

Source length: 10 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail

[[ $EUID == 0 ]] || exit 1

if ! id qmstudio >/dev/null 2>&1; then
    useradd -m -s /bin/bash qmstudio
fi

id qmstudio
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/install-runtime.sh

WSL application installation and upgrade; Dev3 stages payload and restores previous files on controlled failure.

Size: 4,894 bytes. SHA256: efc29c4eeb4efc94b15bc1a147baaf85df9818bbcfc455328042034eed13953b.

Source length: 150 lines.

Code landmarks (actual source lines; read in order):
L4: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L11: PARENT="$HOME/.local/share/qm-voice-studio-v2"
L12: APP="$PARENT/app"; CONFIG="$PARENT/settings"
L13: MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
L14: WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
L21: A=qm-voice-studio-portable-v2-dev3.tar.gz
L23: S=$(mktemp -d "$PARENT/stage.XXXXXX")
L24: NEW="$S/qm-voice-studio"
L25: BACKUP="$S/previous"
L26: STUDIO=qm-studio:portable-v2-dev3
L27: OLD_IMAGE=""
L28: IMAGE_BACKUP="qm-studio:dev3-rollback-$$"
L29: HAD_APP=0
L30: COMMITTED=0
L31: SWITCHED=0
L135: SWITCHED=1
L147: COMMITTED=1

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
umask 077
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
EDITION=${1:?edition required}; COMPUTE=${2:?compute mode required}
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) exit 2;; esac
case "$COMPUTE" in auto|cpu|cuda) ;; *) exit 2;; esac
[[ $(uname -m) == x86_64 && $EUID != 0 ]] || { echo 'Run as a normal AMD64 WSL user.'; exit 1; }
for c in docker sha256sum flock tar python3; do command -v "$c" >/dev/null || { echo "Missing prerequisite: $c"; exit 1; }; done
docker info >/dev/null || { echo 'Docker daemon/user access unavailable. See README.md.'; exit 1; }
PARENT="$HOME/.local/share/qm-voice-studio-v2"
APP="$PARENT/app"; CONFIG="$PARENT/settings"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
mkdir -p "$PARENT" "$HOME/.local/state/qm-voice-studio"
exec 9>"$HOME/.local/state/qm-voice-studio/portable-v2.lock"
flock -n 9 || { echo 'Exit Studio before setup.'; exit 1; }
for n in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
    if docker container inspect "$n" >/dev/null 2>&1; then echo "Existing container $n; inspect before retrying."; exit 1; fi
done
A=qm-voice-studio-portable-v2-dev3.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256")
S=$(mktemp -d "$PARENT/stage.XXXXXX")
NEW="$S/qm-voice-studio"
BACKUP="$S/previous"
STUDIO=qm-studio:portable-v2-dev3
OLD_IMAGE=""
IMAGE_BACKUP="qm-studio:dev3-rollback-$$"
HAD_APP=0
COMMITTED=0
SWITCHED=0

mkdir -p "$BACKUP"

rollback() {
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/launch.ps1

Windows launcher: mutex, Docker readiness, runtime process, health polling and browser opening.

Size: 3,899 bytes. SHA256: e32c9857b0c21d9aac47639405e19754f6a6cc5aaf0231187a94d2a084084b60.

Source length: 164 lines.

Code landmarks (actual source lines; read in order):
L4: function Alert([string]$Text) {

Execution excerpt:

```text
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms

function Alert([string]$Text) {
    [void][Windows.Forms.MessageBox]::Show(
        $Text, 'QM Voice Studio V2'
    )
}

$url = 'http://127.0.0.1:8770'
$log = Join-Path $PSScriptRoot 'runtime.log'
$errLog = Join-Path $PSScriptRoot 'runtime-error.log'
$launcherLog = Join-Path $PSScriptRoot 'launcher.log'

$mutex = New-Object System.Threading.Mutex(
    $false,'Local\QMVoiceStudioV2Launcher'
)

$locked = $false
$failure = $null

try {
    try {
        $h = Invoke-RestMethod -Uri "$url/api/health" -TimeoutSec 2
        if ($h.status -eq 'ready') {
            Start-Process $url
            return
        }
    } catch {}

    try {
        $locked = $mutex.WaitOne(0)
    } catch [System.Threading.AbandonedMutexException] {
        $locked = $true
    }
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/launch.vbs

Windows script-host bridge to PowerShell launcher.

Size: 314 bytes. SHA256: 928bf0727ed881cdd6ab20517cfd2936fe5a6c0a456e974a48aeb15f79762c13.

Source length: 5 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
Set fs = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
base = fs.GetParentFolderName(WScript.ScriptFullName)
command = "powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -WindowStyle Hidden -File " & Chr(34) & base & "\launch.ps1" & Chr(34)
shell.Run command, 0, False
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/setup.nsi

NSIS graphical setup: edition/compute selection, package extraction and PowerShell execution.

Size: 2,712 bytes. SHA256: d5b8aea0a0abbd8bf7440ec8d5e429d87eb6c158c43bb40d7984c338d25ef4dc.

Source length: 85 lines.

Code landmarks (actual source lines; read in order):
L19: Function OptionsCreate
L45: Function OptionsLeave
L49: Section
L85: SectionEnd

Execution excerpt:

```text
Unicode True
!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
Name "QM Voice Studio V2 - Windows Dev3"
OutFile "QM_Voice_Studio_V2_Windows_Dev3_Setup.exe"
InstallDir "$LOCALAPPDATA\QMVoiceStudioV2"
RequestExecutionLevel user
Icon "icon.ico"
ShowInstDetails show
Var EditionBox
Var ComputeBox
Var Edition
Var Compute
!insertmacro MUI_PAGE_WELCOME
Page custom OptionsCreate OptionsLeave
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function OptionsCreate
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  ${NSD_CreateLabel} 0 0 100% 23u "Setup prepares Ubuntu WSL2 and Docker automatically. Internet and administrator approval may be required."
  Pop $0
  ${NSD_CreateLabel} 0 30u 100% 12u "Language edition"
  Pop $0
  ${NSD_CreateDropList} 0 44u 100% 60u ""
  Pop $EditionBox
  ${NSD_CB_AddString} $EditionBox "english"
  ${NSD_CB_AddString} $EditionBox "telugu"
  ${NSD_CB_AddString} $EditionBox "mixed"
  ${NSD_CB_SelectString} $EditionBox "mixed"
  ${NSD_CreateLabel} 0 70u 100% 12u "Compute mode (auto recommended)"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/setup.ps1

Windows prerequisite orchestration, WSL setup, token dialog, runtime invocation and shortcut publication.

Size: 7,316 bytes. SHA256: a8a9ed42880ea975290b03a3bab24f04c9b082f220843875374c7a60b360c9cd.

Source length: 100 lines.

Code landmarks (actual source lines; read in order):
L4: function Ask($message) { return [Windows.Forms.MessageBox]::Show($message,'QM Voice Studio',[Windows.Forms.MessageBoxButtons]::YesNo) -eq 'Yes' }
L5: function Notice($message) { [void][Windows.Forms.MessageBox]::Show($message,'QM Voice Studio') }
L6: function Clean($value) { return (($value | Out-String).Replace([string][char]0,'')).Trim() }
L7: function Check($stage) { if ($LASTEXITCODE -ne 0) { throw "$stage failed (exit $LASTEXITCODE)." } }
L8: function TokenDialog {
L16: function RequestRestart {
L28: function PublishShortcuts {

Execution excerpt:

```text
param([ValidateSet('english','telugu','mixed')][string]$Edition='mixed', [ValidateSet('auto','cpu','cuda')][string]$Compute='auto', [switch]$Resume)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Ask($message) { return [Windows.Forms.MessageBox]::Show($message,'QM Voice Studio',[Windows.Forms.MessageBoxButtons]::YesNo) -eq 'Yes' }
function Notice($message) { [void][Windows.Forms.MessageBox]::Show($message,'QM Voice Studio') }
function Clean($value) { return (($value | Out-String).Replace([string][char]0,'')).Trim() }
function Check($stage) { if ($LASTEXITCODE -ne 0) { throw "$stage failed (exit $LASTEXITCODE)." } }
function TokenDialog {
 $f=New-Object Windows.Forms.Form; $f.Text='Telugu model access'; $f.Width=490; $f.Height=210; $f.StartPosition='CenterScreen'
 $l=New-Object Windows.Forms.Label; $l.Text='Request access to ai4bharat/IndicF5, then enter your Hugging Face read token.'; $l.SetBounds(15,15,440,40); $f.Controls.Add($l)
 $t=New-Object Windows.Forms.TextBox; $t.UseSystemPasswordChar=$true; $t.SetBounds(15,60,440,25); $f.Controls.Add($t)
 $b=New-Object Windows.Forms.Button; $b.Text='Continue'; $b.SetBounds(350,100,105,30); $b.DialogResult='OK'; $f.Controls.Add($b); $f.AcceptButton=$b
 $link=New-Object Windows.Forms.LinkLabel; $link.Text='Request model access'; $link.SetBounds(15,105,200,25); $link.add_LinkClicked({Start-Process 'https://huggingface.co/ai4bharat/IndicF5'}); $f.Controls.Add($link)
 try { if ($f.ShowDialog() -ne 'OK' -or $t.Text -notmatch '^hf_[A-Za-z0-9]+$') { throw 'A valid Hugging Face read token is required.' }; return $t.Text } finally { $f.Dispose() }
}
function RequestRestart {
 if ($Resume) { throw 'WSL still requires a restart after automatic continuation. Restart and rerun Setup manually.' }
 $key='HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce'
 $exe="$env:WINDIR\System32\WindowsPowerShell\v1.0\powershell.exe"
 $cmd='"{0}" -NoProfile -ExecutionPolicy RemoteSigned -File "{1}" -Edition {2} -Compute {3} -Resume' -f $exe,$PSCommandPath,$Edition,$Compute
 if ($cmd.Length -gt 260) { throw 'Automatic restart command exceeds Windows RunOnce limit. Restart and rerun Setup.' }
 if (!(Ask 'Windows must restart. Resume this setup automatically at your next sign-in?')) { throw 'Restart Windows and rerun Setup manually.' }
 New-Item -Path $key -Force | Out-Null
 New-ItemProperty -Path $key -Name 'QMVoiceStudioV2Resume' -Value $cmd -PropertyType String -Force | Out-Null
 Notice 'Setup will continue at your next sign-in. Save your work and restart Windows.'
 exit 3010
}
function PublishShortcuts {
 $shell=New-Object -ComObject WScript.Shell
 $desktop=[Environment]::GetFolderPath('DesktopDirectory')
 $menu=Join-Path ([Environment]::GetFolderPath('Programs')) 'QM Voice Studio V2'
 New-Item -ItemType Directory -Path $menu -Force | Out-Null
 foreach ($dir in @($desktop,$menu)) {
   $link=$shell.CreateShortcut((Join-Path $dir 'QM Voice Studio V2.lnk'))
   $link.TargetPath="$env:WINDIR\System32\wscript.exe"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/start-docker.sh

Start Docker and wait for daemon readiness.

Size: 412 bytes. SHA256: 95fdd43c1b140639d02faaf99d904126246a628801a8ba4fbb75ff97dba38e55.

Source length: 23 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail

[[ $EUID == 0 ]] || exit 1

if ! docker info >/dev/null 2>&1; then
    if [[ "$(ps -p 1 -o comm=)" == systemd ]]; then
        systemctl start docker
    else
        service docker start
    fi
fi

for ((i=0;i<30;i++)); do
    if docker info >/dev/null 2>&1; then
        echo "DOCKER READY"
        exit 0
    fi
    sleep 1
done

echo "Docker startup failed" >&2
exit 1
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/dev3/windows-run.sh

Read installed settings and delegate to portable launcher.

Size: 358 bytes. SHA256: d9695410b2eca9344005737e970e1c39a94c31385c0806c53125c515e87dd47c.

Source length: 8 lines.

Code landmarks (actual source lines; read in order):
L3: BASE="$HOME/.local/share/qm-voice-studio-v2"

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/.local/share/qm-voice-studio-v2"
mapfile -t settings < "$BASE/settings"
[[ ${#settings[@]} == 3 ]] || exit 1
export QM_MODELS_ROOT="${settings[2]}"
export QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
exec bash "$BASE/app/portable-v2/runtime/launcher.sh" start "${settings[0]}" "${settings[1]}"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/install-runtime.sh

WSL application installation and upgrade; Dev3 stages payload and restores previous files on controlled failure.

Size: 2,940 bytes. SHA256: 23b614e9a66a797affb9b045849b4cc7e2d9094e91e6bdba92447d5daaa3648b.

Source length: 53 lines.

Code landmarks (actual source lines; read in order):
L4: KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
L11: PARENT="$HOME/.local/share/qm-voice-studio-v2"
L12: APP="$PARENT/app"; CONFIG="$PARENT/settings"
L13: MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
L14: WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
L21: A=qm-voice-studio-portable-v2-dev1.tar.gz
L23: S=$(mktemp -d "$PARENT/stage.XXXXXX"); trap 'rm -rf -- "$S"; unset HF_TOKEN' EXIT

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
umask 077
KIT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
EDITION=${1:?edition required}; COMPUTE=${2:?compute mode required}
case "$EDITION" in english|telugu) LANGS=("$EDITION");; mixed) LANGS=(english telugu);; *) exit 2;; esac
case "$COMPUTE" in auto|cpu|cuda) ;; *) exit 2;; esac
[[ $(uname -m) == x86_64 && $EUID != 0 ]] || { echo 'Run as a normal AMD64 WSL user.'; exit 1; }
for c in docker sha256sum flock tar python3; do command -v "$c" >/dev/null || { echo "Missing prerequisite: $c"; exit 1; }; done
docker info >/dev/null || { echo 'Docker daemon/user access unavailable. See README.md.'; exit 1; }
PARENT="$HOME/.local/share/qm-voice-studio-v2"
APP="$PARENT/app"; CONFIG="$PARENT/settings"
MODELS="$HOME/QM_VOICE_STUDIO/portable-v2/models"
WORK="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
mkdir -p "$PARENT" "$HOME/.local/state/qm-voice-studio"
exec 9>"$HOME/.local/state/qm-voice-studio/portable-v2.lock"
flock -n 9 || { echo 'Exit Studio before setup.'; exit 1; }
for n in qm-portable-v2-web qm-portable-v2-english qm-portable-v2-telugu; do
    if docker container inspect "$n" >/dev/null 2>&1; then echo "Existing container $n; inspect before retrying."; exit 1; fi
done
A=qm-voice-studio-portable-v2-dev1.tar.gz
(cd "$KIT"; sha256sum -c "$A.sha256")
S=$(mktemp -d "$PARENT/stage.XXXXXX"); trap 'rm -rf -- "$S"; unset HF_TOKEN' EXIT
tar -xzf "$KIT/$A" -C "$S"
(cd "$S/qm-voice-studio"; sha256sum -c SHA256SUMS)
if [[ -e "$APP" ]]; then
    cmp "$APP/SHA256SUMS" "$S/qm-voice-studio/SHA256SUMS" || { echo 'Different existing application version; upgrade is not implemented.'; exit 1; }
    (cd "$APP"; sha256sum -c SHA256SUMS)
else
    mv "$S/qm-voice-studio" "$APP"
fi
unset HF_TOKEN
for lang in "${LANGS[@]}"; do
    if bash "$APP/model_manager/check_integrity.sh" "$lang" "$MODELS"; then continue; fi
    if [[ -d "$MODELS/$lang" && -n $(find "$MODELS/$lang" -mindepth 1 -print -quit) ]]; then echo "Incomplete existing $lang models; not overwritten."; exit 1; fi
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/launch.ps1

Windows launcher: mutex, Docker readiness, runtime process, health polling and browser opening.

Size: 2,136 bytes. SHA256: 69ee09f6183aefb27f1088324ac8684a0afc89e00c9d9e79c0196b0ab3fcdba3.

Source length: 31 lines.

Code landmarks (actual source lines; read in order):
L3: function Alert([string]$Text) { [void][Windows.Forms.MessageBox]::Show($Text,'QM Voice Studio V2') }

Execution excerpt:

```text
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
function Alert([string]$Text) { [void][Windows.Forms.MessageBox]::Show($Text,'QM Voice Studio V2') }
$mutex = New-Object System.Threading.Mutex($false,'Local\QMVoiceStudioV2Launcher')
$locked = $false
try {
    try { $locked = $mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $locked = $true }
    if (!$locked) { Alert 'Studio is already starting or running. Open http://127.0.0.1:8770 when ready.'; return }
    $url = 'http://127.0.0.1:8770'
    $client = New-Object Net.Sockets.TcpClient
    try { $client.Connect('127.0.0.1',8770); $occupied = $true } catch { $occupied = $false } finally { $client.Dispose() }
    if ($occupied) { throw 'Port 8770 is already in use. Close the other service before launching.' }
    $wsl = "$env:WINDIR\System32\wsl.exe"
    if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") { $wsl = "$env:WINDIR\Sysnative\wsl.exe" }
    $log = Join-Path $PSScriptRoot 'runtime.log'
    $errLog = Join-Path $PSScriptRoot 'runtime-error.log'
    $p = Start-Process -FilePath $wsl -ArgumentList '-d Ubuntu-24.04 --cd ~ --exec bash .local/share/qm-voice-studio-v2/windows-run.sh' -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError $errLog -PassThru
    $ready = $false
    for ($i=0; $i -lt 180; $i++) {
        $p.Refresh()
        if ($p.HasExited) { throw "Studio exited. See $log and $errLog" }
        try {
            $h = Invoke-RestMethod -Uri "$url/api/health" -TimeoutSec 2 -ErrorAction Stop
            if ($h.status -eq 'ready' -and (Select-String -Path $log -SimpleMatch 'STUDIO READY:' -Quiet)) { $ready = $true; break }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if ($ready) { Start-Process $url } else { Alert "Startup is taking longer than expected. Review $log and $errLog. No containers were forcibly stopped. Use Exit Studio when ready." }
    $p.WaitForExit()
    if ($p.ExitCode -ne 0) { Alert "Studio exited with code $($p.ExitCode). See $log and $errLog" }
} catch { Alert ([string]$_) } finally { if ($locked) { $mutex.ReleaseMutex() }; $mutex.Dispose() }
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/launch.vbs

Windows script-host bridge to PowerShell launcher.

Size: 284 bytes. SHA256: a9b92388c5c99e1dd006b045821c2e0742f838d51206af0afb31ccd91f866073.

Source length: 5 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
Set fs = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
base = fs.GetParentFolderName(WScript.ScriptFullName)
command = "powershell.exe -NoProfile -WindowStyle Hidden -File " & Chr(34) & base & "\launch.ps1" & Chr(34)
shell.Run command, 0, False
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/setup.nsi

NSIS graphical setup: edition/compute selection, package extraction and PowerShell execution.

Size: 2,674 bytes. SHA256: 264c75b94ace9b075bbb9902ce7b28fccafc6f7615043c1c7b185bb8110f8141.

Source length: 74 lines.

Code landmarks (actual source lines; read in order):
L19: Function OptionsCreate
L45: Function OptionsLeave
L49: Section
L74: SectionEnd

Execution excerpt:

```text
Unicode True
!include "MUI2.nsh"
!include "nsDialogs.nsh"
!include "LogicLib.nsh"
Name "QM Voice Studio V2 - Windows development beta"
OutFile "QM_Voice_Studio_V2_Windows_Dev_Setup.exe"
InstallDir "$LOCALAPPDATA\QMVoiceStudioV2"
RequestExecutionLevel user
Icon "icon.ico"
ShowInstDetails show
Var EditionBox
Var ComputeBox
Var Edition
Var Compute
!insertmacro MUI_PAGE_WELCOME
Page custom OptionsCreate OptionsLeave
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function OptionsCreate
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  ${NSD_CreateLabel} 0 0 100% 23u "Requires a prepared Ubuntu-24.04 WSL2 distribution and Docker Engine. The first runtime setup uses a console."
  Pop $0
  ${NSD_CreateLabel} 0 30u 100% 12u "Language edition"
  Pop $0
  ${NSD_CreateDropList} 0 44u 100% 60u ""
  Pop $EditionBox
  ${NSD_CB_AddString} $EditionBox "english"
  ${NSD_CB_AddString} $EditionBox "telugu"
  ${NSD_CB_AddString} $EditionBox "mixed"
  ${NSD_CB_SelectString} $EditionBox "mixed"
  ${NSD_CreateLabel} 0 70u 100% 12u "Compute mode (auto recommended)"
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/setup.ps1

Windows prerequisite orchestration, WSL setup, token dialog, runtime invocation and shortcut publication.

Size: 1,409 bytes. SHA256: bd389bb1d64556a4843b335a86d74171a2d135363e59cfeb09cd76a833f65691.

Source length: 21 lines.

Code landmarks (actual source lines; read in order):
L7: # A 32-bit installer may invoke a 32-bit PowerShell process.

Execution excerpt:

```text
param([ValidateSet('english','telugu','mixed')][string]$Edition='mixed', [ValidateSet('auto','cpu','cuda')][string]$Compute='auto')
$ErrorActionPreference = 'Stop'
try {
    $arch = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    if ($arch -ne 'AMD64') { throw 'This beta targets AMD64 Windows only.' }
    $wsl = "$env:WINDIR\System32\wsl.exe"
    # A 32-bit installer may invoke a 32-bit PowerShell process.
    if (Test-Path "$env:WINDIR\Sysnative\wsl.exe") { $wsl = "$env:WINDIR\Sysnative\wsl.exe" }
    if (!(Test-Path $wsl)) { throw 'WSL unavailable. See README.md.' }
    $list = (& $wsl --list --verbose | Out-String).Replace([string][char]0,'')
    if ($LASTEXITCODE -ne 0 -or $list -notmatch '(?m)^\s*\*?\s*Ubuntu-24\.04\s+.+\s+2\s*$') { throw 'A configured Ubuntu-24.04 WSL2 distribution is required. See README.md.' }
    $linuxPath = (& $wsl -d Ubuntu-24.04 --exec wslpath -a -u $PSScriptRoot | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or !$linuxPath.StartsWith('/')) { throw 'Cannot resolve the installation directory inside WSL.' }
    & $wsl -d Ubuntu-24.04 --exec bash "$linuxPath/install-runtime.sh" $Edition $Compute
    if ($LASTEXITCODE -ne 0) { throw "Runtime preparation failed ($LASTEXITCODE)." }
    exit 0
} catch {
    Write-Host $_ -ForegroundColor Red
    Read-Host 'Press Enter to close this console'
    exit 1
}
```

## QM_VOICE_STUDIO_BUNDLES/installers/windows/v2/windows-run.sh

Read installed settings and delegate to portable launcher.

Size: 358 bytes. SHA256: d9695410b2eca9344005737e970e1c39a94c31385c0806c53125c515e87dd47c.

Source length: 8 lines.

Code landmarks (actual source lines; read in order):
L3: BASE="$HOME/.local/share/qm-voice-studio-v2"

Execution excerpt:

```text
#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/.local/share/qm-voice-studio-v2"
mapfile -t settings < "$BASE/settings"
[[ ${#settings[@]} == 3 ]] || exit 1
export QM_MODELS_ROOT="${settings[2]}"
export QM_WORKSPACE="$HOME/QM_VOICE_STUDIO/portable-v2/workspace"
exec bash "$BASE/app/portable-v2/runtime/launcher.sh" start "${settings[0]}" "${settings[1]}"
```

## QM_VOICE_STUDIO_BUNDLES/model_manager/check_integrity.sh

Check selected edition model files against SHA256 manifest.

Size: 1,112 bytes. SHA256: 4715145f5a1ed826e820d8628d058588602416ece66e1997d583fc488068c1bf.

Source length: 54 lines.

Code landmarks (actual source lines; read in order):
L5: EDITION="${1:-mixed}"
L7: BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
L8: MODELS_ROOT="$(realpath "${2:-$BASE/../models}")"
L9: MANIFEST="$BASE/models.sha256"
L35: COUNT="$(grep -Ec "$PATTERN" "$MANIFEST")"

Execution excerpt:

```text
#!/usr/bin/env bash

set -euo pipefail

EDITION="${1:-mixed}"

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODELS_ROOT="$(realpath "${2:-$BASE/../models}")"
MANIFEST="$BASE/models.sha256"

if [[ ! -f "$MANIFEST" ]]; then
    echo "ERROR: Checksum manifest missing"
    exit 1
fi

case "$EDITION" in
    english)
        PATTERN='  english/'
        EXPECTED=11
        ;;
    telugu)
        PATTERN='  telugu/'
        EXPECTED=6
        ;;
    mixed)
        PATTERN='  (english|telugu)/'
        EXPECTED=17
        ;;
    *)
        echo "Usage: $0 english|telugu|mixed [models-directory]"
        exit 1
        ;;
esac

COUNT="$(grep -Ec "$PATTERN" "$MANIFEST")"
```

## QM_VOICE_STUDIO_BUNDLES/model_manager/download.sh

Run model downloader inside appropriate engine image.

Size: 1,763 bytes. SHA256: fa2cffe609fa0e09112019f4bb5cdd64cdd7399d16c6d2f4acd0560dd7d1b3b9.

Source length: 73 lines.

Code landmarks (actual source lines; read in order):
L5: EDITION="${1:-mixed}"
L7: BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
L8: MODELS_ROOT="$(realpath -m "${2:-$BASE/../models}")"

Execution excerpt:

```text
#!/usr/bin/env bash

set -euo pipefail

EDITION="${1:-mixed}"

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODELS_ROOT="$(realpath -m "${2:-$BASE/../models}")"

mkdir -p "$MODELS_ROOT"

download_engine() {
    local edition="$1"
    local image="$2"
    local python="$3"

    echo
    echo "Downloading models for: $edition"

    docker run --rm \
        --pull never \
        --user "$(id -u):$(id -g)" \
        -e HOME=/tmp \
        -e HF_TOKEN \
        -e HF_HOME="/studio/models/$edition/huggingface" \
        -e HF_HUB_OFFLINE=0 \
        -e TRANSFORMERS_OFFLINE=0 \
        -e HF_HUB_DOWNLOAD_TIMEOUT=300 \
        -e HF_HUB_ETAG_TIMEOUT=60 \
        -e HF_HUB_DISABLE_TELEMETRY=1 \
        -v "$MODELS_ROOT:/studio/models" \
        -v "$BASE:/manager:ro" \
        "$image" \
        "$python" /manager/download_models.py "$edition"
}
```

## QM_VOICE_STUDIO_BUNDLES/model_manager/download_models.py

Fetch pinned Hugging Face model revisions and required files.

Size: 3,092 bytes. SHA256: 543dd9480986223bd471ad048b0bcf26a1183415a1321c4b26a2b70593769e50.

Source length: 118 lines.

Imports: import os; import sys; from pathlib import Path; from huggingface_hub import hf_hub_download

Lines 14-44: download(repo, revision, files, **kwargs). Download specified files at pinned revision. Calls: print, files.items, dict, Path, RuntimeError, hf_hub_download, path.stat.

Lines 47-70: english(). Prepare English model files. Calls: target.mkdir, download, (target / 'revision.txt').write_text, str.

Lines 73-105: telugu(). Prepare Telugu model and vocoder files. Calls: cache.mkdir, download, refs.mkdir, (refs / 'main').write_text, str.

## QM_VOICE_STUDIO_BUNDLES/model_manager/models.sha256

Expected SHA256 digests for model files.

Size: 2,296 bytes. SHA256: fd2fc5e37aba4d7c75bdb4ad2edcc9601b07b095ecdf66180e366bc5e33a4404.

Source length: 17 lines.

Manifest entries: 17. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/runtime/launcher.sh

Host lifecycle controller: lock, validate resources, select compute, create networks/containers, wait for health and clean up.

Size: 9,936 bytes. SHA256: 7fe8c8fae60411a0f0f1c935fe3d05e335337adc81786c5d8a67b28a935c78b8.

Source length: 170 lines.

Code landmarks (actual source lines; read in order):
L2: # QM Voice Studio portable-v2, Linux/WSL runtime development launcher.
L4: BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
L5: CORE="$BASE/portable-v2"
L6: PREFIX=qm-portable-v2
L7: STUDIO="$PREFIX-web"
L8: NET="$PREFIX-engine"
L9: FRONT="$PREFIX-front"
L10: IMAGE=qm-studio:portable-v2
L11: URL=http://127.0.0.1:8770
L43: # Linux/WSL host lock. A native macOS installer will need a compatible lock adapter.
L45: LOCKDIR="$HOME/.local/state/qm-voice-studio"
L55: # Avoid simultaneous use of the same engines by Beta 1 or another test session.
L64: MODELS="${QM_MODELS_ROOT:-$HOME/QM_VOICE_STUDIO/mixed/models}"
L65: WORK="${QM_WORKSPACE:-$HOME/QM_VOICE_STUDIO/portable-v2/workspace}"
L67: WORK="$(cd "$WORK" && pwd -P)"
L68: MODELS="$(cd "$MODELS" && pwd -P)"
L73: LOGS="$WORK/studio/runtime_logs"
L75: FINGERPRINT="$( { printf '%s  Dockerfile\n' "$(sha256sum "$CORE/source/studio/Dockerfile" | cut -d' ' -f1)"; printf '%s  web_container.py\n' "$(sha256sum "$CORE/source/studio/web_container.py" | cut -d' ' -f1)"; printf '%s  favico
L89: # Test actual CUDA computation inside each selected engine. No host nvidia-smi requirement.
L104: GPU=()
L105: ACTIVE=cpu
L114: CREATED=(); NETWORKS=()
L154: READY=0
L164: # Signals request the same busy-protected shutdown used by the browser.
L168: CODE="$(docker inspect -f '{{.State.ExitCode}}' "$STUDIO")"

Execution excerpt:

```text
#!/usr/bin/env bash
# QM Voice Studio portable-v2, Linux/WSL runtime development launcher.
set -euo pipefail
BASE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
CORE="$BASE/portable-v2"
PREFIX=qm-portable-v2
STUDIO="$PREFIX-web"
NET="$PREFIX-engine"
FRONT="$PREFIX-front"
IMAGE=qm-studio:portable-v2
URL=http://127.0.0.1:8770
ACTION=${1:-start}
EDITION=${2:-mixed}
MODE=${3:-auto}
fail() { echo "[ERROR] $*" >&2; exit 1; }
owned() { [[ "$(docker container inspect --format '{{index .Config.Labels "org.qm.runtime"}}' "$1" 2>/dev/null)" == "$PREFIX" ]]; }
http() {
    docker exec "$STUDIO" python3 -c 'import sys,urllib.request,urllib.error
path=sys.argv[1]
req=urllib.request.Request("http://127.0.0.1:8770"+path,data=b"{}" if path=="/api/shutdown" else None,headers={"X-QM-Local":"1","Content-Type":"application/json"})
try:
 with urllib.request.urlopen(req,timeout=12) as r: print(r.read().decode())
except urllib.error.HTTPError as e:
 print(e.read().decode(),file=sys.stderr); sys.exit(1)' "$1"
}
command -v docker >/dev/null || fail 'Docker not installed'
docker info >/dev/null 2>&1 || fail 'Docker unavailable'
case "$ACTION" in
 status)
    docker ps -a --filter "label=org.qm.runtime=$PREFIX" --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
    if owned "$STUDIO" && [[ "$(docker inspect -f '{{.State.Running}}' "$STUDIO")" == true ]]; then http /api/health; else echo 'Studio is not running.'; fi
    exit ;;
 stop)
    owned "$STUDIO" || fail 'No owned portable Studio container'
    http /api/shutdown || fail 'Shutdown refused or unavailable. Use Exit Studio when idle.'
```

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/common/engine_api.py

Private HTTP adapter: validate JSON, serialize inference, invoke engine subprocess, validate and stream WAV.

Size: 5,698 bytes. SHA256: bbddf14507cdb67c51d6ad8d91017758231aecbc7907cb6344215962a0898e2c.

Source length: 120 lines.

Imports: import argparse; import json; import shutil; import subprocess; import sys; import tempfile; import threading; import wave; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from pathlib import Path

Lines 18-101: handler_for(language, device, script, voices). Create HTTP handler with language/device configuration and inference lock. Calls: threading.Lock, json.dumps(data).encode, self.send_response, self.send_header, self.end_headers, self.wfile.write, str, self.reply, self.headers.get_content_type, int, self.connection.settimeout, json.loads, gate.acquire, gate.release, json.dumps, len, self.headers.get, ValueError.

Lines 104-116: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, p.add_argument, p.parse_args, ThreadingHTTPServer, print, server.serve_forever, Path, p.error, handler_for, script.is_file, voices.is_dir.

Lines 22-28: reply(self, status, data). Serialize JSON response and send HTTP headers/body. Calls: json.dumps(data).encode, self.send_response, self.send_header, self.end_headers, self.wfile.write, str, json.dumps, len.

Lines 30-36: do_GET(self). Dispatch HTTP GET paths. Calls: self.reply, gate.locked.

Lines 38-99: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: self.reply, self.headers.get_content_type, int, self.connection.settimeout, json.loads, gate.acquire, gate.release, self.headers.get, ValueError, self.rfile.read, (voices / section['voice']).resolve, tempfile.TemporaryDirectory, job_path.write_text, self.send_response, self.send_header, self.end_headers, isinstance, set.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/english/generate.py

Single-reference CLI inference: resolve voice profile, configure device/model, synthesize text and write audio.

Size: 4,425 bytes. SHA256: c3b55c3daffe12e8eb04cf9925c4663a860014a92bdd8c7f9918bbc7de65c79a.

Source length: 166 lines.

Imports: import argparse; import os; import time; from pathlib import Path; import torch; import torchaudio; from chatterbox.tts_turbo import ChatterboxTurboTTS

Lines 30-52: discover_voices(root). Discover voice profiles from directory tree. Calls: root.rglob, folder.is_dir, folder.resolve().is_relative_to, reference.is_file, reference.resolve().is_relative_to, folder.relative_to(root).as_posix, reference.resolve, folder.resolve, folder.relative_to.

Lines 98-100: synchronize(). Synchronize CUDA when applicable for timing. Calls: torch.cuda.synchronize.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/english/studio.py

Multi-section narration: validate job, load model, generate sections, adjust audio and concatenate output.

Size: 9,920 bytes. SHA256: 42d385b63b7db5ec7546433da31df13e306045af75c11e0e6cf16a8b919589b9.

Source length: 410 lines.

Imports: import os; import argparse; import json; import time; import re; import subprocess; from pathlib import Path; import torch; import torchaudio; import numpy as np; from chatterbox.tts_turbo import ChatterboxTurboTTS

Lines 54-96: split_text(text, limit=MAX_CHARS). Split long text into bounded chunks while preserving expression tags. Calls: re.findall, any, ValueError, len, chunks.append, words[j - 1].rstrip('"\')').endswith, ' '.join, words[j - 1].rstrip.

Lines 101-135: adjust_speed(audio, speed). Use FFmpeg atempo for pitch-preserving speed changes. Calls: subprocess.run, np.frombuffer(result.stdout, dtype='<f4').copy, str, ValueError, audio.astype('<f4').tobytes, np.frombuffer, audio.astype.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/studio/Dockerfile

Container build recipe; inspect instructions below for exact role.

Size: 343 bytes. SHA256: 9af8fa7f985e0f237145fe4e50ca060272799d4edb9011b29c2b0ec1aef89209.

Source length: 6 lines.

Code landmarks (actual source lines; read in order):
L1: FROM ubuntu:24.04
L2: RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 ffmpeg && rm -rf /var/lib/apt/lists/*
L3: WORKDIR /opt/qm-studio
L4: COPY web_container.py favicon.png ./
L5: ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp

Execution excerpt:

```text
FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/qm-studio
COPY web_container.py favicon.png ./
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp
ENTRYPOINT ["python3", "-u", "/opt/qm-studio/web_container.py"]
```

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/studio/favicon.png

Branding or browser/desktop icon asset; not executable source.

Size: 1,645 bytes. SHA256: 8f2250ccd198f901997f887f4a5b05fbcbaf006bba2ef4a3f2a9e37db394ff36.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/studio/web_container.py

Portable browser server: profile management, private HTTP engine calls, mixed-language orchestration, history and shutdown.

Size: 60,212 bytes. SHA256: d37c2c5f37b55194c52ec603498c10510d9b316558137b0f2bd02be257d9b89b.

Source length: 762 lines.

Imports: import argparse; import itertools; import http.client; import base64; import binascii; import io; import tempfile; import wave; import json; import math; import os; from pathlib import Path; import re; import shutil; import subprocess; import sys; import threading; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from urllib.parse import urlparse, parse_qs, urlencode; from uuid import uuid4

Lines 152-156: within(path, root). Check resolved path containment to constrain filesystem access. Calls: path.resolve, path.is_relative_to, ValueError.

Lines 165-168: check_language(value). Validate supported language identifier. Calls: ValueError, isinstance.

Lines 590-739: make_handler(app, port). Bind application instance to HTTP request handler. Calls: threading.Lock, self.send_response, self.send_header, self.end_headers, self.wfile.write, self.send_data, self.headers.get, urlparse, parse_qs, str, json.dumps(value, ensure_ascii=False).encode, path.stat, re.fullmatch, int, path.open, f.seek, self.valid_host, self.json.

Lines 742-760: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, Studio, ThreadingHTTPServer, print, list, (args.workspace / 'voices' / language).mkdir, shutil.which, parser.error, make_handler, server.serve_forever, server.server_close, Path(__file__).resolve, Path.

Lines 172-186: __init__(self, workspace, edition, device). Helper used by the enclosing component. Calls: workspace.resolve, within, self.jobs_dir.mkdir, self.output_dirs.values, threading.Lock, directory.mkdir.

Lines 188-198: root(self, value, language='telugu'). Resolve and validate voice root. Calls: check_language, within, ValueError, p.is_dir, isinstance, value.strip, library.resolve, p.is_relative_to.

Lines 200-214: profile(self, root, voice, language='telugu'). Resolve a voice profile and its reference files. Calls: check_language, within, Path(voice).is_absolute, ValueError, wav.is_file, isinstance, Path, txt.is_file, txt.read_text(encoding='utf-8').strip, txt.read_text.

Lines 216-231: voices(self, root, language='telugu'). Enumerate available voice profiles. Calls: check_language, set, sorted, folder.relative_to(root).as_posix, self.profile, found.append, root.rglob, folder.relative_to.

Lines 233-237: profile_details(self, root, voice, language='telugu'). Return metadata for a selected profile. Calls: self.profile, within, txt.is_file, txt.read_text.

Lines 240-255: validate_wav(raw). Validate reference WAV properties. Calls: wave.open, w.getnframes, w.readframes, ValueError, io.BytesIO, len, any, w.getnchannels, w.getsampwidth, w.getframerate, w.getcomptype.

Lines 257-299: extract_clip(self, stream, size, start, duration, language='telugu'). Use FFmpeg to extract a reference clip from uploaded media. Calls: check_language, within, temp_root.mkdir, ValueError, tempfile.TemporaryDirectory, Path, dest.read_bytes, self.validate_wav, math.isfinite, RuntimeError, source.open, str, subprocess.run, stream.read, out.write, len, dest.is_file, min.

Lines 301-390: save_profile(self, data). Validate and persist reference profile, with backup handling. Calls: check_language, self.root, data.get, ValueError, any, self.validate_wav, list, folder.mkdir, next, root.is_relative_to, library.resolve, isinstance, folder.resolve, folder.is_relative_to, len, transcript.strip, base64.b64decode, RuntimeError.

Lines 392-403: engine_health(self, language). Query private engine readiness. Calls: http.client.HTTPConnection, check_language, conn.request, conn.close, conn.getresponse, json.loads, response.read, RuntimeError, data.get.

Lines 405-425: engine_groups(self, language, voice_root, items). Group sections and encode engine request data. Calls: self.root, json.dumps({'sections': rows}, ensure_ascii=False).encode, within, self.profile, folder.relative_to(library).as_posix, batch.append, len, ValueError, encode, json.dumps, section.items, folder.relative_to.

Lines 427-451: request_audio(self, language, body, output). Send engine request and save returned WAV. Calls: http.client.HTTPConnection, check_language, conn.request, conn.close, conn.getresponse, int, response.read, RuntimeError, response.getheader, ValueError, output.open, json.loads(raw).get, dest.write, len, min, json.loads.

Lines 453-456: check_job_language(self, value). Validate job language against edition. Calls: ValueError, isinstance.

Lines 458-489: submit(self, data). Validate incoming job and schedule generation. Calls: threading.Thread(target=self.run, args=(ident, None, job, output, language), daemon=False).start, ValueError, self.check_job_language, job.write_text, dict, isinstance, RuntimeError, check_language, self.root, self.profile, clean.append, next, uuid4, json.dumps, threading.Thread, len, float, iter.

Lines 491-499: history_detail(self, ident). Read stored job metadata. Calls: within, json.loads, re.fullmatch, ValueError, path.read_text, any, self.check_job_language, data.get, isinstance, len, s.get.

Lines 501-519: history_audio(self, ident). Resolve stored audio for a job. Calls: self.history_detail, within, self.jobs.get(ident, {}).get, ValueError, path.is_file, wave.open, w.getnframes, w.setpos, str, len, self.jobs.get, w.getnchannels, w.getsampwidth, w.getframerate, w.readframes.

Lines 521-542: history(self, language=None). Enumerate persisted job history. Calls: sorted, self.check_job_language, self.jobs_dir.glob, self.history_detail, result.append, self.jobs.get(ident, {}).get, p.stat, self.history_audio, len, self.jobs.get, path.stat.

Lines 544-587: run(self, ident, root, job, output, language='telugu'). Execute generation and update job status/output. Calls: update, itertools.groupby, append, self.jobs[ident].update, json.loads, tempfile.TemporaryDirectory, Path, enumerate, combined.replace, job.read_text, wave.open, dest.setparams, self.engine_groups, self.request_audio, parts.append, str, src.getnframes, ValueError.

Lines 410-411: encode(rows). Encode grouped sections for engine request. Calls: json.dumps({'sections': rows}, ensure_ascii=False).encode, json.dumps.

Lines 545-547: update(**kw). Update job state. Calls: self.jobs[ident].update.

Lines 548-550: append(line). Append job log text. Calls: .

Lines 595-602: send_data(self, status, data, ctype). Write HTTP response with status, content type and length. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, str, len.

Lines 603-604: json(self, status, value). Serialize response as JSON. Calls: self.send_data, json.dumps(value, ensure_ascii=False).encode, json.dumps.

Lines 605-626: audio(self, path). Serve WAV audio. Calls: self.headers.get, self.send_response, self.send_header, self.end_headers, path.stat, re.fullmatch, int, str, path.open, f.seek, min, f.read, self.wfile.write, len.

Lines 627-628: valid_host(self). Check request Host header. Calls: self.headers.get.

Lines 629-676: do_GET(self). Dispatch HTTP GET paths. Calls: urlparse, parse_qs, self.valid_host, self.json, re.fullmatch, self.send_data, all, check_language, app.root, self.audio, m.groups, HTML.replace('__QM_EDITION__', json.dumps(app.edition)).replace('__QM_DEVICE__', json.dumps(app.device)).encode, icon.is_file, icon.read_bytes, app.profile_details, app.profile, q.get, dict.

Lines 677-708: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: self.json, self.handle_operation, self.valid_host, self.headers.get, urlparse, threading.Thread(target=self.server.shutdown, daemon=False).start, threading.Thread.

Lines 710-738: handle_operation(self). Dispatch application operation request. Calls: urlparse, self.json, int, json.loads, self.valid_host, self.headers.get, parse_qs, check_language, app.extract_clip, self.send_response, self.send_header, self.end_headers, self.wfile.write, ValueError, self.rfile.read, float, str, app.save_profile.

Embedded browser code: HTML defines controls, CSS styles the interface, JavaScript sends requests and updates job status. Named JavaScript functions: api, showError, updateSelect, sectionLanguage, updateSectionLibrary, loadLibrary, renumber, addSection, configureSection, languageLabels, syncControls, applyLibrary, refresh, switchLanguage, managerStatus, clearManager, currentRoot, clipStatus, invalidateClip, clipControls, readSections, setBusy, historyStatus, refreshHistory, poll.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/telugu/generate.py

Single-reference CLI inference: resolve voice profile, configure device/model, synthesize text and write audio.

Size: 4,534 bytes. SHA256: 89ce735e9e7c69c9c8ad579deebfd04425ff36577dc8af78c5f8702d77b3ca0a.

Source length: 163 lines.

Imports: import os; import argparse; import time; from pathlib import Path; import torch; import numpy as np; import soundfile as sf; from transformers import AutoModel

Lines 39-44: find_reference(folder). Find reference audio in profile folder. Calls: audio.is_file.

Lines 82-84: eager_compile(*args, **kwargs). Wrap torch.compile with eager backend for compatibility. Calls: original_compile.

Lines 111-114: configured_infer(*infer_args, **kwargs). Apply configured inference step count. Calls: original_infer.

## QM_VOICE_STUDIO_BUNDLES/portable-v2/source/telugu/studio.py

Multi-section narration: validate job, load model, generate sections, adjust audio and concatenate output.

Size: 6,240 bytes. SHA256: 2c8a93a186d10c0f602d43c97f131c126cc32b1791958ac49b56c0265576bdc7.

Source length: 229 lines.

Imports: import os; import argparse; import json; import time; from pathlib import Path; import torch; import numpy as np; import soundfile as sf; from transformers import AutoModel

Lines 109-111: eager_compile(*a, **kw). Wrap torch.compile with eager backend for compatibility. Calls: original_compile.

Lines 142-145: configured_infer(*a, **kw). Apply configured inference step count. Calls: original_infer.

## QM_VOICE_STUDIO_BUNDLES/release-checksums/common/dev1/qm-voice-studio-portable-v2-dev1.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 106 bytes. SHA256: 9a10e6b2d16ef00d1f18c3f9759cd0ba74ee6eaccb33733fb8e5026fdee825ba.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/release-checksums/linux/0.2.0-beta2/qm-voice-studio-portable-v2-dev1.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 106 bytes. SHA256: 9a10e6b2d16ef00d1f18c3f9759cd0ba74ee6eaccb33733fb8e5026fdee825ba.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/release-checksums/linux/0.2.0-beta2/qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 113 bytes. SHA256: bf58d69689ed5f53506563ab389a01fc7eac9b2fc7501c190c6419184bae9bc8.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/release-checksums/macos/0.2.0-dev1/QM_Voice_Studio_V2_macOS_Dev.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 102 bytes. SHA256: c815a7e2b9f022b63827f7d9d5a6dd2e23248960ee552483199893ebb56fd793.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/release-checksums/windows/0.2.0-dev1/QM_Voice_Studio_V2_Windows_Dev_Setup.exe.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 107 bytes. SHA256: 4a8a540c00165e9da7763166b7ea65bd3532809a99c02631f7b033ea8495de07.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/common/dev1/qm-voice-studio-portable-v2-dev1.tar.gz

Packaged release artifact; source is maintained separately.

Size: 155,140 bytes. SHA256: 2043ee4f7f4d149bac80b9c179b195b2159446898c429deeb8174677306d959b.

## QM_VOICE_STUDIO_BUNDLES/releases/common/dev1/qm-voice-studio-portable-v2-dev1.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 106 bytes. SHA256: 9a10e6b2d16ef00d1f18c3f9759cd0ba74ee6eaccb33733fb8e5026fdee825ba.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/linux/0.2.0-beta2/qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb

Packaged release artifact; source is maintained separately.

Size: 146,618 bytes. SHA256: d916099d274a8ec975eecd4aa7587189f019dc2b46897c6661d44d304c27406f.

## QM_VOICE_STUDIO_BUNDLES/releases/linux/0.2.0-beta2/qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 113 bytes. SHA256: bf58d69689ed5f53506563ab389a01fc7eac9b2fc7501c190c6419184bae9bc8.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/macos/0.2.0-dev1/QM_Voice_Studio_V2_macOS_Dev.tar.gz

Packaged release artifact; source is maintained separately.

Size: 162,665 bytes. SHA256: f65b0d41a5d9392ad3f38343a4383b3b4592d4f3563008061bec551064501e40.

## QM_VOICE_STUDIO_BUNDLES/releases/macos/0.2.0-dev1/QM_Voice_Studio_V2_macOS_Dev.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 102 bytes. SHA256: c815a7e2b9f022b63827f7d9d5a6dd2e23248960ee552483199893ebb56fd793.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev1/QM_Voice_Studio_V2_Windows_Dev_Setup.exe

Packaged release artifact; source is maintained separately.

Size: 353,919 bytes. SHA256: f9c8c48d30bda33c994acab9d5b71c34accd4c521c8c356676e966a8c6bda1f0.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev1/QM_Voice_Studio_V2_Windows_Dev_Setup.exe.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 107 bytes. SHA256: 4a8a540c00165e9da7763166b7ea65bd3532809a99c02631f7b033ea8495de07.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev2/QM_Voice_Studio_V2_Windows_Dev2_Setup.exe

Packaged release artifact; source is maintained separately.

Size: 355,207 bytes. SHA256: 435a51a8fe4635c854270a1693c75650bcec9b1d159db377ddab5e548cd13d6d.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev2/QM_Voice_Studio_V2_Windows_Dev2_Setup.exe.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 108 bytes. SHA256: 7caaa8b1b5e6a1a44cefce263a0bc5177e2b85440106f77d12286ccdc77783cf.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev3/QM_Voice_Studio_V2_Windows_Dev3_Setup.exe

Packaged release artifact; source is maintained separately.

Size: 372,676 bytes. SHA256: 98158f2092675693e7e11e5cd5284fa68fad3ecf60affcad55dcd14a7f42280a.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev3/QM_Voice_Studio_V2_Windows_Dev3_Setup.exe.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 108 bytes. SHA256: 46aea7a9789c68fe235ac960a1b171533c249d7a520103c212315d742e519540.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev3/qm-voice-studio-portable-v2-dev3.tar.gz

Packaged release artifact; source is maintained separately.

Size: 170,389 bytes. SHA256: f321aa38d84076114f4dd86c9598f54c8bc0ba53eae5adf301a0109f225f1a5e.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev3/qm-voice-studio-portable-v2-dev3.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 106 bytes. SHA256: 88ec8f112e5c05b563e1b2286182f87416440ba9dae6987eb61bd7c82881e283.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev3/qm_windows_dev3_source.tar.gz

Packaged release artifact; source is maintained separately.

Size: 11,193 bytes. SHA256: e9015f6a81813cc00214c28b335882c244bc61c79b97bd12e04d7cbc61be8a2d.

## QM_VOICE_STUDIO_BUNDLES/releases/windows/0.2.0-dev3/qm_windows_dev3_source.tar.gz.sha256

Integrity manifest: expected digest and relative artifact path.

Size: 96 bytes. SHA256: 5997860b12b64e3fd50fd9f3ec96995b68914841c67d367458d9b8fa58b91ced.

Source length: 1 lines.

Manifest entries: 1. Verify from the corresponding artifact directory with sha256sum -c.

## QM_VOICE_STUDIO_BUNDLES/tests/windows-dev3-validation/installation-tests.log

Recorded validation evidence, not executable code.

Size: 36,460 bytes. SHA256: fcd2eee79c6f2edafcba251aecfd17c89d4e559b562c33b034ff7ae0bc1b8cc1.

Source length: 833 lines.

## QM_VOICE_STUDIO_BUNDLES/tests/windows-dev3-validation/validation.log

Recorded validation evidence, not executable code.

Size: 7,888 bytes. SHA256: 5dcf99e42fcfe769a66279ee8583da48e00986bb97175b15510ae92f4bc17811.

Source length: 175 lines.

## QM_Voice_Studio_Manual.md

Project documentation or component README.

Size: 45,084 bytes. SHA256: 3b45a4a64da25787cea5ff891aff16020dc844c05c5ec99dce43b27a9125825b.

Source length: 617 lines.

## QM_Voice_Studio_Manual.pdf

Project documentation or component README.

Size: 109,444 bytes. SHA256: a8674848eac3ecc43d18b3b6ccb1eca9d2408f48239ff3933c0939e62314d9c2.

## QM_Voice_Studio_V5_Manual.md

Project documentation or component README.

Size: 26,284 bytes. SHA256: aac06e1f3d9d9525befc17bf7e9615a67fd3a0c99cee41d3e685e33f346b87bf.

Source length: 363 lines.

## QM_Voice_Studio_V5_Manual.pdf

Project documentation or component README.

Size: 91,300 bytes. SHA256: 5e5eb74a757398b3a742da4b2f0fe69a8201e5e2132f73e818b01c2619fd182c.

## QM_Voice_Studio_V5_User_Guide.md

Project documentation or component README.

Size: 14,427 bytes. SHA256: e2e212a8519514253f1166f2fb642654894851fef59a9e4157291957de601af1.

Source length: 237 lines.

## QM_Voice_Studio_V5_User_Guide.pdf

Project documentation or component README.

Size: 315,423 bytes. SHA256: 49156fcd521223c7ace5c25954414d74b9b1299ddcdafb5c2746f41c5373e06d.

## README.md

Project documentation or component README.

Size: 3,008 bytes. SHA256: 6ecefb6e7475cac1dfc854e4e3b6493dd4a10cc1ead0bc311c8fc368fd7f5f92.

Source length: 44 lines.

## english/constraints.txt

Dependency version constraints or frozen package inventory for reproducible environments.

Size: 76 bytes. SHA256: 93d4c9ba57b798d900ac811e46af185be822cf7fe4686a5a15915af488f46121.

Source length: 4 lines.

## english/generate.py

Single-reference CLI inference: resolve voice profile, configure device/model, synthesize text and write audio.

Size: 4,104 bytes. SHA256: fe2710011468fc4c1a390419a0cfe4ded31f0d56def8ab2bbe176fab81ce9f02.

Source length: 160 lines.

Imports: import argparse; import os; import time; from pathlib import Path; import torch; import torchaudio; from chatterbox.tts_turbo import ChatterboxTurboTTS

Lines 29-51: discover_voices(root). Discover voice profiles from directory tree. Calls: root.rglob, folder.is_dir, folder.resolve().is_relative_to, reference.is_file, reference.resolve().is_relative_to, folder.relative_to(root).as_posix, reference.resolve, folder.resolve, folder.relative_to.

Lines 91-93: synchronize(). Synchronize CUDA when applicable for timing. Calls: torch.cuda.synchronize.

## english/requirements.lock.txt

Dependency version constraints or frozen package inventory for reproducible environments.

Size: 2,321 bytes. SHA256: c3da0e1b45ad8dab07ddab152d23b177f84f1c2c7750150a6fb9af1ae05b7747.

Source length: 125 lines.

## english/start.sh

Original engine or Studio startup entry point.

Size: 251 bytes. SHA256: cca05679b31d845a9e5c806f8a8a85d182eb60929ebc0056aa1fe935e1410752.

Source length: 15 lines.

Code landmarks (actual source lines; read in order):
L5: CONTAINER="qm-voice-english-gpu"

Execution excerpt:

```text
#!/usr/bin/env bash

set -euo pipefail

CONTAINER="qm-voice-english-gpu"

echo "Starting QM English Voice Engine..."

docker start "$CONTAINER"

echo "Checking GPU access..."

docker exec "$CONTAINER" nvidia-smi

echo "QM English Voice Engine: READY"
```

## english/stop.sh

Original engine or Studio shutdown entry point.

Size: 184 bytes. SHA256: 0772a36dd0fc125838316117a12dfcc9fec20e82427700396c7caa5e3233e23d.

Source length: 11 lines.

Code landmarks (actual source lines; read in order):
L5: CONTAINER="qm-voice-english-gpu"

Execution excerpt:

```text
#!/usr/bin/env bash

set -euo pipefail

CONTAINER="qm-voice-english-gpu"

echo "Stopping QM English Voice Engine..."

docker stop "$CONTAINER"

echo "QM English Voice Engine: STOPPED"
```

## english/stress_test.json

Narration test fixture containing section inputs and generation settings.

Size: 6,572 bytes. SHA256: 34232b166397e1f241cedc453ce46cd63b6f5cf57c66c85cb9499bf18b4fbf21.

Source length: 148 lines.

```text
{
    "sections": [
        {
            "voice": "male",
            "text": "Have you ever wondered how the universe really works? [chuckle] The answer might surprise you. Scientists have spent generations investigating the mysterious behaviour of matter and energy. Today, we are going to explore some of their most extraordinary discoveries.",
            "speed": 1.0,
            "mode": "fast",
            "volume_db": 0,
            "pause_ms": 1000
        },
        {
            "voice": "female",
            "text": "[gasp] Imagine a particle existing in two states at once! Quantum mechanics challenges everything we intuitively understand about reality.",
            "speed": 0.85,
            "mode": "quality",
            "volume_db": 2,
            "pause_ms": 1500
        },
        {
            "voice": "male",
            "text": "[clear throat] Welcome to Quantum Mind, where curiosity meets discovery. Let us begin our extraordinary journey into science!",
            "speed": 1.15,
            "mode": "fast",
            "volume_db": -2,
            "pause_ms": 500
        },
        {
            "voice": "male",
            "text": "Have you ever wondered how the universe really works? [chuckle] The answer might surprise you. Scientists have spent generations investigating the mysterious behaviour of matter and energy. Today, we are going to explore some of their most extraordinary discoveries.",
            "speed": 1.0,
            "mode": "fast",
            "volume_db": 0,
            "pause_ms": 1000
        },
        {
            "voice": "female",
            "text": "[gasp] Imagine a particle existing in two states at once! Quantum mechanics challenges everything we intuitively understand about reality.",
            "speed": 0.85,
            "mode": "quality",
            "volume_db": 2,
            "pause_ms": 1500
        },
        {
            "voice": "male",
            "text": "[clear throat] Welcome to Quantum Mind, where curiosity meets discovery. Let us begin our extraordinary journey into science!",
```

## english/studio.py

Multi-section narration: validate job, load model, generate sections, adjust audio and concatenate output.

Size: 9,234 bytes. SHA256: 2c91aa20635052acbd61a8d7a11993babb73df3f3868d5a2f696c0c26e20f5fa.

Source length: 394 lines.

Imports: import os; import argparse; import json; import time; import re; import subprocess; from pathlib import Path; import torch; import torchaudio; import numpy as np; from chatterbox.tts_turbo import ChatterboxTurboTTS

Lines 50-92: split_text(text, limit=MAX_CHARS). Split long text into bounded chunks while preserving expression tags. Calls: re.findall, any, ValueError, len, chunks.append, words[j - 1].rstrip('"\')').endswith, ' '.join, words[j - 1].rstrip.

Lines 97-131: adjust_speed(audio, speed). Use FFmpeg atempo for pitch-preserving speed changes. Calls: subprocess.run, np.frombuffer(result.stdout, dtype='<f4').copy, str, ValueError, audio.astype('<f4').tobytes, np.frombuffer, audio.astype.

## english/test.txt

Project text inventory or test input.

Size: 290 bytes. SHA256: dd951cefa803506e27c941b268e07e625db40f4d54b2fcba53935708587e6dfb.

Source length: 9 lines.

## english/test_all_expressions.py

Standalone engine experiment or regression script; inspect model calls and output below.

Size: 4,516 bytes. SHA256: c04d3afe69af0d6c8eafc3749de8bf89ad493605077b778e6806fec277fd42df.

Source length: 161 lines.

Imports: import time; import torch; import torchaudio; from pathlib import Path; from chatterbox.tts_turbo import ChatterboxTurboTTS

## english/test_clone.py

Standalone engine experiment or regression script; inspect model calls and output below.

Size: 1,737 bytes. SHA256: c2f4c92f4ffdb462a8199f60e4b074e615f96daad6aaf0af03fce1be7f45f1cd.

Source length: 72 lines.

Imports: import time; import torch; import torchaudio; from pathlib import Path; from chatterbox.tts_turbo import ChatterboxTurboTTS

## english/test_expressions.py

Standalone engine experiment or regression script; inspect model calls and output below.

Size: 2,406 bytes. SHA256: 349492be49995e1ce0c19f2773d46adc45e7594caf6629ac80c297f05487c4a6.

Source length: 96 lines.

Imports: import time; import torch; import torchaudio; from pathlib import Path; from chatterbox.tts_turbo import ChatterboxTurboTTS

## english/test_inference.py

Standalone engine experiment or regression script; inspect model calls and output below.

Size: 2,194 bytes. SHA256: 3098c4a8a316b1c202f8ef26403f293625c16b9d61611e564d5c3706500f7dc4.

Source length: 89 lines.

Imports: import time; import argparse; import torch; import torchaudio; from pathlib import Path; from chatterbox.tts_turbo import ChatterboxTurboTTS

## english/test_job.json

Narration test fixture containing section inputs and generation settings.

Size: 1,118 bytes. SHA256: 67541682dcc9a06991de3e974d0be39b3b292f2436ab2b7309e6f5ff4dbc73aa.

Source length: 28 lines.

```text
{
    "sections": [
        {
            "voice": "male",
            "text": "Have you ever wondered how the universe really works? [chuckle] The answer might surprise you. Scientists have spent generations investigating the mysterious behaviour of matter and energy. Today, we are going to explore some of their most extraordinary discoveries.",
            "speed": 1.0,
            "mode": "fast",
            "volume_db": 0,
            "pause_ms": 1000
        },
        {
            "voice": "female",
            "text": "[gasp] Imagine a particle existing in two states at once! Quantum mechanics challenges everything we intuitively understand about reality.",
            "speed": 0.85,
            "mode": "quality",
            "volume_db": 2,
            "pause_ms": 1500
        },
        {
            "voice": "male",
            "text": "[clear throat] Welcome to Quantum Mind, where curiosity meets discovery. Let us begin our extraordinary journey into science!",
            "speed": 1.15,
            "mode": "fast",
            "volume_db": -2,
            "pause_ms": 500
        }
    ]
}
```

## studio/start.sh

Original engine or Studio startup entry point.

Size: 613 bytes. SHA256: c0970b09fff97c863e6da3cb96fe21f25c48273a2d660f2ac5942de70ac2a529.

Source length: 28 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "======================================"
echo "       QM Voice Studio V5"
echo "======================================"

echo "Starting Telugu engine..."
./telugu/start.sh

echo "Starting English engine..."
./english/start.sh

echo "Checking Telugu GPU access..."
docker exec qm-voice-telugu-gpu nvidia-smi > /dev/null

echo "Checking English GPU access..."
docker exec qm-voice-english-gpu nvidia-smi > /dev/null

echo "Both GPU engines are ready."

echo "Starting QM Voice Studio..."
echo "http://127.0.0.1:8765"

exec python3 studio/web.py
```

## studio/stop.sh

Original engine or Studio shutdown entry point.

Size: 180 bytes. SHA256: 3e69c0ff5f611d4d693a8f7cdc585f35230e7ba95284e087b49e4fd4dd5dc3da.

Source length: 12 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "Stopping QM Voice Studio engines..."

./telugu/stop.sh
./english/stop.sh

echo "Both voice engines stopped."
```

## studio/web.py

Original host-side browser server and Docker-based job orchestration.

Size: 49,722 bytes. SHA256: d2fc2f252a925d5a4cfad8d7a02b03406607dd55e3109e7569478169eb0fe1fc.

Source length: 607 lines.

Imports: import argparse; import base64; import binascii; import io; import tempfile; import wave; import json; import math; import os; from pathlib import Path; import re; import shutil; import subprocess; import threading; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from urllib.parse import urlparse, parse_qs, urlencode; from uuid import uuid4

Lines 131-135: within(path, root). Check resolved path containment to constrain filesystem access. Calls: path.resolve, path.is_relative_to, ValueError.

Lines 144-147: check_language(value). Validate supported language identifier. Calls: ValueError, isinstance.

Lines 485-587: make_handler(app, port). Bind application instance to HTTP request handler. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, self.send_data, self.headers.get, urlparse, parse_qs, str, json.dumps(value, ensure_ascii=False).encode, path.stat, re.fullmatch, int, path.open, f.seek, self.valid_host, self.json, json.loads.

Lines 590-605: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, Studio, ThreadingHTTPServer, print, shutil.which, parser.error, make_handler, server.serve_forever, server.server_close, (args.workspace / language / 'studio.py').is_file, Path(__file__).resolve, Path.

Lines 151-163: __init__(self, workspace). Helper used by the enclosing component. Calls: workspace.resolve, within, self.jobs_dir.mkdir, self.output_dirs.values, threading.Lock, directory.mkdir.

Lines 165-179: root(self, value, language='telugu'). Resolve and validate voice root. Calls: check_language, within, ValueError, p.is_dir, isinstance, value.strip, p.is_relative_to, (self.workspace / 'voices' / other).resolve.

Lines 181-195: profile(self, root, voice, language='telugu'). Resolve a voice profile and its reference files. Calls: check_language, within, Path(voice).is_absolute, ValueError, wav.is_file, isinstance, Path, txt.is_file, txt.read_text(encoding='utf-8').strip, txt.read_text.

Lines 197-212: voices(self, root, language='telugu'). Enumerate available voice profiles. Calls: check_language, set, sorted, folder.relative_to(root).as_posix, self.profile, found.append, root.rglob, folder.relative_to.

Lines 214-218: profile_details(self, root, voice, language='telugu'). Return metadata for a selected profile. Calls: self.profile, within, txt.is_file, txt.read_text.

Lines 221-236: validate_wav(raw). Validate reference WAV properties. Calls: wave.open, w.getnframes, w.readframes, ValueError, io.BytesIO, len, any, w.getnchannels, w.getsampwidth, w.getframerate, w.getcomptype.

Lines 238-280: extract_clip(self, stream, size, start, duration, language='telugu'). Use FFmpeg to extract a reference clip from uploaded media. Calls: within, temp_root.mkdir, check_language, ValueError, tempfile.TemporaryDirectory, Path, dest.read_bytes, self.validate_wav, math.isfinite, RuntimeError, source.open, str, self.container_path, subprocess.run, stream.read, out.write, len, dest.is_file.

Lines 282-371: save_profile(self, data). Validate and persist reference profile, with backup handling. Calls: check_language, self.root, data.get, ValueError, any, self.validate_wav, list, folder.mkdir, root.is_relative_to, library.resolve, isinstance, folder.resolve, folder.is_relative_to, len, transcript.strip, base64.b64decode, RuntimeError, dict.fromkeys.

Lines 373-374: container_path(self, path). Helper used by the enclosing component. Calls: within(path, self.workspace).relative_to(self.workspace).as_posix, within(path, self.workspace).relative_to, within.

Lines 376-403: submit(self, data). Validate incoming job and schedule generation. Calls: check_language, self.root, threading.Thread(target=self.run, args=(ident, root, job, output, language), daemon=True).start, data.get, ValueError, self.profile, clean.append, job.write_text, dict, isinstance, float, RuntimeError, uuid4, json.dumps, threading.Thread, len, text.strip, pause.is_integer.

Lines 405-413: history_detail(self, ident). Read stored job metadata. Calls: within, json.loads, re.fullmatch, ValueError, path.read_text, any, check_language, data.get, isinstance, len, s.get.

Lines 415-433: history_audio(self, ident). Resolve stored audio for a job. Calls: self.history_detail, within, self.jobs.get(ident, {}).get, ValueError, path.is_file, wave.open, w.getnframes, w.setpos, str, len, self.jobs.get, w.getnchannels, w.getsampwidth, w.getframerate, w.readframes.

Lines 435-456: history(self, language=None). Enumerate persisted job history. Calls: sorted, check_language, self.jobs_dir.glob, self.history_detail, result.append, self.jobs.get(ident, {}).get, p.stat, self.history_audio, len, self.jobs.get, path.stat.

Lines 458-482: run(self, ident, root, job, output, language='telugu'). Execute generation and update job status/output. Calls: update, self.jobs[ident].update, check_language, self.container_path, subprocess.Popen, proc.wait, RuntimeError, append, output.is_file, str.

Lines 459-461: update(**kw). Update job state. Calls: self.jobs[ident].update.

Lines 462-464: append(line). Append job log text. Calls: .

Lines 488-495: send_data(self, status, data, ctype). Write HTTP response with status, content type and length. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, str, len.

Lines 496-497: json(self, status, value). Serialize response as JSON. Calls: self.send_data, json.dumps(value, ensure_ascii=False).encode, json.dumps.

Lines 498-519: audio(self, path). Serve WAV audio. Calls: self.headers.get, self.send_response, self.send_header, self.end_headers, path.stat, re.fullmatch, int, str, path.open, f.seek, min, f.read, self.wfile.write, len.

Lines 520-521: valid_host(self). Check request Host header. Calls: self.headers.get.

Lines 522-557: do_GET(self). Dispatch HTTP GET paths. Calls: urlparse, parse_qs, self.valid_host, self.json, re.fullmatch, self.send_data, check_language, app.root, self.audio, m.groups, HTML.encode, app.profile_details, app.profile, q.get, dict, within, root.relative_to(app.workspace).as_posix, app.voices.

Lines 558-586: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: urlparse, self.json, int, json.loads, self.valid_host, self.headers.get, parse_qs, check_language, app.extract_clip, self.send_response, self.send_header, self.end_headers, self.wfile.write, ValueError, self.rfile.read, float, str, app.save_profile.

Embedded browser code: HTML defines controls, CSS styles the interface, JavaScript sends requests and updates job status. Named JavaScript functions: api, showError, updateSelect, renumber, addSection, configureSection, languageLabels, syncControls, applyLibrary, refresh, switchLanguage, managerStatus, clearManager, currentRoot, clipStatus, invalidateClip, clipControls, readSections, setBusy, historyStatus, refreshHistory, poll.

## studio/web_v1.py

Historical web server snapshot; retained to show UI and backend evolution.

Size: 18,261 bytes. SHA256: 214dc0ec9305891e2ff06e352fd39634b659145e212bf8a3cb58ab9bf9212d7a.

Source length: 231 lines.

Imports: import argparse; import json; import math; import os; from pathlib import Path; import re; import shutil; import subprocess; import threading; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from urllib.parse import urlparse, parse_qs, urlencode; from uuid import uuid4

Lines 39-43: within(path, root). Check resolved path containment to constrain filesystem access. Calls: path.resolve, path.is_relative_to, ValueError.

Lines 144-212: make_handler(app, port). Bind application instance to HTTP request handler. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, self.send_data, self.headers.get, urlparse, parse_qs, str, json.dumps(value, ensure_ascii=False).encode, path.stat, re.fullmatch, int, path.open, f.seek, self.valid_host, self.json, json.loads.

Lines 215-229: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, Studio, ThreadingHTTPServer, print, (args.workspace / 'telugu/studio.py').is_file, parser.error, shutil.which, make_handler, server.serve_forever, server.server_close, Path(__file__).resolve, Path.

Lines 47-55: __init__(self, workspace). Helper used by the enclosing component. Calls: workspace.resolve, within, self.jobs_dir.mkdir, self.output_dir.mkdir, threading.Lock.

Lines 57-63: root(self, value). Resolve and validate voice root. Calls: within, ValueError, p.is_dir, isinstance, value.strip.

Lines 65-75: profile(self, root, voice). Resolve a voice profile and its reference files. Calls: within, Path(voice).is_absolute, ValueError, wav.is_file, isinstance, txt.is_file, txt.read_text(encoding='utf-8').strip, Path, txt.read_text.

Lines 77-86: voices(self, root). Enumerate available voice profiles. Calls: root.rglob, sorted, txt.parent.relative_to(root).as_posix, set, self.profile, found.append, txt.parent.relative_to.

Lines 88-89: container_path(self, path). Helper used by the enclosing component. Calls: within(path, self.workspace).relative_to(self.workspace).as_posix, within(path, self.workspace).relative_to, within.

Lines 91-117: submit(self, data). Validate incoming job and schedule generation. Calls: self.root, threading.Thread(target=self.run, args=(ident, root, job, output), daemon=True).start, ValueError, self.profile, clean.append, job.write_text, dict, isinstance, float, RuntimeError, uuid4, json.dumps, threading.Thread, len, text.strip, pause.is_integer, str, int.

Lines 119-141: run(self, ident, root, job, output). Execute generation and update job status/output. Calls: update, self.jobs[ident].update, self.container_path, subprocess.Popen, proc.wait, RuntimeError, append, output.is_file, str.

Lines 120-122: update(**kw). Update job state. Calls: self.jobs[ident].update.

Lines 123-125: append(line). Append job log text. Calls: .

Lines 147-154: send_data(self, status, data, ctype). Write HTTP response with status, content type and length. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, str, len.

Lines 155-156: json(self, status, value). Serialize response as JSON. Calls: self.send_data, json.dumps(value, ensure_ascii=False).encode, json.dumps.

Lines 157-178: audio(self, path). Serve WAV audio. Calls: self.headers.get, self.send_response, self.send_header, self.end_headers, path.stat, re.fullmatch, int, str, path.open, f.seek, min, f.read, self.wfile.write, len.

Lines 179-180: valid_host(self). Check request Host header. Calls: self.headers.get.

Lines 181-200: do_GET(self). Dispatch HTTP GET paths. Calls: urlparse, parse_qs, self.valid_host, self.json, re.fullmatch, self.send_data, app.root, self.audio, m.groups, HTML.encode, app.profile, dict, within, q.get, root.relative_to(app.workspace).as_posix, app.voices, app.jobs.get, str.

Lines 201-211: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: self.json, int, json.loads, self.valid_host, self.headers.get, ValueError, self.rfile.read, app.submit, str.

Embedded browser code: HTML defines controls, CSS styles the interface, JavaScript sends requests and updates job status. Named JavaScript functions: api, showError, updateSelect, renumber, addSection, refresh, readSections, setBusy, poll.

## studio/web_v2.py

Historical web server snapshot; retained to show UI and backend evolution.

Size: 28,131 bytes. SHA256: e2d599278368864c59b659518e3f040eb2f2fb36004511939462077c878b4544.

Source length: 342 lines.

Imports: import argparse; import base64; import binascii; import io; import tempfile; import wave; import json; import math; import os; from pathlib import Path; import re; import shutil; import subprocess; import threading; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from urllib.parse import urlparse, parse_qs, urlencode; from uuid import uuid4

Lines 51-55: within(path, root). Check resolved path containment to constrain filesystem access. Calls: path.resolve, path.is_relative_to, ValueError.

Lines 251-323: make_handler(app, port). Bind application instance to HTTP request handler. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, self.send_data, self.headers.get, urlparse, parse_qs, str, json.dumps(value, ensure_ascii=False).encode, path.stat, re.fullmatch, int, path.open, f.seek, self.valid_host, self.json, json.loads.

Lines 326-340: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, Studio, ThreadingHTTPServer, print, (args.workspace / 'telugu/studio.py').is_file, parser.error, shutil.which, make_handler, server.serve_forever, server.server_close, Path(__file__).resolve, Path.

Lines 59-67: __init__(self, workspace). Helper used by the enclosing component. Calls: workspace.resolve, within, self.jobs_dir.mkdir, self.output_dir.mkdir, threading.Lock.

Lines 69-75: root(self, value). Resolve and validate voice root. Calls: within, ValueError, p.is_dir, isinstance, value.strip.

Lines 77-87: profile(self, root, voice). Resolve a voice profile and its reference files. Calls: within, Path(voice).is_absolute, ValueError, wav.is_file, isinstance, txt.is_file, txt.read_text(encoding='utf-8').strip, Path, txt.read_text.

Lines 89-98: voices(self, root). Enumerate available voice profiles. Calls: root.rglob, sorted, txt.parent.relative_to(root).as_posix, set, self.profile, found.append, txt.parent.relative_to.

Lines 100-103: profile_details(self, root, voice). Return metadata for a selected profile. Calls: self.profile, within, within(folder / 'reference.txt', root).read_text.

Lines 106-121: validate_wav(raw). Validate reference WAV properties. Calls: wave.open, w.getnframes, w.readframes, ValueError, io.BytesIO, len, any, w.getnchannels, w.getsampwidth, w.getframerate, w.getcomptype.

Lines 123-192: save_profile(self, data). Validate and persist reference profile, with backup handling. Calls: self.root, data.get, ValueError, any, self.validate_wav, list, folder.mkdir, root.is_relative_to, library.resolve, isinstance, folder.resolve, folder.is_relative_to, base64.b64decode, len, RuntimeError, dict.fromkeys, within, backup.mkdir.

Lines 194-195: container_path(self, path). Helper used by the enclosing component. Calls: within(path, self.workspace).relative_to(self.workspace).as_posix, within(path, self.workspace).relative_to, within.

Lines 197-223: submit(self, data). Validate incoming job and schedule generation. Calls: self.root, threading.Thread(target=self.run, args=(ident, root, job, output), daemon=True).start, ValueError, self.profile, clean.append, job.write_text, dict, isinstance, float, RuntimeError, uuid4, json.dumps, threading.Thread, len, text.strip, pause.is_integer, str, int.

Lines 225-248: run(self, ident, root, job, output). Execute generation and update job status/output. Calls: update, self.jobs[ident].update, self.container_path, subprocess.Popen, proc.wait, RuntimeError, append, output.is_file, str.

Lines 226-228: update(**kw). Update job state. Calls: self.jobs[ident].update.

Lines 229-231: append(line). Append job log text. Calls: .

Lines 254-261: send_data(self, status, data, ctype). Write HTTP response with status, content type and length. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, str, len.

Lines 262-263: json(self, status, value). Serialize response as JSON. Calls: self.send_data, json.dumps(value, ensure_ascii=False).encode, json.dumps.

Lines 264-285: audio(self, path). Serve WAV audio. Calls: self.headers.get, self.send_response, self.send_header, self.end_headers, path.stat, re.fullmatch, int, str, path.open, f.seek, min, f.read, self.wfile.write, len.

Lines 286-287: valid_host(self). Check request Host header. Calls: self.headers.get.

Lines 288-309: do_GET(self). Dispatch HTTP GET paths. Calls: urlparse, parse_qs, self.valid_host, self.json, re.fullmatch, self.send_data, app.root, self.audio, m.groups, HTML.encode, app.profile_details, app.profile, dict, within, q.get, root.relative_to(app.workspace).as_posix, app.voices, app.jobs.get.

Lines 310-322: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: self.json, int, json.loads, self.valid_host, self.headers.get, ValueError, self.rfile.read, app.save_profile, app.submit, str.

Embedded browser code: HTML defines controls, CSS styles the interface, JavaScript sends requests and updates job status. Named JavaScript functions: api, showError, updateSelect, renumber, addSection, refresh, managerStatus, clearManager, currentRoot, readSections, setBusy, poll.

## studio/web_v3.py

Historical web server snapshot; retained to show UI and backend evolution.

Size: 34,831 bytes. SHA256: a98ab62c1d79831f1cc8c4d1aff7c7dd50fbf6a8467966e63a39a0233c7ba58a.

Source length: 405 lines.

Imports: import argparse; import base64; import binascii; import io; import tempfile; import wave; import json; import math; import os; from pathlib import Path; import re; import shutil; import subprocess; import threading; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from urllib.parse import urlparse, parse_qs, urlencode; from uuid import uuid4

Lines 56-60: within(path, root). Check resolved path containment to constrain filesystem access. Calls: path.resolve, path.is_relative_to, ValueError.

Lines 299-386: make_handler(app, port). Bind application instance to HTTP request handler. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, self.send_data, self.headers.get, urlparse, parse_qs, str, json.dumps(value, ensure_ascii=False).encode, path.stat, re.fullmatch, int, path.open, f.seek, self.valid_host, self.json, json.loads.

Lines 389-403: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, Studio, ThreadingHTTPServer, print, (args.workspace / 'telugu/studio.py').is_file, parser.error, shutil.which, make_handler, server.serve_forever, server.server_close, Path(__file__).resolve, Path.

Lines 64-72: __init__(self, workspace). Helper used by the enclosing component. Calls: workspace.resolve, within, self.jobs_dir.mkdir, self.output_dir.mkdir, threading.Lock.

Lines 74-80: root(self, value). Resolve and validate voice root. Calls: within, ValueError, p.is_dir, isinstance, value.strip.

Lines 82-92: profile(self, root, voice). Resolve a voice profile and its reference files. Calls: within, Path(voice).is_absolute, ValueError, wav.is_file, isinstance, txt.is_file, txt.read_text(encoding='utf-8').strip, Path, txt.read_text.

Lines 94-103: voices(self, root). Enumerate available voice profiles. Calls: root.rglob, sorted, txt.parent.relative_to(root).as_posix, set, self.profile, found.append, txt.parent.relative_to.

Lines 105-108: profile_details(self, root, voice). Return metadata for a selected profile. Calls: self.profile, within, within(folder / 'reference.txt', root).read_text.

Lines 111-126: validate_wav(raw). Validate reference WAV properties. Calls: wave.open, w.getnframes, w.readframes, ValueError, io.BytesIO, len, any, w.getnchannels, w.getsampwidth, w.getframerate, w.getcomptype.

Lines 128-169: extract_clip(self, stream, size, start, duration). Use FFmpeg to extract a reference clip from uploaded media. Calls: within, temp_root.mkdir, ValueError, tempfile.TemporaryDirectory, Path, dest.read_bytes, self.validate_wav, math.isfinite, RuntimeError, source.open, str, self.container_path, subprocess.run, stream.read, out.write, len, dest.is_file, min.

Lines 171-240: save_profile(self, data). Validate and persist reference profile, with backup handling. Calls: self.root, data.get, ValueError, any, self.validate_wav, list, folder.mkdir, root.is_relative_to, library.resolve, isinstance, folder.resolve, folder.is_relative_to, base64.b64decode, len, RuntimeError, dict.fromkeys, within, backup.mkdir.

Lines 242-243: container_path(self, path). Helper used by the enclosing component. Calls: within(path, self.workspace).relative_to(self.workspace).as_posix, within(path, self.workspace).relative_to, within.

Lines 245-271: submit(self, data). Validate incoming job and schedule generation. Calls: self.root, threading.Thread(target=self.run, args=(ident, root, job, output), daemon=True).start, ValueError, self.profile, clean.append, job.write_text, dict, isinstance, float, RuntimeError, uuid4, json.dumps, threading.Thread, len, text.strip, pause.is_integer, str, int.

Lines 273-296: run(self, ident, root, job, output). Execute generation and update job status/output. Calls: update, self.jobs[ident].update, self.container_path, subprocess.Popen, proc.wait, RuntimeError, append, output.is_file, str.

Lines 274-276: update(**kw). Update job state. Calls: self.jobs[ident].update.

Lines 277-279: append(line). Append job log text. Calls: .

Lines 302-309: send_data(self, status, data, ctype). Write HTTP response with status, content type and length. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, str, len.

Lines 310-311: json(self, status, value). Serialize response as JSON. Calls: self.send_data, json.dumps(value, ensure_ascii=False).encode, json.dumps.

Lines 312-333: audio(self, path). Serve WAV audio. Calls: self.headers.get, self.send_response, self.send_header, self.end_headers, path.stat, re.fullmatch, int, str, path.open, f.seek, min, f.read, self.wfile.write, len.

Lines 334-335: valid_host(self). Check request Host header. Calls: self.headers.get.

Lines 336-357: do_GET(self). Dispatch HTTP GET paths. Calls: urlparse, parse_qs, self.valid_host, self.json, re.fullmatch, self.send_data, app.root, self.audio, m.groups, HTML.encode, app.profile_details, app.profile, dict, within, q.get, root.relative_to(app.workspace).as_posix, app.voices, app.jobs.get.

Lines 358-385: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: urlparse, self.json, int, json.loads, self.valid_host, self.headers.get, parse_qs, app.extract_clip, self.send_response, self.send_header, self.end_headers, self.wfile.write, ValueError, self.rfile.read, float, str, app.save_profile, app.submit.

Embedded browser code: HTML defines controls, CSS styles the interface, JavaScript sends requests and updates job status. Named JavaScript functions: api, showError, updateSelect, renumber, addSection, refresh, managerStatus, clearManager, currentRoot, clipStatus, invalidateClip, clipControls, readSections, setBusy, poll.

## studio/web_v4.py

Historical web server snapshot; retained to show UI and backend evolution.

Size: 41,000 bytes. SHA256: 9360d37c61730d48491fa5c3e7d74d894e66ab0c868e4d6fcc661f1d63463f11.

Source length: 470 lines.

Imports: import argparse; import base64; import binascii; import io; import tempfile; import wave; import json; import math; import os; from pathlib import Path; import re; import shutil; import subprocess; import threading; from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer; from urllib.parse import urlparse, parse_qs, urlencode; from uuid import uuid4

Lines 65-69: within(path, root). Check resolved path containment to constrain filesystem access. Calls: path.resolve, path.is_relative_to, ValueError.

Lines 356-451: make_handler(app, port). Bind application instance to HTTP request handler. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, self.send_data, self.headers.get, urlparse, parse_qs, str, json.dumps(value, ensure_ascii=False).encode, path.stat, re.fullmatch, int, path.open, f.seek, self.valid_host, self.json, json.loads.

Lines 454-468: main(). Parse startup arguments and initialize execution. Calls: argparse.ArgumentParser, parser.add_argument, parser.parse_args, Studio, ThreadingHTTPServer, print, (args.workspace / 'telugu/studio.py').is_file, parser.error, shutil.which, make_handler, server.serve_forever, server.server_close, Path(__file__).resolve, Path.

Lines 73-81: __init__(self, workspace). Helper used by the enclosing component. Calls: workspace.resolve, within, self.jobs_dir.mkdir, self.output_dir.mkdir, threading.Lock.

Lines 83-89: root(self, value). Resolve and validate voice root. Calls: within, ValueError, p.is_dir, isinstance, value.strip.

Lines 91-101: profile(self, root, voice). Resolve a voice profile and its reference files. Calls: within, Path(voice).is_absolute, ValueError, wav.is_file, isinstance, txt.is_file, txt.read_text(encoding='utf-8').strip, Path, txt.read_text.

Lines 103-112: voices(self, root). Enumerate available voice profiles. Calls: root.rglob, sorted, txt.parent.relative_to(root).as_posix, set, self.profile, found.append, txt.parent.relative_to.

Lines 114-117: profile_details(self, root, voice). Return metadata for a selected profile. Calls: self.profile, within, within(folder / 'reference.txt', root).read_text.

Lines 120-135: validate_wav(raw). Validate reference WAV properties. Calls: wave.open, w.getnframes, w.readframes, ValueError, io.BytesIO, len, any, w.getnchannels, w.getsampwidth, w.getframerate, w.getcomptype.

Lines 137-178: extract_clip(self, stream, size, start, duration). Use FFmpeg to extract a reference clip from uploaded media. Calls: within, temp_root.mkdir, ValueError, tempfile.TemporaryDirectory, Path, dest.read_bytes, self.validate_wav, math.isfinite, RuntimeError, source.open, str, self.container_path, subprocess.run, stream.read, out.write, len, dest.is_file, min.

Lines 180-249: save_profile(self, data). Validate and persist reference profile, with backup handling. Calls: self.root, data.get, ValueError, any, self.validate_wav, list, folder.mkdir, root.is_relative_to, library.resolve, isinstance, folder.resolve, folder.is_relative_to, base64.b64decode, len, RuntimeError, dict.fromkeys, within, backup.mkdir.

Lines 251-252: container_path(self, path). Helper used by the enclosing component. Calls: within(path, self.workspace).relative_to(self.workspace).as_posix, within(path, self.workspace).relative_to, within.

Lines 254-280: submit(self, data). Validate incoming job and schedule generation. Calls: self.root, threading.Thread(target=self.run, args=(ident, root, job, output), daemon=True).start, ValueError, self.profile, clean.append, job.write_text, dict, isinstance, float, RuntimeError, uuid4, json.dumps, threading.Thread, len, text.strip, pause.is_integer, str, int.

Lines 282-290: history_detail(self, ident). Read stored job metadata. Calls: within, json.loads, re.fullmatch, ValueError, path.read_text, any, data.get, isinstance, len, s.get.

Lines 292-309: history_audio(self, ident). Resolve stored audio for a job. Calls: self.history_detail, within, self.jobs.get(ident, {}).get, ValueError, path.is_file, wave.open, w.getnframes, w.setpos, str, len, self.jobs.get, w.getnchannels, w.getsampwidth, w.getframerate, w.readframes.

Lines 311-328: history(self). Enumerate persisted job history. Calls: sorted, self.jobs_dir.glob, self.history_detail, result.append, self.jobs.get(ident, {}).get, p.stat, self.history_audio, len, self.jobs.get, path.stat.

Lines 330-353: run(self, ident, root, job, output). Execute generation and update job status/output. Calls: update, self.jobs[ident].update, self.container_path, subprocess.Popen, proc.wait, RuntimeError, append, output.is_file, str.

Lines 331-333: update(**kw). Update job state. Calls: self.jobs[ident].update.

Lines 334-336: append(line). Append job log text. Calls: .

Lines 359-366: send_data(self, status, data, ctype). Write HTTP response with status, content type and length. Calls: self.send_response, self.send_header, self.end_headers, self.wfile.write, str, len.

Lines 367-368: json(self, status, value). Serialize response as JSON. Calls: self.send_data, json.dumps(value, ensure_ascii=False).encode, json.dumps.

Lines 369-390: audio(self, path). Serve WAV audio. Calls: self.headers.get, self.send_response, self.send_header, self.end_headers, path.stat, re.fullmatch, int, str, path.open, f.seek, min, f.read, self.wfile.write, len.

Lines 391-392: valid_host(self). Check request Host header. Calls: self.headers.get.

Lines 393-422: do_GET(self). Dispatch HTTP GET paths. Calls: urlparse, parse_qs, self.valid_host, self.json, re.fullmatch, self.send_data, app.root, self.audio, m.groups, HTML.encode, app.profile_details, app.profile, dict, within, q.get, root.relative_to(app.workspace).as_posix, app.voices, app.history.

Lines 423-450: do_POST(self). Dispatch HTTP POST paths and validate request. Calls: urlparse, self.json, int, json.loads, self.valid_host, self.headers.get, parse_qs, app.extract_clip, self.send_response, self.send_header, self.end_headers, self.wfile.write, ValueError, self.rfile.read, float, str, app.save_profile, app.submit.

Embedded browser code: HTML defines controls, CSS styles the interface, JavaScript sends requests and updates job status. Named JavaScript functions: api, showError, updateSelect, renumber, addSection, refresh, managerStatus, clearManager, currentRoot, clipStatus, invalidateClip, clipControls, readSections, setBusy, historyStatus, refreshHistory, poll.

## telugu/constraints.txt

Dependency version constraints or frozen package inventory for reproducible environments.

Size: 74 bytes. SHA256: b380759fefe85ee2ece1eaea8023d67a6bc5940abbb55fbd1db13a76259f7cd1.

Source length: 4 lines.

## telugu/generate.py

Single-reference CLI inference: resolve voice profile, configure device/model, synthesize text and write audio.

Size: 3,957 bytes. SHA256: d93b6e38cc7c063f4cf6b69cbb882720cfbf9ec6927875cd00dbed703ebf180e.

Source length: 149 lines.

Imports: import os; import argparse; import time; import torch; import numpy as np; import soundfile as sf; from pathlib import Path; from transformers import AutoModel

Lines 35-40: find_reference(folder). Find reference audio in profile folder. Calls: audio.is_file.

Lines 72-74: eager_compile(*args, **kwargs). Wrap torch.compile with eager backend for compatibility. Calls: original_compile.

Lines 101-104: configured_infer(*infer_args, **kwargs). Apply configured inference step count. Calls: original_infer.

## telugu/start.sh

Original engine or Studio startup entry point.

Size: 45 bytes. SHA256: 8a6c7bf823f2dafa284420b38e266d4476c39d3eda27a306698e4cc741fe4cc8.

Source length: 2 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/bin/bash
docker start qm-voice-telugu-gpu
```

## telugu/stop.sh

Original engine or Studio shutdown entry point.

Size: 44 bytes. SHA256: 57d2f263148e4042d014f1a4a83875ab232ed9edda38e1a426caf5742730b31d.

Source length: 2 lines.

Code landmarks (actual source lines; read in order):

Execution excerpt:

```text
#!/bin/bash
docker stop qm-voice-telugu-gpu
```

## telugu/studio.py

Multi-section narration: validate job, load model, generate sections, adjust audio and concatenate output.

Size: 5,659 bytes. SHA256: 2b966c990a9d57bdbfb878827303fcd3ba6dbf3f67e9ab3a6f31f3a803e8524a.

Source length: 215 lines.

Imports: import os; import argparse; import json; import time; from pathlib import Path; import torch; import numpy as np; import soundfile as sf; from transformers import AutoModel

Lines 99-101: eager_compile(*a, **kw). Wrap torch.compile with eager backend for compatibility. Calls: original_compile.

Lines 132-135: configured_infer(*a, **kw). Apply configured inference step count. Calls: original_infer.

## telugu/test.txt

Project text inventory or test input.

Size: 470 bytes. SHA256: 70525f04be11ee88a40728cb8c60ddd727d06c802fe49e56ab859c03151bc1fb.

Source length: 1 lines.

## telugu/test_job.json

Narration test fixture containing section inputs and generation settings.

Size: 726 bytes. SHA256: 7d92806c3c204278f393290d9221312aba79f7f67bfe9590e17fe6245337336c.

Source length: 18 lines.

```text
{
  "sections": [
    {
      "voice": "male",
      "speed": 1.15,
      "mode": "fast",
      "pause_ms": 500,
      "text": "అందరికీ నమస్కారం. మన క్వాంటమ్ మైండ్ ఛానల్‌కు స్వాగతం."
    },
    {
      "voice": "male",
      "speed": 0.85,
      "mode": "fast",
      "pause_ms": 0,
      "text": "ఈరోజు మనం కృత్రిమ మేధస్సు గురించి తెలుసుకుందాం. ఆధునిక సాంకేతిక పరిజ్ఞానం మన జీవితాలను ఎలా మారుస్తుందో ఇప్పుడు చూద్దాం."
    }
  ]
}
```

## telugu/volume_test_job.json

Narration test fixture containing section inputs and generation settings.

Size: 775 bytes. SHA256: c39f1bdca3de188a26dd4afcfc918abc1c2dab054fa83d15da034422effcfaa7.

Source length: 20 lines.

```text
{
  "sections": [
    {
      "voice": "male",
      "speed": 1.15,
      "mode": "fast",
      "pause_ms": 500,
      "text": "అందరికీ నమస్కారం. మన క్వాంటమ్ మైండ్ ఛానల్‌కు స్వాగతం.",
      "volume_db": 3.0
    },
    {
      "voice": "male",
      "speed": 0.85,
      "mode": "fast",
      "pause_ms": 0,
      "text": "ఈరోజు మనం కృత్రిమ మేధస్సు గురించి తెలుసుకుందాం. ఆధునిక సాంకేతిక పరిజ్ఞానం మన జీవితాలను ఎలా మారుస్తుందో ఇప్పుడు చూద్దాం.",
      "volume_db": -2.0
    }
  ]
}
```
