#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p data
for k in 1 2 3 4; do for f in train test RUL; do
  curl -fsSL -o "data/${f}_FD00$k.txt" "https://raw.githubusercontent.com/LahiruJayasinghe/RUL-Net/master/CMAPSSData/${f}_FD00$k.txt"
done; done
