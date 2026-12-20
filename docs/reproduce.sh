#!/usr/bin/env sh
set -eu
cargo test --locked
export OPENBLAS_NUM_THREADS=1
cargo build --locked --target wasm32-unknown-unknown --release
node docs/experiment.mjs
node docs/trials.mjs
python3 docs/check_analysis.py
python3 docs/survey.py
python3 docs/rays.py
python3 docs/inertial.py
python3 docs/chain.py
python3 docs/sight.py
python3 docs/returns.py
python3 docs/budgets.py
python3 docs/boundaries.py
python3 docs/bridge.py
python3 docs/order.py
python3 docs/reentry.py
python3 docs/radio_checks.py
python3 docs/room_trials.py
for l in EN RU ZH; do python3 docs/report.py "$l"; done
python3 docs/gallery.py
python3 build.py
python3 docs/check_publication.py
