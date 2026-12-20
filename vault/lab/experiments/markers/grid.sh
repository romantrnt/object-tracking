#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
dir=.runtime/markers
if ! test -s "$dir/bridge.so"; then bash "$here/setup.sh"; fi
test "$(git -C "$dir/apriltag" rev-parse HEAD)" = 94be783968e5091bcc9972c72c84fd63efce2935
cc -std=c11 -Wall -Wextra -O3 -fPIC -shared -I"$dir/apriltag" "$here/grid.c" -L"$dir/build" -Wl,-rpath,'$ORIGIN/build' -lapriltag -o "$dir/grid.so"
