#!/bin/bash
set -e

cd "$(dirname "$0")/.."

docker start qm-voice-telugu-gpu

echo "Checking GPU..."
docker exec qm-voice-telugu-gpu nvidia-smi > /dev/null

echo "GPU ready"
echo "Starting QM Voice Studio..."

exec python3 studio/web.py
