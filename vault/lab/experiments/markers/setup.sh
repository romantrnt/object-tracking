#!/usr/bin/env bash
# From the lab root on Linux. No installation or global changes.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
dir=.runtime/markers
sha=94be783968e5091bcc9972c72c84fd63efce2935
mkdir -p "$dir"
if ! test -d "$dir/apriltag/.git"; then
  git -c advice.detachedHead=false clone --depth 1 --branch v3.4.5 https://github.com/AprilRobotics/apriltag.git "$dir/apriltag"
fi
test "$(git -C "$dir/apriltag" rev-parse HEAD)" = "$sha"
test -z "$(git --no-optional-locks -C "$dir/apriltag" status --porcelain)"
cmake -S "$dir/apriltag" -B "$dir/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_EXAMPLES=OFF -DBUILD_PYTHON_WRAPPER=OFF -DBUILD_TESTING=OFF -DBUILD_SHARED_LIBS=ON
cmake --build "$dir/build" --target apriltag --parallel 2
cc -std=c11 -Wall -Wextra -O3 -fPIC -shared -I"$dir/apriltag" "$here/scanner.c" -L"$dir/build" -Wl,-rpath,'$ORIGIN/build' -lapriltag -o "$dir/bridge.so"
