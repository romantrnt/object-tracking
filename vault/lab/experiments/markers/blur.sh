#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p .runtime/markers
cc -std=c11 -O3 -Wall -Wextra -Werror -fPIC -shared "$here/blur.c" -lm -o .runtime/markers/blur.so
