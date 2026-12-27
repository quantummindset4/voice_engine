# QM Voice Studio V2 | User manual

Private beta  •  Linux installation and operation; Windows / macOS development guides

# 01 | Start here
QM Voice Studio V2 generates narration using voice reference profiles on your own computer. It provides English, Telugu and Mixed editions with the same browser interface. This guide covers the tested Ubuntu private beta and the untested Windows/macOS development packages. It is not a public release guide.
| Edition | Intended use |
| --- | --- |
| English | Chatterbox Turbo English narration |
| Telugu | IndicF5 Telugu narration |
| Mixed | Separate English and Telugu sections in one WAV |
Mixed is section-based. It does not guarantee the same cloned identity across both languages. Use only reference recordings you own or have explicit authorization to use. Do not impersonate people deceptively or distribute another person's voice without permission.
## Requirements and storage
Linux and Windows target AMD64. Linux needs a working Docker Engine and systemd desktop user session. Windows uses Ubuntu 24.04 WSL2 and Docker Engine. macOS requires a compatible local Linux Docker runtime (Intel or native ARM64 path, pending tests). CPU works at engine level; CUDA acceleration requires a compatible NVIDIA GPU. Apple Metal/MPS acceleration is not implemented. A 16 GB RAM baseline and 30/35/60 GiB free space for English/Telugu/Mixed are provisional planning allowances, not certified minimums. The development laptop has 32 GB RAM and a 4 GB P2000.
Internet is required for missing images, models and prerequisites. Narration engines run offline after preparation. A new install intentionally has no voices. Linux may reuse existing models and profiles in its V2 workspace. The small installer contains source, not several GB of weights. Do not delete the working model store after installation.
## Release readiness
Linux Beta 2 passed the user's 10-point installation and usage checklist on the development laptop. Windows was compiled and Mac was packaged, but neither has passed native tests. Keep all files private pending the model licensing review. Verify the package checksum before using it; a checksum is not a digital signature.
# 02 | Install on Ubuntu (tested private beta)
1. Make sure Docker Engine and authorized user access work. Run docker info. Install Buildx if missing resources must be built. The V2 setup does not install Docker or NVIDIA drivers automatically. Stop the old Beta 1 and any portable Studio sessions using Exit Studio while idle.
2. From the folder containing the DEB and its checksum, run:
```
sha256sum -c qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb.sha256
sudo apt install ./qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
qm-voice-studio-v2-setup
```
3. In the graphical wizard select English, Telugu or Mixed; select auto, cpu or cuda. Auto tests the GPU at each launch, otherwise uses CPU. Choose an absolute model directory. Reuse a verified store or choose an empty new one. The wizard uses the fixed V2 workspace and preserves existing voice profiles and history.
4. Confirm runtime preparation. If Telugu must be downloaded, request access at https://huggingface.co/ai4bharat/IndicF5 and create your own read token. Paste it only in the hidden prompt. Progress is indeterminate; logs record preparation. A corrupt nonempty model store is not automatically overwritten.
5. After success, use QM Voice Studio V2 in Applications or the desktop shortcut. The service starts the containers and opens http://127.0.0.1:8770 when ready. The old Beta 1 uses port 8769, not 8770. Do not run both at once.
## Exit and restart
Click Exit Studio and confirm when idle. Closing a browser tab is not shutdown. The launcher removes session containers and networks; it does not remove your models, voices or narration. Reopen the desktop shortcut to resume. For a different edition or compute preference, close Studio and rerun Setup. Never reinstall while a job is active.
# 03 | Windows and macOS development installation
## Windows 11 AMD64 (not yet natively tested)
Use QM_Voice_Studio_V2_Windows_Dev_Setup.exe and its .sha256 companion. Compare the expected hash with PowerShell:
```
Get-FileHash -Algorithm SHA256 .\QM_Voice_Studio_V2_Windows_Dev_Setup.exe
```
Install WSL if absent using an elevated terminal: wsl --install -d Ubuntu-24.04. Reboot if requested, initialize the normal Ubuntu user and verify wsl -l -v shows VERSION 2. Install Docker Engine and Buildx inside Ubuntu, configure authorized non-root access and check docker info. See https://learn.microsoft.com/windows/wsl/install and https://docs.docker.com/engine/install/ubuntu/.
Run the unsigned setup as your normal Windows user only after verifying provenance and complying with local execution policy. Choose edition/compute mode and follow the console-assisted preparation. The shortcut is intended to open localhost:8770 without a visible terminal. Data lives inside WSL, not /mnt/c. Test CPU first; GPU requires compatible Windows/WSL NVIDIA integration. Do not unregister the WSL distribution to uninstall Studio: doing so may erase all its data.
## macOS (not yet natively tested)
Transfer QM_Voice_Studio_V2_macOS_Dev.tar.gz and checksum. This is not a signed .pkg or .app. Install native Homebrew (https://brew.sh) and coreutils/flock. Use a trusted local Docker runtime. Colima is one option: brew install colima docker docker-buildx; follow https://colima.run/docs/getting-started/ for VM resources and Buildx setup. Do not create another VM if one is suitable. Intel uses AMD64 CPU; Apple Silicon uses a provisional native ARM64 CPU build. No automatic dependency substitutions or emulation fallback.
```
shasum -a 256 -c QM_Voice_Studio_V2_macOS_Dev.tar.gz.sha256
tar -xzf QM_Voice_Studio_V2_macOS_Dev.tar.gz
# cd into the extracted bundle containing Setup.command
bash Setup.command
bash "$HOME/Applications/QM Voice Studio V2.command"
```
Select edition, model path under your home and Docker context in setup. The Terminal stays visible. Open localhost:8770 after STUDIO READY. Use Exit Studio, keep data backed up, and retain errors for native acceptance. Do not bypass Gatekeeper or local security policies. Native installers and Mac GPU support are future work.
# 04 | Create and manage voice profiles
1. Open the Voice library panel and choose English or Telugu. Mixed edition allows selecting the library independently of the narration section language.
2. Select an authorized audio or video file. Choose a clear recording without music, overlapping speakers or excessive noise. Set clip start and duration, then prepare the clip. The application accepts media up to 200 MB and clip lengths from 1 to 30 seconds. A clean 10-second clip is a practical starting point, not a model guarantee.
3. Listen to the prepared clip. Give the profile a unique relative name, such as narrator/calm. For Telugu, enter the exact words spoken in the reference clip in Telugu script; a nonempty transcript is required. English does not require it. Confirm permission and save the profile. Existing profile changes may create backups.
4. Select the new profile in the narration section. Preview the reference before generating. If a profile is missing, refresh the correct language library and check its root. Roots must remain under voices/english or voices/telugu.
## Reuse your own existing profiles
On the development Ubuntu machine, the old Mixed installation remains in ~/QM_VOICE_STUDIO/mixed. Portable V2 uses ~/QM_VOICE_STUDIO/portable-v2/workspace. With both applications stopped, copy only your own authorized profiles if needed:
```
OLD="$HOME/QM_VOICE_STUDIO/mixed/workspace/voices"
NEW="$HOME/QM_VOICE_STUDIO/portable-v2/workspace/voices"
mkdir -p "$NEW"
cp -an "$OLD/." "$NEW/"
```
The GNU cp -n warning about future portability does not mean the copy failed. Inspect the destination, and do not overwrite newer profiles. This migration is optional and is not part of customer packages. Back up your data before editing profile files manually.
# 05 | Generate and save narration
1. Select Add section. Choose the section language (Mixed only), a profile and the narration text. Each section can have its own settings. Use separate sections for different speakers or languages. English uses Chatterbox Turbo; Telugu uses IndicF5.
| Setting | Supported range / behavior |
| --- | --- |
| Speed | 0.75-1.25; start at 1.0 |
| Volume | -12 to +6 dB; start at 0 |
| Pause | 0-10,000 ms after section |
| Telugu mode | Fast or Quality |
| English mode | Fixed Turbo |
2. For Telugu use Telugu text; for English use English text. English offers supported expression tags such as [chuckle], [gasp], [sigh], [laugh], [clear throat], [cough], [groan], [sniff] and [shush]. These are not full emotion or acting controls; verify their output by listening. Do not assume Telugu supports the same tags.
3. Choose Generate narration. The current job runs sequentially; another job is refused while busy. CPU generation can take substantially longer than CUDA. The display reports group-level progress rather than live inference percentage. Avoid shutting down or forcing containers to stop during a job.
4. Listen to the output and click Download WAV. The application stores mono, 24 kHz, 16-bit PCM WAV. It supports up to 100 sections and 20,000 characters per section, but shorter scripts are easier to review and less likely to hit runtime limits. Check pronunciation and continuity before publication.
## Narration history
Refresh history to find completed jobs, reopen a saved script, play saved audio or download it. Reopening a script may require the referenced voice profiles to still exist. Generated WAVs and job JSON remain in the workspace across normal restart. Editing or deleting files manually can affect history. A failed or interrupted job may not have a playable WAV.
# 06 | Troubleshooting and maintenance
| Symptom | Action |
| --- | --- |
| Empty voice list | Create/import an authorized reference in the correct library. |
| Beta 1 is active | Exit old Studio at 8769 while idle, then restart V2. |
| GPU probe fails | Select auto or CPU; explicit cuda will fail without compatible GPU. |
| Models missing or corrupt | Choose verified or empty model store; do not overwrite blindly. |
| Browser cannot connect | Check service, container status and health; keep port 8770 local. |
| Busy shutdown refused | Finish narration or voice operation; retry Exit Studio. |
| Stale container/network | Inspect exact owned names and logs; avoid global prune. |
| Mac/Windows setup error | Save native logs; compatibility is still unverified. |
Linux diagnostics (run as your desktop user):
```
systemctl --user status qm-voice-studio-v2.service
journalctl --user -u qm-voice-studio-v2.service -n 80 --no-pager
docker ps -a
docker system df
```
Linux install logs are in ~/QM_VOICE_STUDIO/portable-v2/logs. Session logs are in the workspace studio/runtime_logs. Before deleting or sharing logs, check for personal data. Back up workspace (voices, output, jobs, backups) and preserve the model directory separately. In Windows the workspace is inside Ubuntu WSL; on macOS it is under your home directory. Do not delete Docker's storage directory, the WSL filesystem or a shared Colima VM to clean up this application. Do not use docker system prune -a: idle required images may be removed.
## Removing Linux setup without deleting data
Exit Studio first. Removing the Debian package with sudo apt remove qm-voice-studio-v2-setup does not remove models or workspace, but user service, shortcuts and settings may remain. Remove those only after checking their exact paths and backing up data. Windows/macOS uninstall automation is not implemented. Reinstallation is not a data recovery tool.
## Before external use
This is internal beta documentation, not permission to distribute model weights or software. Licensing clearance, native Windows/macOS acceptance, fresh Linux installation, standalone language inference, full CPU WebUI acceptance, installer signing and further security testing remain outstanding. Use only permitted voices and keep generated narration under human review.
