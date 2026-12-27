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
