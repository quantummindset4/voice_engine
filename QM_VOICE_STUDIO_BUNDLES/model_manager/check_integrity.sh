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

if [[ "$COUNT" -ne "$EXPECTED" ]]; then
    echo "ERROR: Unexpected checksum entry count"
    exit 1
fi

echo "Verifying model integrity: $EDITION"

(
    cd "$MODELS_ROOT"
    grep -E "$PATTERN" "$MANIFEST" | sha256sum --check --strict
)

echo
echo "========================================"
echo " MODEL INTEGRITY: PASSED"
echo " Edition: $EDITION"
echo " Verified files: $EXPECTED"
echo "========================================"
