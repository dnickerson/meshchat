#!/bin/bash
# Build a single-file Linux meshchat program that needs no Python installed.
# Output: package/dist/meshchat-linux-x86_64.tar.gz
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../meshchat.py"
VENV="$HOME/.cache/meshchat-build/venv"
WORK="$HERE/build"
OUT="$HERE/dist"

if [ ! -x "$VENV/bin/python" ]; then
    python3 -m venv "$VENV"
    "$VENV/bin/pip" install --quiet --upgrade pip
    "$VENV/bin/pip" install --quiet meshcore prompt_toolkit bleak paho-mqtt pyinstaller
fi
"$VENV/bin/python" -c "import paho.mqtt" 2>/dev/null || "$VENV/bin/pip" install --quiet paho-mqtt

rm -rf "$WORK" "$OUT/meshchat"
mkdir -p "$WORK" "$OUT/meshchat"
# Shared copy: no built-in companion address, so it finds the user's own companion.
sed 's/^DEFAULT_ADDRESS = .*/DEFAULT_ADDRESS = ""/' "$SRC" > "$WORK/meshchat.py"
cp "$HERE/../meshchat_web.py" "$WORK/"

"$VENV/bin/pyinstaller" --onefile --name meshchat --clean --noconfirm \
    --collect-submodules meshcore --collect-submodules bleak --collect-submodules dbus_fast \
    --distpath "$OUT/meshchat" --workpath "$WORK/pyi" --specpath "$WORK" \
    "$WORK/meshchat.py" >"$WORK/pyinstaller.log" 2>&1 || { tail -30 "$WORK/pyinstaller.log"; exit 1; }

cp "$HERE/README.txt" "$HERE/install.sh" "$OUT/meshchat/"
chmod +x "$OUT/meshchat/install.sh" "$OUT/meshchat/meshchat"
tar -C "$OUT" -czf "$OUT/meshchat-linux-x86_64.tar.gz" meshchat
echo "built $OUT/meshchat-linux-x86_64.tar.gz"
