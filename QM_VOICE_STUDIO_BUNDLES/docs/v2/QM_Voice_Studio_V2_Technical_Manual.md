# QM Voice Studio V2 | Technical manual

Portable V2 dev1 / Linux 0.2.0 Beta 2  •  Architecture, maintenance and verification

# 01 | Architecture and release baseline
QM Voice Studio V2 is a local speech narration and voice-reference application. The frozen baseline is the common portable-v2 dev1 payload and Linux 0.2.0 Beta 2, dated 27 December 2026. Windows and macOS are development builds, not accepted releases. The application generates English or Telugu speech, or assembles sections in both languages. It is not a single multilingual voice model.
## Runtime topology
```
Browser (127.0.0.1:8770)
        | loopback published port
Studio: qm-studio:portable-v2
        | private internal Docker network
        +--> qm-english:8001  Chatterbox Turbo
        +--> qm-telugu:8002   IndicF5
```
Studio manages the interface, job validation, media extraction, profiles, history and assembly. The host launcher starts and supervises the containers. English or Telugu edition is designed to run Studio plus one engine; Mixed uses three. The host runs orchestration, not the speech models. Studio does not mount the Docker socket. The engine network is internal; Studio also joins a separate front network that is not an enforced internet air gap.
## Accepted release artifacts
| Artifact | Bytes | Evidence |
| --- | --- | --- |
| Common dev1 tar.gz | 155,140 | SHA-256 verified |
| Linux 0.2.0 beta2 DEB | 146,618 | User acceptance 10/10 |
| Windows dev Setup.exe | 353,919 | NSIS 3.10 compiled |
| macOS Dev tar.gz | 162,665 | Archive verified |
Checksums prove consistency with the captured files, not publisher authenticity. Do not describe the Windows or Mac build as natively tested. No installer signatures or notarization are provided.
## Development machine
Ubuntu AMD64; Intel i7-8850H, 32 GB RAM, NVIDIA Quadro P2000 (4031 MiB total). Auto mode measured 3980 MiB free and passed both CUDA tensor probes. Final consolidation: 23.49 GB Docker images, 720 MB build cache, 0 containers, 0 volumes, 563 GiB available. These are machine-specific measurements, not guaranteed installation sizes.
# 02 | Model and runtime baseline
| Component | English | Telugu |
| --- | --- | --- |
| Model | Chatterbox Turbo | IndicF5 + Vocos |
| Image | qm-chatterbox-turbo:bundle-v1 | qm-indicf5:bundle-v1 |
| Python | 3.11.18 | 3.10.22 |
| uv | 0.13.17 | 0.13.15 |
| Virtualenv | /opt/chatterbox | /opt/indicf5 |
| Torch / TorchAudio | 2.6.0+cu124 | 2.6.0+cu124 |
Both engines use the pinned AMD64 Ubuntu 24.04 base and captured dependency locks. Studio uses Ubuntu 24.04, Python 3 standard library and FFmpeg. The AMD64 images support CPU as well as CUDA; the Mac ARM64 path is provisional and uses CPU wheels, not the AMD64 CUDA wheels.
## Model revisions
```
ResembleAI/chatterbox-turbo
749d1c1a46eb10492095d68fbcf55691ccf137cd
ai4bharat/IndicF5
fb652a96e508091045890dae5bb99fe511facbcf
charactr/vocos-mel-24khz
0feb3fdd929bcd6649e0e7c5a688cf7dd012ef21
```
The model manager validates 11 English files and 6 Telugu/Vocos files, 17 total for Mixed. The installed Mixed model store occupies about 4.2 GiB. Source/model revisions and locally captured file hashes are recorded in the project. Telugu access requires the user's own authorized Hugging Face account and read token for downloads. Tokens are temporary environment inputs, not persistent settings. They may still be visible to privileged processes while the downloader runs.
## Compute selection
The Linux/WSL launcher supports auto, cpu and cuda. Auto probes CDI first, then --gpus all. Each selected engine must perform CUDA computation with sufficient free memory (English 3650 MiB, Telugu 2000 MiB thresholds). Failure falls back to CPU in auto mode; explicit cuda fails instead. CPU mode hides CUDA devices. No mid-job fallback is implemented. Both engine APIs passed CPU and CUDA inference on the development machine; full CPU WebUI acceptance remains open.
# 03 | Job flow and API contract
Studio accepts 1-100 sections, each containing a language, root, voice, text, speed, volume_db, pause_ms and mode. Text is limited to 20,000 characters per section. Speed is 0.75-1.25, volume -12 to +6 dB, and pause 0-10,000 ms in integer steps. English always uses Turbo; its mode is normalized to fast. Telugu supports fast and quality. A global active-job lock rejects a second job rather than queuing unlimited work.
Studio groups consecutive sections by language and voice root, maps profiles into the language library, and splits requests at the engine request size limit. Each group is sent in order, never in parallel. The engine starts a subprocess per job so model allocations are released when it exits. Studio validates and concatenates WAV frames into mono PCM16, 24 kHz, and atomically moves the completed output into its language folder. No cross-language speaker identity guarantee or global loudness leveling is claimed.
## Engine HTTP API v1
| Method / route | Contract |
| --- | --- |
| GET /health | JSON: status, language, requested_device, busy, api_version |
| POST /generate | JSON object with sections only; 1 MiB max body |
| Success | 200 audio/wav; mono PCM16 24 kHz; up to 256 MiB |
| Errors | 400 invalid input, 409 busy, 415 type, 500 failed, 504 timeout |
Engine subprocess timeout: 1800 seconds; Studio HTTP timeout: 1860 seconds. Health is readiness of the API, not proof that a model can complete inference.
## Studio HTTP endpoints
| Method | Routes / purpose |
| --- | --- |
| GET | /api/health, /api/voices, /api/profile, /api/reference |
| GET | /api/history, /api/history/{id}, /api/history-audio/{id} |
| GET | /api/jobs/{id}, /api/output/{id} |
| POST | /api/jobs, /api/profiles, /api/clip, /api/shutdown |
POST requests require X-QM-Local: 1 and accepted Host/Origin values. This is local request protection, not user authentication. The shutdown endpoint refuses active jobs or voice operations. Browser closure does not stop the server. Group-level progress is shown; engine-level inference logs are not streamed to the UI.
# 04 | Persistent data and security boundaries
## Workspace (default on all platforms, inside WSL for Windows)
```
~/QM_VOICE_STUDIO/portable-v2/workspace/
  voices/english/<profile>/reference.wav
  voices/telugu/<profile>/reference.wav
  voices/telugu/<profile>/reference.txt
  output/{english,telugu,mixed}/<id>.wav
  studio/jobs/<id>.json
  studio/voice_backups/
  studio/runtime_logs/
```
Nested profiles are supported. Telugu requires a nonempty UTF-8 transcript of the reference. English does not require a transcript. A legacy <folder>_reference.wav file is recognized. Profile roots must remain under the appropriate language library. Clip extraction uses local media, 200 MB maximum, 1-30 seconds, FFmpeg timeout 120 seconds. Customer voices are never bundled.
Models and workspace are separate, non-nested paths. Model storage and engine voice mounts are read-only to engines; engine source/API mounts are read-only. Studio receives a writable workspace, runs as the host UID/GID on the Linux launcher, drops capabilities and uses no-new-privileges. Engines are not published to host ports. Docker access itself is privileged; use only a trusted local daemon. Do not expose the Studio port or Docker socket to a LAN or internet.
## Session lifecycle
The launcher uses flock, checks conflicting Beta 1 services and engine containers, and checks stale names/networks before creation. Session containers are qm-portable-v2-web, qm-portable-v2-english and qm-portable-v2-telugu. Networks are qm-portable-v2-engine (internal) and qm-portable-v2-front. Normal Exit Studio triggers host cleanup and preserves workspace and models. Bounded Docker logs (10 MB per container) and the last 300 lines are retained in runtime_logs. A crash, forced stop or power loss can leave incomplete jobs or stale resources; inspect rather than blindly removing them.
## Integrity and privacy
Studio image source fingerprint covers Dockerfile, web_container.py and favicon. Engine image reuse checks architecture and Torch versions, not exact dependency provenance. SHA256SUMS covers the common payload; the archived image inventory records the tested image identities. The application has no account system or encrypted-at-rest storage. Back up authorized references, scripts and audio securely. Logs and job JSON may contain sensitive details. Do not commit customer data or credentials to Git.
# 05 | Source and build inventory
The consolidated project root is QM_VOICE_STUDIO_BUNDLES. Historical Beta 1 source and release archives are retained. The current runtime is portable-v2; the installer kit sources have been moved to installers/<platform>/v2.
| Path | Responsibility |
| --- | --- |
| portable-v2/source/studio/ | web_container.py, Dockerfile, favicon.png |
| portable-v2/source/common/ | engine_api.py: private HTTP inference |
| portable-v2/source/{english,telugu}/ | generate.py and studio.py engine scripts |
| portable-v2/runtime/launcher.sh | Device probe, lifecycle, health, shutdown |
| engines/Dockerfile; per-language locks | Pinned AMD64 engine environment |
| model_manager/ | download.sh, download_models.py, check_integrity.sh, models.sha256 |
| installers/common/v2/ | build_common_payload.sh, prepare_runtime.sh |
| installers/linux/v2/ | build_deb.sh, setup.sh, run.sh, open.sh, service and desktop files |
| installers/windows/v2/ | build_setup.sh, setup.nsi, setup.ps1, install-runtime.sh, windows-run.sh, launch.ps1, launch.vbs |
| installers/macos/v2/ | build_macos_bundle.sh, Setup.command, Launch.command, mac-env.sh, mac-run.sh, prepare_runtime_mac.sh, Dockerfile.arm64-cpu |
| dist/, releases/, tests/, docs/ | Build output, frozen artifacts, evidence, manuals |
## Future build commands (from repository root)
```
bash installers/common/v2/build_common_payload.sh "$PWD"
bash installers/linux/v2/build_deb.sh "$PWD"
bash installers/windows/v2/build_setup.sh "$PWD"
bash installers/macos/v2/build_macos_bundle.sh "$PWD"
```
These were the intended permanent locations after consolidation; shell syntax passed after moving. A rebuild from the relocated paths has not been exercised. Do not overwrite frozen releases. Check output paths and script-relative dependencies before a new version. Common runtime preparation supports --reuse-only and --install, verifies manifests, checks engine/Studio dependencies, then validates or downloads models. Incomplete nonempty model stores are rejected; repair requires explicit action.
# 06 | Operational and release verification
## Linux installed paths
Application: /opt/qm-voice-studio-v2. Setup command: qm-voice-studio-v2-setup. Settings: ~/.config/qm-voice-studio-v2/settings (edition, compute mode, model root). Service: qm-voice-studio-v2.service. Install logs: ~/QM_VOICE_STUDIO/portable-v2/logs/. Default model location is portable-v2/models, or existing mixed/models if found. The workspace remains independent.
## Operator checks
```
systemctl --user status qm-voice-studio-v2.service
journalctl --user -u qm-voice-studio-v2.service -n 80 --no-pager
docker ps -a --filter label=org.qm.runtime=qm-portable-v2
docker network ls --filter label=org.qm.runtime=qm-portable-v2
docker system df
```
Use the UI Exit Studio when idle; use launcher.sh stop only for the matching running V2 session. Avoid docker rm -f during narration. Never use docker system prune -a as routine cleanup: retained engine images are normally unreferenced when idle. Archive checksums and keep one working model store. Preserve old workspaces unless explicitly migrating data.
## Acceptance and release gates
Passed: Linux mixed reuse installation 10/10, real mixed CUDA WebUI test, engine APIs on CPU and CUDA, automatic CUDA detection, clean normal shutdown, Linux voice/history persistence. Windows EXE compiled and checksummed; Mac archive checksummed. The consolidated scripts passed bash syntax. Not yet passed: clean-machine setup/download/build, standalone edition inference, full CPU WebUI acceptance, native Windows launch and WSL GPU, native Mac and ARM64 dependencies/inference, signed installers, crash recovery, formal security review and licensing clearance.
## Evidence and scope
Based on the 27 December consolidation/build log, prior user acceptance results, the portable launcher, engine API and WebUI source, and the common/Linux/Windows/macOS kit scripts and README files. No native platform tests were run while preparing this manual. Third-party model rights remain unresolved, including IndicF5 upstream training/weight terms; a declared repository license alone is not clearance. Internal documentation only until distribution rights, consent policy and installer notices are reviewed.
