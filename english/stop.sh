#!/usr/bin/env bash

set -euo pipefail

CONTAINER="qm-voice-english-gpu"

echo "Stopping QM English Voice Engine..."

docker stop "$CONTAINER"

echo "QM English Voice Engine: STOPPED"
