# QM Voice Studio V2 — Linux private development beta

Build: `bash build_deb.sh /path/to/QM_VOICE_STUDIO_BUNDLES`.
Requires the verified common dev1 archive and its checksum. No images, weights or voice profiles are bundled. The package is a separate installation from Beta 1.

Install the resulting DEB using apt as administrator when both Studio versions are stopped. Then run `qm-voice-studio-v2-setup` as the desktop user. Select edition, compute mode and model directory. The installer uses the existing portable workspace and does not copy or delete voices, output or model weights. It requires a working AMD64 Linux Docker Engine and systemd user session; Docker installation/permissions and NVIDIA drivers are not changed. Missing images/models require internet access and appropriate model access. Model downloads receive the HF token in a temporary environment, not a configuration file. Progress is indeterminate; inspect the installation log for details.

Launch via Applications or the desktop icon. Use Exit Studio when idle. Do not forcibly stop the systemd service during generation. Inspect status with `systemctl --user status qm-voice-studio-v2.service` or `journalctl --user -u qm-voice-studio-v2.service -n 80 --no-pager`.

This is an unsigned internal development package. Actual graphical and clean-machine installation tests, CPU-mode full application tests, standalone editions and licensing review are outstanding. Package removal does not delete models or customer data, but per-user desktop/service files and configuration remain and require explicit cleanup. Do not reinstall/upgrade while Studio is running.
