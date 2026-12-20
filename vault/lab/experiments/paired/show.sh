#!/usr/bin/env bash
# Run from the research root. Use the standard viewer unless the private capture mode is requested.
set -euo pipefail
if [[ -f tools/env.sh ]]; then . tools/env.sh; fi
export RERUN_ANALYTICS_ENABLED=false
run="${OT_PLATES:-PL-002}"
[[ "$run" =~ ^PL-[a-zA-Z0-9-]+$ ]]
folder="$PWD/runs/$run"
if [[ ! -s "$folder/rerun/pair.rrd" ]]; then folder="$PWD/results/$run"; fi
test -s "$folder/rerun/pair.rrd"
extra=()
if [[ "${1:-}" == capture ]]; then
  test ! -e "$folder/manifest.json"
  mkdir -p "$folder/views" "$PWD/.runtime/rerun-viewer"
  export XDG_DATA_HOME="$PWD/.runtime/rerun-viewer"
  export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json WGPU_BACKEND=vulkan RUST_LOG=error LP_NUM_THREADS=2
  extra+=(--threads 2 --hide-welcome-screen --window-size 1550x990 --screenshot-to "$folder/views/rerun-pair.png")
fi
exec rerun --port auto --bind 127.0.0.1 "${extra[@]}" "$folder/rerun/pair.rrd"
