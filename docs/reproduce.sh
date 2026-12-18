#!/usr/bin/env sh
set -eu
cargo test --locked
python3 build.py
node docs/experiment.mjs
for l in EN RU ZH; do python3 docs/report.py "$l"; done
python3 docs/gallery.py
python3 build.py
