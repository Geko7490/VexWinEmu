#!/usr/bin/env bash
set -euo pipefail
dest="${1:?Android assets directory required}"
source_url=https://github.com/GunaCharanTeja/Winlator-Extras/releases/download/Sd
for name in imagefs proton-10-arm64ec proton-10-arm64ec_container_pattern; do
    case "$name" in
        imagefs) hash=0c8c6c1c7653766323378f3294be6618392075bd354d50b2416a534a6e231620 ;;
        proton-10-arm64ec) hash=d00ff472fb2ee9fe1bfe1a6e7b28d012e7f854b1ed10596aaa702295e8410548 ;;
        proton-10-arm64ec_container_pattern) hash=514fb9e0301d49194d904ea62d9d065649c014da1601a0a133dfaff756e1d79c ;;
    esac
    file="$dest/$name.tzst"
    curl --fail --location --retry 3 --silent --show-error "$source_url/$name.tzst" -o "$file.part"
    printf '%s  %s\n' "$hash" "$file.part" | sha256sum -c
    mv "$file.part" "$file"
done
