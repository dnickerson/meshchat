# meshchat

A terminal chat and admin client for [MeshCore](https://github.com/meshcore-dev/MeshCore)
LoRa mesh radios. It talks to your MeshCore **companion** radio over Bluetooth, from a
Linux computer.

- Private messages, channels and room servers, with delivery confirmation and retries
- Repeater admin: log in, run repeater commands, battery and health checks of the whole mesh
- `/health`, `/report`, `/trend` (battery trends), `/neighbors`, `/discover`, `/trace`, `/map`
- Solar-aware battery trends: automatic repeater checks after dark and before dawn, the
  companion's own battery logged every 15 minutes, "at rest" levels that ignore the
  daytime charging push
- `/help <words>` searches the help
- A walk-test bot that answers with how well it heard you (SNR, RSSI, hops, route)
- Desktop notifications, optional offline voice input (`/.`)
- `/update` installs new versions from this repository's releases

## Install (Linux, x86-64, no Python needed)

Download `meshchat-linux-x86_64.tar.gz` (or `meshchat-voice-linux-x86_64.tar.gz` for voice
input) from the [latest release](https://github.com/dnickerson/meshchat/releases/latest), then:

```
tar xzf meshchat-linux-x86_64.tar.gz
cd meshchat
./install.sh
meshchat --scan                 # find your companion
meshchat <address> --pin <PIN>  # first time: pair and connect
```

After that, just type `meshchat`. Type `/help` for all commands. New versions are announced
when meshchat starts; type `/update` to install one.

Needs a Linux with glibc 2.39 or newer (for example Linux Mint 22 or Ubuntu 24.04) and Bluetooth.

## Run from source

```
pip install meshcore prompt_toolkit bleak        # faster-whisper too, for voice input
python3 meshchat.py
```

## Window version (Linux and Windows)

`meshchat_gui.py` is a window for the same chat, bot and log. Keep it next to `meshchat.py`,
with Python 3.12 or newer:

```
pip install meshcore prompt_toolkit
python3 meshchat_gui.py          # on Windows: py meshchat_gui.py
```

It asks for the serial port (for example `COM5` or `/dev/ttyACM0`) or the Bluetooth address
of the companion. Quit the terminal version first: the radio takes one program at a time.

## Publishing a new version (maintainer)

```
package/release.sh 1.1.0 "what changed"
```

It sets the version, builds both packages, and publishes them as a GitHub release.
