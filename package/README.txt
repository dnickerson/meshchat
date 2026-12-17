meshchat - terminal chat for a MeshCore companion radio over Bluetooth
=======================================================================

No Python needed. This is one self-contained program for 64-bit Linux
(Intel/AMD, with a 2024-or-newer distribution such as Ubuntu 24.04+, Mint 22+,
Fedora 40+, Debian 13+).

Your companion must be running the Bluetooth (BLE) companion firmware.


1. Install
----------
In a terminal, in this folder:

    ./install.sh

That copies meshchat to ~/.local/bin. (Or just run ./meshchat from here.)


2. Pair the companion (first time only)
---------------------------------------
- Disconnect the companion from your phone (the MeshCore app). A companion
  accepts only one Bluetooth connection at a time.
- Open your Bluetooth settings, choose the device named "MeshCore-...", and
  pair. When asked for a PIN, enter the one shown on the companion's screen
  (the default is 123456 if it has no screen).

  From a terminal instead:   bluetoothctl
                             scan on        (wait for MeshCore-..., note its address)
                             pair XX:XX:XX:XX:XX:XX
                             trust XX:XX:XX:XX:XX:XX
                             quit


3. Run
------
    meshchat

The first time, it looks for a nearby MeshCore companion and remembers it.
If there are several, it asks which one is yours. You can also name one:

    meshchat MeshCore-MyName        or     meshchat XX:XX:XX:XX:XX:XX
    meshchat --scan                 (list nearby Bluetooth devices)

Type a message and press Enter. Type /help for all commands, Tab completes
commands and names, /quit or Ctrl+D exits.


Files
-----
    ~/.config/meshchat/settings.json    remembered companion, preferences
    ~/.config/meshchat/passwords.json   saved repeater/room passwords (only you can read it)
    ~/.local/share/meshchat/chat.log    log of every message


Troubleshooting
---------------
"could not connect"   - Is the phone app still connected? Close it or turn off
                        the phone's Bluetooth. Is the computer's Bluetooth on?
"no MeshCore companion found" - move closer, check it is switched on, and that
                        it runs BLE firmware (not the USB-only build).
Wrong companion remembered - delete the "address" line from settings.json.
"GLIBC ... not found"  - your Linux is older than this build supports.
