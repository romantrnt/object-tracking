#!/usr/bin/env bash
# Optional offline parser for ESPARGOS-0007. No model or TensorFlow installation.
# Pass a fresh destination outside the repository. A local directory of the
# following files from TensorFlow v2.20.0 can replace the HTTPS fetch.
set -euo pipefail
if [[ $# -lt 1 || $# -gt 2 ]]; then
    echo "Usage: bash docs/record_schemas.sh NEW_DIRECTORY [LOCAL_SOURCE]" >&2
    exit 2
fi
mkdir -- "$1"
out=$(cd -- "$1" && pwd)
src=""
if [[ $# == 2 ]]; then src=$(cd -- "$2" && pwd); fi
mkdir "$out/schema" "$out/generated"
cd "$out/schema"
cat > SHA256SUMS <<'SHA256'
71c6915d04265772a0339bed47276942c678b45cc01534210ebe6984fd1aec65  LICENSE
24e188200634bd8ac122f3abbb1f17e17dddf995179c066b20c5dbf4d0631ac8  tensorflow/core/example/example.proto
17faedb8aabddc32936c003ba58b4e16ffbcd102f22a5cf6bbdfe3365a800a99  tensorflow/core/example/feature.proto
ba2812d96b9d470d7d510379e1b274c78e862906eb473a9519d83de45d646aa0  tensorflow/core/framework/resource_handle.proto
6809afda3da8f5181f83581ce8a1ce4afe0c9fe33b484867df7d709144d2d0c0  tensorflow/core/framework/tensor.proto
5237c6d13c8c15ec1ed44729d436be3af735af734f0abfe5833ccfc72ede4c2d  tensorflow/core/framework/tensor_shape.proto
d0056c59666fca43e8d8997b3b2a56cadfcae6ed641574aec07d8e118e416a05  tensorflow/core/framework/types.proto
SHA256
while read -r expected location; do
    mkdir -p -- "$(dirname "$location")"
    if [[ -n "$src" ]]; then
        cp -- "$src/$location" "$location"
    else
        curl --proto '=https' --proto-redir '=https' -fsSL --max-filesize 130000 --max-time 40 \
            "https://raw.githubusercontent.com/tensorflow/tensorflow/v2.20.0/$location" -o "$location"
    fi
done < SHA256SUMS
sha256sum -c SHA256SUMS
protoc -I . --python_out="$out/generated" tensorflow/core/{example,framework}/*.proto
cp LICENSE "$out/generated/LICENSE"
PYTHONPATH="$out/generated${PYTHONPATH:+:$PYTHONPATH}" python -c 'from tensorflow.core.example.example_pb2 import Example; from tensorflow.core.framework.tensor_pb2 import TensorProto; import google_crc32c; print("Schema imports passed")'
