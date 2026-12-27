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
