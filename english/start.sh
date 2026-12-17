#!/usr/bin/env bash

set -euo pipefail

CONTAINER="qm-voice-english-gpu"

echo "Starting QM English Voice Engine..."

docker start "$CONTAINER"

echo "Checking GPU access..."

docker exec "$CONTAINER" nvidia-smi

echo "QM English Voice Engine: READY"
