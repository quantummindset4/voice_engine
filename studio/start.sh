#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "======================================"
echo "       QM Voice Studio V5"
echo "======================================"

echo "Starting Telugu engine..."
./telugu/start.sh

echo "Starting English engine..."
./english/start.sh

echo "Checking Telugu GPU access..."
docker exec qm-voice-telugu-gpu nvidia-smi > /dev/null

echo "Checking English GPU access..."
docker exec qm-voice-english-gpu nvidia-smi > /dev/null

echo "Both GPU engines are ready."

echo "Starting QM Voice Studio..."
echo "http://127.0.0.1:8765"

exec python3 studio/web.py
