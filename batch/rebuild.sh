#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
: "${INET_ROOT:?Set INET_ROOT to your compiled INET directory}"
export LD_LIBRARY_PATH="$INET_ROOT/src:${LD_LIBRARY_PATH:-}"
opp_makemake -f -o replay -I"$INET_ROOT/src" -L"$INET_ROOT/src" -lINET
make MODE=release -j2
python3 batch.py --run
