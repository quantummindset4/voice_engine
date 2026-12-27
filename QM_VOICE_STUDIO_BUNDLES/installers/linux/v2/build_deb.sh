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
Depends: bash, python3 (>= 3.10), coreutils, findutils, util-linux, curl, ca-certificates, zenity, xdg-utils, xdg-user-dirs, systemd
Description: QM Voice Studio V2 private development beta
 Common containerized application setup. Requires separately prepared Docker Engine.
CONTROL
find "$STAGE/pkg" -type d -exec chmod 755 {} +
find "$STAGE/pkg" -type f -exec chmod go-w {} +
while IFS= read -r -d '' f; do bash -n "$f"; done < <(find "$APP" -name '*.sh' -type f -print0)
PKG=qm-voice-studio-v2-setup_0.2.0~beta2_amd64.deb
dpkg-deb --root-owner-group --build "$STAGE/pkg" "$STAGE/$PKG"
mkdir "$STAGE/verify"; dpkg-deb -x "$STAGE/$PKG" "$STAGE/verify"
(cd "$STAGE/verify/opt/qm-voice-studio-v2"; sha256sum -c SHA256SUMS)
mv "$STAGE/$PKG" "$DIST/$PKG"
(cd "$DIST"; sha256sum "$PKG" > "$PKG.sha256"; sha256sum -c "$PKG.sha256")
ls -lh "$DIST/$PKG"*
echo 'LINUX BETA 2 DEB: READY'
