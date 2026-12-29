# Volume 1 | Architecture and engineering

Source baseline: main and RELEASE-1, uploaded Git snapshots; Dev3 commit 4a05958.

## Project objective

A local browser-based narration application integrating two pretrained speech synthesis engines. The project authors built orchestration, profile management, audio processing, model management and deployment; they did not train Chatterbox Turbo or IndicF5.

## Development history

The supplied Git history records initial commit 17918ff, V4 da4a439, V5 ffef7d2, cross-platform baseline 8cbce9c, installers 8c53c7c, Dev2 6596764 and Dev3 4a05958. The main branch is the original host-side implementation; RELEASE-1 includes the original files and the nested portable bundle.

## Architecture

Browser -> loopback HTTP port 8770 -> Studio container -> private engine HTTP API -> engine subprocess -> pretrained model -> WAV -> Studio -> browser. The host launcher owns Docker lifecycle; Studio does not need the Docker socket. English and Telugu are separate dependency environments. A mixed job groups contiguous sections by language, invokes engines sequentially and assembles audio. This is not a single bilingual neural model.

## Original versus portable

Original studio/web.py invokes Docker from a host Python server. Portable portable-v2/source/studio/web_container.py uses HTTP instead. The private adapter engine_api.py accepts JSON and invokes studio.py using the same Python executable. The separation makes the browser interface portable and avoids exposing Docker administration to the web process.

## Request lifecycle

The UI gathers language, voice, text, speed, volume and pause settings. Studio validates the request, records a job and runs generation in a worker. Engine API checks content type, request size (1 MiB), section count (1–100), voice path containment and a nonblocking lock. It creates a temporary job JSON and invokes the engine with a 1,800-second timeout. WAV output must be mono, 16-bit, 24 kHz and nonempty; response size is limited to 256 MiB. Temporary files are removed on context exit. HTTP 409 means busy; 504 means timeout; 500 means generation failed.

## Concurrency and resources

A host flock prevents simultaneous runtime launch or installation. The Studio job gate and per-engine lock prevent conflicting inference. Separate subprocesses release their process-owned GPU allocations on exit. This trades repeated model loading for bounded resource use. Health checks establish server readiness, not successful synthesis.

## Data and security

Model and engine source mounts are read-only during inference. User workspace is persistent and writable where required. Loopback exposure and internal Docker networking limit access; they do not constitute a complete multi-user authentication system. Path resolution and containment checks reduce traversal risk. Hugging Face token is required for missing gated Telugu models and is passed temporarily. Docker group membership is root-equivalent. Speaker permission is essential.

## Reproducibility

Engine Dockerfile pins a base image and installs version-locked Python packages, with separate PyTorch CUDA wheels. Model manager downloads pinned revisions and verifies SHA256. A hash detects mismatch against the recorded baseline; it does not prove publisher authenticity. Existing model stores are reused only when valid. The Dev3 build extracts the verified Dev1 payload, applies the updated runtime preparation and Studio Dockerfile, regenerates checksums and packages the executable.

## Dev3 upgrade and recovery

install-runtime.sh stages new application files, preserves previous application/settings/launcher, and retains a rollback image tag. Controlled failure restores the old files and tag. This is not a guarantee against power loss or SIGKILL. Windows setup stages its own files in a separate directory and publishes shortcuts after runtime preparation. The source registers a RunOnce continuation for explicit exit 3010; it has not been validated on Windows.

## Evidence and limitations

Uploaded validation logs record LabLap runtime and installation tests. The later Windows acceptance report confirms installation after exiting Studio and nine runtime checks; restart was deferred. No graphical uninstaller is present. Clean Windows prerequisite setup, native restart continuation, changed-image rollback and macOS inference are not established by this archive. Commercial model licensing remains unresolved. Do not present this as a production-certified system.

## LabLap environment

The supplied system snapshot reports Docker 29.1.3, Buildx 0.30.1, approximately 30 GiB usable RAM, Quadro P2000 with 4096 MiB VRAM and driver 580.196.07. nvidia-smi CUDA 13.0 denotes driver capability, not the installed PyTorch wheel version. Engine images are qm-chatterbox-turbo:bundle-v1 and qm-indicf5:bundle-v1; Studio Dev3 is qm-studio:portable-v2-dev3.
