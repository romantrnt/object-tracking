#!/usr/bin/env bash
# Resolve an archived entry relative to this script, including paths with spaces.
set -euo pipefail
cd "$(dirname "$0")"
. tools/env.sh
check=false
if [[ ${1:-} == --check ]]; then check=true; shift; fi
case "${OT_RUN:-results}" in
  results) root=results ;;
  *) [[ $OT_RUN =~ ^[A-Za-z0-9][A-Za-z0-9_-]+$ ]] || exit 2
     root="runs/$OT_RUN" ;;
esac
item=${1:-index}
case "$item" in
  replay) kind=html;target=replay/index.html ;;
  simulator) kind=html; target=reference/simulator.html ;;
  index|jupyter|jupyter-[0-9][0-9])
    kind=book; chapter=${item#jupyter-}
    if [[ $chapter == index || $chapter == jupyter ]]; then chapter=00; fi
    if [[ $root != results && -d $root/notebooks ]];then books=$root/notebooks; else books=notebooks;fi
    path=("$books/$chapter-"*.ipynb)
    if [[ ${#path[@]} != 1 ]]; then echo "Select one notebook in $books." >&2; exit 2;fi
    target=${path[0]} ;;
  pivot|rail|cradle|balance)
    kind=studio;target="$root/mujoco/$item.xml" ;;
  pair)
    kind=recording
    if [[ $root == results ]];then target=results/PL-002/rerun/pair.rrd;else target="$root/rerun/pair.rrd";fi ;;
  fixed-gain|four-streams|rr-pivot|rr-cradle|centroids|twins|order|block|passive|flight)
    kind=recording;target="$root/rerun/${item#rr-}.rrd" ;;
  *) echo 'Use replay, index, jupyter-NN, simulator, pivot, rail, cradle, balance, pair, fixed-gain, four-streams, rr-pivot, rr-cradle, centroids, twins, order, block, passive or flight.' >&2; exit 2 ;;
esac
if [[ ! -s "$target" ]]; then
    echo "Unavailable $target. See DATA.md for source-specific runs." >&2;exit 1
fi
if $check;then printf '%s\t%s\n' "$kind" "$target"; exit 0;fi
case "$kind" in
  html) exec python -c 'from pathlib import Path; import webbrowser,sys; url=Path(sys.argv[1]).resolve().as_uri()+("?lang=en&trial=visits-first&k=427" if sys.argv[1].startswith("replay/") else "?lang=en&moment=radio#fusion"); print(url); webbrowser.open(url)' "$target" ;;
  book) exec jupyter lab --ip=127.0.0.1 --ServerApp.allow_remote_access=False --notebook-dir="$PWD" "$target" ;;
  studio) exec mujoco-studio --gfx web --private --model="$PWD/$target" ;;
  recording) exec rerun --port auto --bind 127.0.0.1 "$target" ;;
esac
