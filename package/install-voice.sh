#!/bin/bash
# Install meshchat (with voice) for the current user (no sudo needed).
set -e
cd "$(dirname "$0")"
DEST="$HOME/.local/share/meshchat-app"
rm -rf "$DEST"
mkdir -p "$DEST" "$HOME/.local/bin"
cp -a app/. "$DEST/"
ln -sf "$DEST/meshchat" "$HOME/.local/bin/meshchat"
echo "Installed to $DEST (command: $HOME/.local/bin/meshchat)"
case ":$PATH:" in
  *":$HOME/.local/bin:"*) echo "Start it by typing: meshchat" ;;
  *) echo "Open a new terminal (or log out and back in), then type: meshchat"
     echo "If that still says 'command not found', run: $HOME/.local/bin/meshchat" ;;
esac
