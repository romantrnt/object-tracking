#!/usr/bin/env bash
# From the lab folder. Never overwrite the recorded series. The source must have finished each selected image regime.
set -euo pipefail
here=$(dirname "$0")
source_run=$1;shift
test "$#" -gt 0
for item in "$@"; do
 IFS=: read -r seq scale ms family <<< "$item"
 [[ "$seq" =~ ^[A-Za-z0-9-]+$ ]]
 for part in MW MP ME MF; do
    if test -e "runs/$part-$seq"; then echo "Run already exists $part-$seq";exit 1; fi
 done
 echo "Frame selection $seq / $scale / $ms / $family"
 python "$here/pixels.py" "$source_run" "MW-$seq" "$scale" "$ms" "$family"
 python "$here/photo.py" "MW-$seq" "MP-$seq"
 python "$here/edge.py" "MW-$seq" "ME-$seq"
 python "$here/compare.py" "MF-$seq" "MP-$seq" "ME-$seq"
done
