#!/bin/bash
# Publish a new meshchat version to GitHub; copies of meshchat offer it with /update.
#   package/release.sh 1.1.0 "what changed"
set -euo pipefail
VER="${1:-}"
NOTES="${2:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
[[ "$VER" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "usage: $0 <version like 1.1.0> \"what changed\""; exit 1; }
cd "$ROOT"
if git rev-parse "v$VER" >/dev/null 2>&1; then echo "v$VER already exists"; exit 1; fi
CUR=$(sed -n 's/^VERSION = "\(.*\)".*/\1/p' meshchat.py)
echo "releasing $VER (was $CUR)"
sed -i "s/^VERSION = \"[^\"]*\"/VERSION = \"$VER\"/" meshchat.py
python3 -m py_compile meshchat.py
"$HERE/build.sh"
"$HERE/build-voice.sh"
(cd "$HERE/dist" && sha256sum meshchat-linux-x86_64.tar.gz meshchat-voice-linux-x86_64.tar.gz > SHA256SUMS)
git add -A
git commit -q -m "meshchat $VER" -m "${NOTES:-Release $VER}" || true
git tag "v$VER"
git push -q origin HEAD --tags
gh release create "v$VER" --title "meshchat $VER" --notes "${NOTES:-Release $VER}" \
    "$HERE/dist/meshchat-linux-x86_64.tar.gz" "$HERE/dist/meshchat-voice-linux-x86_64.tar.gz" \
    "$HERE/dist/SHA256SUMS"
echo "published v$VER: copies of meshchat will offer it with /update"
