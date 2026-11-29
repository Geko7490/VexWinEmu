#!/usr/bin/env bash
set -euo pipefail
project_dir="$(cd "$(dirname "$0")/.." && pwd)"
source_dir="${1:-$project_dir/work/winlator-mali}"
upstream=https://github.com/adesyaefull/WinlatorMaliPlus.git
revision=acff21f20794e085ce3d0f3f27876650e9c01677
if [[ -e "$source_dir" ]]; then echo "Destination exists: $source_dir" >&2; exit 1; fi
git init --quiet "$source_dir"
git -C "$source_dir" fetch --quiet --depth 1 "$upstream" "$revision"
git -C "$source_dir" checkout --quiet --detach "$revision"
git -C "$source_dir" submodule update --init --recursive --depth 1
test "$(git -C "$source_dir" rev-parse HEAD)" = "$revision"
python3 "$project_dir/scripts/install-mali-native.py" "$source_dir"
git -C "$source_dir" -c core.whitespace=cr-at-eol diff --check
