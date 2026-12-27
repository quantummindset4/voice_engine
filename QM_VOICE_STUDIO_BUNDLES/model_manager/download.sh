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

case "$EDITION" in
    english)
        download_engine english \
            qm-chatterbox-turbo:bundle-v1 \
            /opt/chatterbox/bin/python
        ;;
    telugu)
        download_engine telugu \
            qm-indicf5:bundle-v1 \
            /opt/indicf5/bin/python
        ;;
    mixed)
        download_engine english \
            qm-chatterbox-turbo:bundle-v1 \
            /opt/chatterbox/bin/python

        download_engine telugu \
            qm-indicf5:bundle-v1 \
            /opt/indicf5/bin/python
        ;;
    *)
        echo "Usage: $0 english|telugu|mixed [models-directory]"
        exit 1
        ;;
esac

"$BASE/check_integrity.sh" "$EDITION" "$MODELS_ROOT"

echo
echo "========================================"
echo " MODEL DOWNLOAD COMPLETE"
echo " Edition: $EDITION"
echo " Location: $MODELS_ROOT"
echo "========================================"


du -sh "$MODELS_ROOT"
