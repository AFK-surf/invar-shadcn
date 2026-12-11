#!/usr/bin/env bash
# On a cache miss, try the official release before spending the job's time on bootstrap.
set -euo pipefail
platform="${1:?expected linux-x86_64 or darwin-arm64}"
out="${2:-$HOME/.cache/pion-toolchain}"
[[ "$PION_SHA" =~ ^[0-9a-f]{40}$ ]]
url="https://github.com/AFK-surf/pion/releases/download/ci-toolchains-${PION_SHA:0:1}/pion-$PION_SHA-$platform.tar.gz"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

curl -fsSL --connect-timeout 4 --max-time 8 "$url.sha256" -o "$tmp/checksum"
digest="$(awk 'NR == 1 { print $1 }' "$tmp/checksum")"
[[ "$digest" =~ ^[0-9a-fA-F]{64}$ ]]
curl -fsSL --connect-timeout 4 --max-time 18 "$url" -o "$tmp/pion.tar.gz"
(cd "$tmp" && printf '%s  pion.tar.gz\n' "$digest" | shasum -a 256 -c -)
tar -xzf "$tmp/pion.tar.gz" --strip-components=1 -C "$tmp"
"$tmp/bin/pionc" --version
test -x "$tmp/bin/qbe"
test -s "$tmp/lib/libpionrt.a"
test -s "$tmp/lib/libpionrt_simd.a"
mkdir -p "$out"
cp "$tmp/bin/pionc" "$tmp/bin/qbe" "$tmp/lib/libpionrt.a" "$tmp/lib/libpionrt_simd.a" "$out/"
echo "Installed Pion $PION_SHA for $platform (SHA-256 verified)"
