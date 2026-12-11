#!/bin/sh
# Rebuild prebuilt/ (the genuine gcc/ar/ld outputs of every rcd code state) with the host toolchain.
# Committed artefact: NOT byte-reproducible across toolchains (made with gcc 15.2.0 / binutils 2.46, x86-64).
# After running it, run `python3 -I gen/build.py` (and `--history`) again: every sample hash will change.
set -eu
cd "$(dirname "$0")/.."
exec python3 -I gen/build_c.py "$@"
