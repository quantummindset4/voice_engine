#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "Stopping QM Voice Studio engines..."

./telugu/stop.sh
./english/stop.sh

echo "Both voice engines stopped."
