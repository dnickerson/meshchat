#!/bin/bash
# Build meshchat WITH offline voice input (faster-whisper) as a no-Python Linux package.
# Output: package/dist/meshchat-voice-linux-x86_64.tar.gz
# It is a folder build (not one file) so it starts quickly despite its size.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/../meshchat.py"
VENV="$HOME/.cache/meshchat-build/venv-voice"
WORK="$HERE/build-voice"
OUT="$HERE/dist"
NAME=meshchat-voice

if [ ! -x "$VENV/bin/python" ]; then
    python3 -m venv "$VENV"
    "$VENV/bin/pip" install --quiet --upgrade pip
    "$VENV/bin/pip" install --quiet meshcore prompt_toolkit bleak paho-mqtt faster-whisper pyinstaller
fi
"$VENV/bin/python" -c "import paho.mqtt" 2>/dev/null || "$VENV/bin/pip" install --quiet paho-mqtt

rm -rf "$WORK" "$OUT/$NAME"
mkdir -p "$WORK" "$OUT/$NAME"
sed 's/^DEFAULT_ADDRESS = .*/DEFAULT_ADDRESS = ""/' "$SRC" > "$WORK/meshchat.py"
cp "$HERE/../meshchat_web.py" "$WORK/"

"$VENV/bin/pyinstaller" --onedir --name meshchat --clean --noconfirm \
    --collect-submodules meshcore --collect-submodules bleak --collect-submodules dbus_fast \
    --collect-all faster_whisper --collect-all ctranslate2 --collect-all tokenizers \
    --collect-all av --collect-all onnxruntime \
    --distpath "$WORK/dist" --workpath "$WORK/pyi" --specpath "$WORK" \
    "$WORK/meshchat.py" >"$WORK/pyinstaller.log" 2>&1 || { tail -30 "$WORK/pyinstaller.log"; exit 1; }

mv "$WORK/dist/meshchat" "$OUT/$NAME/app"
cp "$HERE/README.txt" "$OUT/$NAME/"
cp "$HERE/install-voice.sh" "$OUT/$NAME/install.sh"
cat >> "$OUT/$NAME/README.txt" <<'TXT'


Voice input
-----------
This package includes offline speech recognition. In meshchat type  /.  (or /voice),
speak, and pause; the words appear in the input line for you to check and send.
The first use downloads the voice model (about 145 MB, needs internet once);
after that it works offline. It uses your default microphone (set it in Sound
settings). Recording needs parecord or arecord, which Linux Mint already has.
To check the microphone without a companion, run:  meshchat --voice-test
TXT
chmod +x "$OUT/$NAME/install.sh"
tar -C "$OUT" -czf "$OUT/$NAME-linux-x86_64.tar.gz" "$NAME"
echo "built $OUT/$NAME-linux-x86_64.tar.gz"
