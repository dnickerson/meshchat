#!/bin/bash
# Install meshchat for the current user (no sudo needed).
set -e
cd "$(dirname "$0")"
mkdir -p "$HOME/.local/bin"
install -m 755 meshchat "$HOME/.local/bin/meshchat"
echo "Installed to $HOME/.local/bin/meshchat"
case ":$PATH:" in
  *":$HOME/.local/bin:"*) echo "Start it by typing: meshchat" ;;
  *) echo "Open a new terminal (or log out and back in), then type: meshchat"
     echo "If that still says 'command not found', run: $HOME/.local/bin/meshchat" ;;
esac
