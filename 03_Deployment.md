# Volume 3 | Installation and deployment

Source baseline: main and RELEASE-1, uploaded Git snapshots; Dev3 commit 4a05958.

## Windows paths

Open %LOCALAPPDATA%\QMVoiceStudioV2 in Explorer. Dev3 setup.nsi creates a unique package directory there and setup.ps1 publishes shortcuts pointing to its launch.vbs. Right-click desktop shortcut, Properties, to identify the active package. Open \\wsl.localhost\Ubuntu-24.04\home and select the actual Linux user. In WSL, ~/.local/share/qm-voice-studio-v2/app contains installed source, settings is a three-line file, windows-run.sh is the entry point. ~/QM_VOICE_STUDIO/portable-v2/models and workspace hold models and personal data. setup.log is in the package directory.

## Linux paths

V2 Debian package installs /opt/qm-voice-studio-v2. User settings: ~/.config/qm-voice-studio-v2/settings. Workspace: ~/QM_VOICE_STUDIO/portable-v2/workspace. Logs: ~/QM_VOICE_STUDIO/portable-v2/logs. Model root is settings line 3 and can reuse ~/QM_VOICE_STUDIO/mixed/models. User service: ~/.config/systemd/user/qm-voice-studio-v2.service. Application entry: ~/.local/share/applications/qm-voice-studio-v2.desktop. Original Beta1 and V5 paths differ.

## Read-only discovery

Windows PowerShell: wsl -d Ubuntu-24.04 --exec whoami. Linux or WSL: docker info --format "{{.DockerRootDir}}"; docker image ls; docker ps -a. Linux V2: cat ~/.config/qm-voice-studio-v2/settings. WSL: cat ~/.local/share/qm-voice-studio-v2/settings. Do not manually remove Docker storage or unregister WSL.

## Windows setup flow

NSIS options -> staged package -> setup.ps1 -> Windows architecture/RAM/storage checks -> WSL2 Ubuntu detection/install -> normal Linux user -> bootstrap Docker -> model check/token -> install-runtime.sh -> PublishShortcuts. Dev3 refuses upgrade if Studio is active. Exit Studio and rerun setup. No registered uninstaller exists.

## Linux setup flow

Debian package supplies application and desktop setup. Zenity selects edition, compute and model location. Setup verifies Docker and systemd, acquires locks, prepares resources, writes settings and installs desktop/service entries. run.sh delegates to launcher.sh; open.sh integrates browser startup.

## macOS deployment

Setup.command and Launch.command are console-assisted entry points. mac-env.sh configures runtime; prepare_runtime_mac.sh handles architecture-specific preparation. ARM64 CPU Dockerfile is provided. A Linux VM is needed for Docker on macOS; Apple Metal is not assumed available inside that VM. Native macOS acceptance is pending.

## Maintenance

Keep models and workspace separate from application files. Verify release hashes before installation. Back up authorized voices and history. Avoid global Docker prune and destructive WSL commands. A future uninstaller must distinguish app-only removal, model removal and explicit personal-data deletion.
