#!/home/dana/.local/share/meshcore-cli/bin/python
"""meshchat - a terminal chat client for a MeshCore companion over Bluetooth.

Usage:  meshchat [BLE address or name] [--pin PIN] [--scan] [--log FILE | --no-log]
                 [--voice-test]

A companion that isn't paired yet is paired first: meshchat asks for the PIN on its
screen (or give it with --pin).

Type a message and press Enter to send it to the current chat. Tab completes
commands and names. Partial names work everywhere (e.g. /to jer).

Chatting
  /to <name>         chat privately with a contact
  /ch <n|name>       chat on a channel (e.g. /ch 0  or  /ch tree)
  /room <name> [password]
                     log in to a room server and post there; posts are kept for
                     members who are offline. The password is saved once it works.
  /back              go back to the last person who messaged you, or the previous chat
  /history [n]       recent lines of the current chat from the chat log
  /find <text>       messages with this text or sender, in every chat (Ctrl+F; press it
                     again to go back to what you were typing)
  /split [right | below | off]
                     open a second pane for everything outside the current chat: other
                     channels and people, all adverts, paths, battery readings (needs
                     the kitty terminal with allow_remote_control, or tmux)
  /refresh  (/r)     collect messages waiting on the companion
  /retries [d] [f]   delivery attempts for private messages: d along the saved route,
                     then f by flood (default 4 3; saved)
  /. or /voice       speak a message (stops when you pause, or press Enter); the words
                     go in the input line to check and send. /voice auto on|off sends
                     them right away. (Ctrl+Space / F2 too, if your keyboard allows.)

Contacts
  /contacts [name|distance|hops]
                     list contacts with hops and distance, sorted (default: name)
  /channels          list channels
  /channels add #name | remove <name>
                     join or leave a hashtag channel (e.g. /channels add #test)
  /channels keep [#name [off]]
                     keep the last 50 messages of a hashtag channel, so that people can
                     catch up: "missed" posted there, or sent to this companion, gets
                     them up to 10 they haven't been sent yet; "missed 5" the last 5 (up
                     to 20). Answered privately, once per 10 min each (no name: list; saved)
  /manage <name> [action]
                     everything about a contact: type, position and distance, last
                     advert, hops away, routes, public key. Actions: ping, telemetry,
                     share, export (contact card), reset (forget route), remove
  /info <name>       the details part of /manage
  /heard [name]      contacts by when they were last heard
  /add [name|key]    list or add pending contacts (when auto-add is off)
  /remove <name>     remove a contact from the companion
  /trim [days] | keep <count> | undo
                     remove contacts not heard for some days (default 7), or the oldest
                     until <count> are left; shows them and asks first. Keeps favourites,
                     people you've messaged, saved logins and this mesh's repeaters

Mesh and routes
  /ping <name>       round trip time, and the route there and back
  /discover          which REPEATERS are in direct range right now, and how well each
                     hears you (only repeaters answer; use /ping for rooms and people).
                     Every run is saved. /discover note <label> tags the run (e.g.
                     /discover note 5.6 dBi antenna); /discover history averages the
                     saved runs per label (or per day) to compare antennas or spots
  /trace [target]    trace a route (contact or hop1,hop2,...) with the signal per hop
  /path [name] [...] show or set a contact's route (hops | direct | flood | best)
  /bestpath [name]   try candidate routes, compare them, and offer to keep the best
  /flood             forget the route to the current contact (next message floods)
  /analyze [name]    mesh report: activity, problems, routing (no radio traffic)
  /showadverts [all|new|off]
                     which adverts FROM OTHER nodes to show as they arrive (saved)

Repeaters and rooms
  /health [name|all] battery, uptime, noise, signal and queue of this mesh's repeaters
                     and rooms heard this week: those within 6.2 miles, or with a saved
                     password (all: the wider region's too; name: just that one)
  /health auto [on|off]
                     check them all by itself an hour after sunset and 45 minutes
                     before sunrise, while meshchat runs: battery readings with no
                     sun on the panels, for /trend (on by default; saved)
  /report [room]     check them all, then post a short mesh health report to TTRoom
                     (or the room named); shows it first and asks before posting
  /report to [name | off]
                     send /report and /trend post by message to these contacts instead
                     of to a room (saved)
  /trend [name]      battery trend from saved checks: drain per hour in the dark,
                     charge per hour in sunlight, net per day, level at rest (the
                     last reading after dark; sun pushes it up), days left (no name: all,
                     this companion included; /trend companion for just this one:
                     charging or draining now, plus the same day/night figures)
  /trend [name] post [room]   ...and post it to TTRoom (asks first)
  /map route [name]  the path of the latest message (from that name) drawn on the map,
                     with its repeaters in order. Repeaters that aren't in your contacts
                     are named from the adverts in the chat log
  /map web [on | off]   meshchat as a web page: chats and the map, for your other
                     devices (only ones with your own Tailscale login; saved).
                     Its Repeaters tab checks and controls repeaters
  /map [repeaters]   every contact that shares its position on a map in your browser,
                     like the app's map (tick boxes show/hide each kind), with
                     who-hears-whom links (from /neighbors) and walk-test points
                     (repeaters: only repeaters and rooms)
  /bat <name>        battery of a repeater (or every match, e.g. /bat tt)
  /telemetry [name]  battery, temperature, position and sensors of a node (no name:
                     this companion)
  /neighbors <name>  which repeaters a repeater hears directly, with signal quality
                     (repeaters only; room servers don't keep this list)
  /gps <name> [on | off | wait | setloc | advert none|share|prefs]
                     a repeater's GPS: fix and satellites, saved position and
                     whether its adverts include it (needs admin). wait: check
                     every 30 s until it has a fix; setloc: save the GPS position
                     (only with a fix); advert prefs: adverts send the saved position
  /altitude <name> [ground [<feet>]]
                     how high its GPS says it is, in feet above sea level, and above the
                     ground once that is known. ground: look up the ground's height there
                     (asks first: sends its position to the US Geological Survey), or
                     type it in feet
  /altitude correction [<feet>]
                     added to every GPS altitude. Many GPS receivers don't measure from sea
                     level; to find it, take a node whose height you know (saved)
  /admin <name> [password]
                     the repeater's own command line (get tx, clock sync, advert ...);
                     the password is saved once it works. /done to leave.

This companion
  /companion         its settings: radio, power, battery, clock, channels ...
  /pubkey [name]     show your public key, or a contact's (part of the name is enough),
                     and copy it to the clipboard (safe to share)
  /companion key     show its private key (asks first; keep it secret)
  /companion gps [on|off]
                     its GPS receiver (off saves battery; a node that stays put
                     needs only /location)
  /companion agc [seconds]
                     how often the radio resets its automatic gain control, so a
                     loud nearby signal can't leave it "deaf" (0 = never)
  /companion rxgain [on|off]
                     receive boost (helps a "deaf" radio hear weak signals; on is
                     the firmware default; needs companion firmware v1.14 or newer)
  /location [<lat> <lon> | off | share on|off]
                     its position (needed for distances; private unless shared)
  /advert [flood]    announce yourself: to radios in direct range, or "flood" for the
                     whole mesh (e.g. after a name change)
  /notify [all|dm|off] [sound on|off]
                     desktop pop-ups: dm (default) = private messages, room posts and
                     channel mentions of you; all = every message; off (saved)
  /spell [on | off | add <word> | remove <word>]
                     misspelled words are underlined as you type; F7 fixes the last one
                     (again: next suggestion, then your spelling). On by default; saved

Observer feed (off until you turn it on)
  /observer          feed what this companion hears to MeshCore observer networks; shows
                     their state. Needs paho-mqtt (pip install paho-mqtt)
  /observer region <code>   your area: the nearest big airport, e.g. CLT (do this first)
  /observer list | on <network> | off [network]
                     the networks; start one (asks first), or stop one or all (saved)
  /observer add <name> <url> [token | <user>]  |  remove <name>
                     another network, e.g. wss://host:443/ or mqtts://host:8883

Walk-test bot (leave meshchat running at home, walk with another companion)
  /bot on <contact>  auto-reply to that contact's messages with how they were heard:
                     SNR, RSSI, hops, route back, distance (if it shares position).
                     They text: anything = signal test, "stats" = their summary,
                     "ping" = round-trip time, "trace" = signal at each repeater
                     on the way, "trend" = battery trend, "route" = their meshkit.app
                     route link (or the repeaters their DM came through), "report" = battery of every repeater and room (a
                     check up to 30 minutes old is reused), "help" = this list. The
                     setting is saved.
  /ack on <place> | off   answer tests on #test with the meshkit.app route link MeshKit's
                     bot made for them, or "@[name] N hops to <place>" if it made none
  /ack link on | mine [name] | off   mine: pass on only links whose route goes through your
                     own repeaters, those whose names start with TT (or the name given);
                     off: always answer with N hops
  /ack hops on | off   off: answer only with a link, and stay silent if there is none
  /bot off | add <contact> | remove <contact> | stats
                     Every test is also saved to walktest.csv (for a coverage map).

  /update            install the newest meshchat from GitHub (checked once a day at
                     start; /update check off stops that)     /version  this version
A short line that starts with a command name but has no "/" (like "contacts") is not
sent; enter it again to send it as a message.

  /help [words]      this help, or only the parts that mention all the words
                     (e.g. /help battery, /help trend post)    /quit  exit (or Ctrl+D)

Files: a chat log of every message and advert, with the repeaters each one came through
(change with --log, or --no-log); settings, saved
passwords (readable only by you) and input history in ~/.config/meshchat/.
With no address given, meshchat finds a nearby companion and remembers it.
For a companion on a USB cable (USB companion firmware): meshchat usb, or its port, e.g.
meshchat /dev/ttyACM0. It waits for the companion and reconnects if it is unplugged.
"""

import argparse
import asyncio
import contextvars
import base64
import csv
import builtins
from html import escape
import hashlib
import io
import json
import math
import os
import random
import select
import shlex
import shutil
import re
import sys
import tempfile
import threading
import time

from meshcore import MeshCore, EventType
from prompt_toolkit import PromptSession
from prompt_toolkit.application.current import get_app
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import FileHistory
from prompt_toolkit.patch_stdout import patch_stdout
from prompt_toolkit.utils import get_cwidth

DEFAULT_ADDRESS = ""   # built-in companion address (empty: use the saved or scanned one)
MAX_BYTES = 150                         # MeshCore text messages are limited to about this


def fit(text, limit=MAX_BYTES):
    """Cut text to what one radio message holds (bytes, without splitting a character)."""
    return text.encode()[:limit].decode(errors="ignore")
VERSION = "1.2.0"                       # set by package/release.sh
UPDATE_REPO = "dnickerson/meshchat"     # GitHub repository whose releases /update installs
FROZEN = getattr(sys, "frozen", False)   # True when running as a packaged single-file program
if FROZEN:
    DEFAULT_LOG_FILE = os.path.expanduser("~/.local/share/meshchat/chat.log")
else:
    # realpath: when started through a symlink (~/.local/bin/meshchat), log next to the real file
    DEFAULT_LOG_FILE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "chat.log")
CONFIG_DIR = os.path.expanduser("~/.config/meshchat")
PASSWORD_FILE = os.path.join(CONFIG_DIR, "passwords.json")
SETTINGS_FILE = os.path.join(CONFIG_DIR, "settings.json")
HISTORY_FILE = os.path.join(CONFIG_DIR, "history")
DEFAULT_RETRIES = {"direct": 4, "flood": 3}   # attempts along a saved path, then by flood

# ANSI colors
DIM, BOLD, CYAN, GREEN, YELLOW, RED, MAGENTA, BLUE, RESET = (
    "\033[2m", "\033[1m", "\033[36m", "\033[32m", "\033[33m", "\033[31m", "\033[35m",
    "\033[34m", "\033[0m")

CONTACT_SORTS = ("name", "distance", "hops")    # /contacts <sort>
CONTACT_TYPES = {1: "chat", 2: "repeater", 3: "room", 4: "sensor"}
TXT_CLI_DATA = 1                        # message type a repeater uses for command-line replies
MAX_CHANNELS = 40
FEET = 0.3048                    # metres
ADMIN_REPLY_TIMEOUT = 8.0
METERS_PER_MILE = 1609.344
LOCAL_RADIUS_MI = 6.2     # /health, /report and the automatic checks: repeaters this close are "this mesh"
GPS_WAIT_EVERY, GPS_WAIT_MAX = 30, 15 * 60   # /gps <name> wait: poll interval, give up after
TRACE_DEFAULT_TIMEOUT = 7.5
TRACE_PROBE_GAP = 0.25

COMMANDS = ["/to", "/ch", "/back", "/contacts", "/channels", "/flood", "/retries",
            "/refresh", "/history", "/find", "/split", "/showadverts", "/heard", "/info", "/analyze",
            "/trace", "/bestpath", "/path",
            "/add", "/remove", "/trim", "/bat", "/health", "/admin", "/room", "/done",
            "/manage", "/ping", "/telemetry", "/location", "/neighbors", "/gps", "/altitude", "/discover",
            "/advert", "/notify", "/spell", "/bot", "/ack", "/report", "/trend", "/map", "/observer", "/companion", "/pubkey", "/voice", "/update", "/version", "/help", "/quit"]
# a short line starting with one of these is probably a command typed without its "/"
COMMAND_WORDS = {c[1:] for c in COMMANDS} | {"q", "exit", "r", "h", "adverts", "settings"}
CONTACT_ARG_CMDS = {"/manage", "/pubkey", "/ping", "/telemetry", "/to", "/heard", "/info", "/remove", "/trace", "/bestpath", "/path"}
REPEATER_ARG_CMDS = {"/bat", "/health", "/admin", "/room", "/neighbors", "/gps", "/altitude"}  # complete repeater/room names
ADMIN_COMMANDS = [
    "ver", "clock", "clock sync", "advert", "neighbors", "gps", "gps off", "gps setloc",
    "get tx", "get radio", "get repeat", "get advert.interval", "get flood.advert.interval",
    "get agc.reset.interval", "get radio.rxgain", "get lat", "get lon",
    "set tx ", "set repeat ", "tempradio ", "reboot",
]


def stamp(ts=None):
    now = time.time()
    if ts and (now - 30 * 86400) <= ts <= (now + 3600):
        return time.strftime("%H:%M", time.localtime(ts))
    return time.strftime("%H:%M", time.localtime(now))


_SGR = re.compile(r"\x1b\[[0-9;]*m")                       # colours meshchat itself uses
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")    # everything else a terminal obeys


def clean_text(s):
    """Remove control characters (escape sequences etc.) from text that came off the mesh."""
    return _CONTROL.sub("", s) if isinstance(s, str) else s


def clean_screen(s):
    """Keep meshchat's own colours but drop any other control sequence, so names and
    messages from the mesh can't move the cursor, retitle the window, etc."""
    parts, codes = _SGR.split(s), _SGR.findall(s)
    return "".join(clean_text(p) + (codes[i] if i < len(codes) else "") for i, p in enumerate(parts))


_WRAP_UNIT = re.compile(r"(?:\x1b\[[0-9;]*m|[^\s,])*(?:,|\s+|$)")   # may break after a space or comma


def wrap_screen(s, width):
    """Wrap text at spaces and commas (paths have no spaces), ignoring colour codes and
    counting emoji as two columns. Continuation lines are indented: under the text after a
    time, or under the second column of a "name    description" line. A word longer than a line (a key, a link)
    is left for the terminal to wrap, so that it still copies in one piece."""
    if width < 10:
        return s
    cols = lambda t: sum(max(0, get_cwidth(ch)) for ch in _SGR.sub("", t))
    out = []
    for line in s.expandtabs(4).split("\n"):
        if cols(line) <= width:
            out.append(line)
            continue
        plain = _SGR.sub("", line)
        lead = len(plain) - len(plain.lstrip())
        column = re.match(r"\s*\S+(?: \S+)*\s{2,}(?=\S)", plain)
        if re.match(r"\d\d:\d\d ", plain):
            indent = 6
        elif column and cols(column.group()) <= width // 2:
            indent = cols(column.group())
        else:
            indent = min(lead if lead > 10 else lead + 2, width // 2)
        cur, used, empty = "", 0, True               # empty: no word on this line yet
        for unit in _WRAP_UNIT.findall(line):
            core = unit.rstrip()
            n = cols(core)
            if n and not empty and used + n > width:
                out.append(cur.rstrip())
                cur, used, empty = " " * indent, indent, True
            dropped = used + cols(unit) > width and unit != core
            if dropped:                              # its trailing spaces don't fit
                unit = core
            cur, used = cur + unit, used + cols(unit)
            if dropped and not (empty and not n):    # so the next word must not follow it here
                used = max(used, width)
            if used > width:                         # where the terminal's own wrapping ends
                used = (used - 1) % width + 1
            empty = empty and not n
        out.append(cur)
    return "\n".join(out)


def help_lines(lines):
    """Help lines as written, or in a narrow window with each description joined into one
    line, so that it wraps to the window instead of breaking twice."""
    if shutil.get_terminal_size().columns >= 90:
        return list(lines)
    out = []
    for line in lines:
        described = out and re.match(r" {15,}\S|\s+\S+(?: \S+)*\s{2,}\S", out[-1])
        if re.match(r" {15,}\S", line) and described:
            out[-1] += " " + line.strip()
        else:
            out.append(line)
    return out


# where the output of a command started from a repeater panel goes, instead of the screen
PANEL = contextvars.ContextVar("panel", default=None)


def print(*args, **kwargs):
    if PANEL.get():
        PANEL.get()(kwargs.get("sep", " ").join(str(a) for a in args))
        return
    """print() with every text argument passed through clean_screen, wrapped to the window."""
    args = [clean_screen(a) if isinstance(a, str) else a for a in args]
    if len(args) == 1 and isinstance(args[0], str) and sys.__stdout__ and sys.__stdout__.isatty():
        args[0] = wrap_screen(args[0], shutil.get_terminal_size().columns)
    builtins.print(*args, **kwargs)


LOG_MAX = {"chat": 5_000_000, "packets": 20_000_000}     # bytes before a log is rotated
LOG_KEEP = 5                                             # old files kept: .1 (newest) to .5


def rotate_log(path, limit):
    """Once path reaches limit bytes: path -> path.1 -> ... -> path.5, the oldest dropped."""
    try:
        if os.path.getsize(path) < limit:
            return
        for i in range(LOG_KEEP - 1, 0, -1):
            if os.path.exists(f"{path}.{i}"):
                os.replace(f"{path}.{i}", f"{path}.{i + 1}")
        os.replace(path, f"{path}.1")
    except OSError:
        pass


def open_log(path):
    """A log and its rotated files as one text stream, oldest first. OSError if there is none."""
    parts = []
    for name in [f"{path}.{i}" for i in range(LOG_KEEP, 0, -1)] + [path]:
        try:
            with open(name, encoding="utf-8", errors="ignore") as f:
                parts.append(f.read())
        except FileNotFoundError:
            continue
    if not parts:
        raise FileNotFoundError(path)
    return io.StringIO("".join(parts))


def log(direction, chat, who, text, log_file=DEFAULT_LOG_FILE):
    """Append one plain-text line to the chat log in local chronological order."""
    if not log_file:
        return
    when = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    # one entry, one line: a newline in a message or name must not start a forged entry
    chat, who, text = (clean_text(re.sub(r"[\r\n]+", " ", str(v))) for v in (chat, who, text))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
        rotate_log(log_file, LOG_MAX["chat"])
        fd = os.open(log_file, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as f:
            f.write(f"{when}  {direction:<4} {chat:<18} {who}: {text}\n")
    except OSError:
        pass


def info(text):
    print(f"{DIM}{stamp()}{RESET} {YELLOW}* {text}{RESET}")


def distance_text(meters):
    """A distance for display: miles, or feet when under a tenth of a mile."""
    miles = meters / METERS_PER_MILE
    return f"{meters / 0.3048:.0f} ft" if miles < 0.1 else f"{miles:.1f} mi"


def bearing_text(lat1, lon1, lat2, lon2):
    """Compass bearing (degrees and cardinal) from (lat1, lon1) to (lat2, lon2)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    deg = (math.degrees(math.atan2(y, x)) + 360) % 360
    dirs = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
    cardinal = dirs[round(deg / 45) % 8]
    return f"{deg:.0f}° {cardinal}"


def load_passwords():
    try:
        with open(PASSWORD_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_settings(settings):
    os.makedirs(os.path.dirname(SETTINGS_FILE), mode=0o700, exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


def save_passwords(pw):
    os.makedirs(os.path.dirname(PASSWORD_FILE), mode=0o700, exist_ok=True)
    fd = os.open(PASSWORD_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(pw, f, indent=2)


def battery_pct(mv):
    """Rough single-cell Li-ion state of charge from voltage (resting, no load)."""
    curve = [(4200, 100), (4100, 90), (4000, 80), (3900, 65), (3800, 50),
             (3700, 35), (3600, 20), (3500, 10), (3400, 5), (3300, 0)]
    if mv >= curve[0][0]:
        return 100
    for (v_hi, p_hi), (v_lo, p_lo) in zip(curve, curve[1:]):
        if mv >= v_lo:
            return round(p_lo + (p_hi - p_lo) * (mv - v_lo) / (v_hi - v_lo))
    return 0


def sun_times(lat, lon, t):
    """(sunrise, sunset) as epoch seconds on t's local date at lat/lon (NOAA sunrise
    equation, within a few minutes), or None during polar day/night."""
    import calendar
    lt = time.localtime(t)
    jd = calendar.timegm((lt.tm_year, lt.tm_mon, lt.tm_mday, 12, 0, 0)) / 86400 + 2440587.5
    j = round(jd - 2451545.0) - lon / 360
    m = (357.5291 + 0.98560028 * j) % 360
    mr = math.radians(m)
    c = 1.9148 * math.sin(mr) + 0.02 * math.sin(2 * mr) + 0.0003 * math.sin(3 * mr)
    lam = math.radians((m + c + 180 + 102.9372) % 360)
    transit = 2451545.0 + j + 0.0053 * math.sin(mr) - 0.0069 * math.sin(2 * lam)
    dec = math.asin(math.sin(lam) * math.sin(math.radians(23.4397)))
    phi = math.radians(lat)
    cos_w = (math.sin(math.radians(-0.833)) - math.sin(phi) * math.sin(dec)) / (math.cos(phi) * math.cos(dec))
    if not -1 <= cos_w <= 1:
        return None
    w = math.degrees(math.acos(cos_w)) / 360
    return ((transit - w - 2440587.5) * 86400, (transit + w - 2440587.5) * 86400)


def is_dark(t, lat=None, lon=None):
    """True when a solar panel gives no useful charge, so the battery reads at rest:
    from sunset until half an hour after sunrise (or 17:30-08:00 without a location)."""
    st = sun_times(lat, lon, t) if lat or lon else None
    if st is None:
        h = time.localtime(t).tm_hour + time.localtime(t).tm_min / 60
        return h >= 17.5 or h < 8
    rise, sett = st
    return t < rise + 30 * 60 or t > sett


def bat_text(mv):
    pct = battery_pct(mv)
    color = GREEN if pct >= 50 else (YELLOW if pct >= 20 else RED)
    return f"{color}{mv / 1000:.2f} V ~{pct}%{RESET}"


def uptime_text(secs):
    d, rem = divmod(int(secs), 86400)
    h, rem = divmod(rem, 3600)
    return f"{d}d {h}h" if d else f"{h}h {rem // 60}m"


class SafeFileHistory(FileHistory):
    """Persistent command history that strips inline passwords from /admin and /room."""

    def __init__(self, filename, chat):
        os.makedirs(os.path.dirname(filename), mode=0o700, exist_ok=True)
        os.close(os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600))
        os.chmod(filename, 0o600)
        super().__init__(filename)
        self.chat = chat

    def append_string(self, string):
        if self.chat.asking:            # answers to passwords and y/N questions aren't history
            return
        stripped = string.strip()
        if self.chat.admin_key is not None and "password" in stripped.lower():
            return                      # e.g. "password <new>" or "set guest.password ..."
        if stripped.startswith(("/admin ", "/room ")):
            cmd, _, arg = stripped.partition(" ")
            is_room = cmd == "/room"
            name, pw = self.chat.split_name_password(arg.strip(), room_only=is_room)
            if pw is not None:
                string = f"{cmd} {name}"
        super().append_string(string)


# ---------- spell check ----------
SPELL_FILES = ("/usr/share/dict/words", "/usr/share/dict/american-english")
SPELL_JARGON = set("""meshcore meshchat meshtastic lora repeater repeaters treetops rx tx snr rssi dbi dbm
    advert adverts unscoped telemetry firmware bluetooth esp heltec wifi gps mqtt app apps ok lol yall y'all
    haha hmm yep nope gonna wanna gotta btw fyi thx pls hi hey ack pong bot bots online offline email
    emoji solar noon admin""".split())
SPELL_COMMON = set("""the be to of and a in that have it for not on with he as you do at this but his by from
    they we say her she or an will my one all would there their what so up out if about who get which go me
    when make can like time no just him know take people into year your good some could them see other than
    then now look only come its over think also back after use two how our work first well way even new want
    because any these give day most us is are was were been has had did said does going here where why very
    much more really still should through before again between both down off too yes please thanks tomorrow
    today tonight morning night message received receive heard hear test signal antenna battery house tree
    near local right left until while might maybe probably definitely separate weather channel room""".split())


def spell_cost(a, b, limit=2.0):
    """How different two words are; the usual slips (swapped or doubled letters, a wrong
    vowel) count a little less than other changes. More than limit: limit + 1."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    before, prev = None, list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            drop = 0.8 if i > 1 and a[i - 2] == x else 1
            add = 0.8 if j > 1 and b[j - 2] == y else 1
            swap = 0 if x == y else 0.9 if x in "aeiou" and y in "aeiou" else 1
            best = min(prev[j] + drop, cur[j - 1] + add, prev[j - 1] + swap)
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y and x != y:
                best = min(best, before[j - 2] + 0.8)
            cur.append(best)
        if min(cur) > limit:
            return limit + 1
        before, prev = prev, cur
    return prev[-1]


class Speller:
    """Finds misspelled words with the system's word list; works offline."""

    def __init__(self, files=SPELL_FILES):
        self.files = files
        self.words = None            # loaded when first needed; an empty set: no word list
        self.extra = set()           # the user's own words, and names on the mesh

    def load(self):
        if self.words is None:
            self.words = set()
            for path in self.files:
                try:
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        self.words = {w.strip().lower() for w in f} | SPELL_JARGON
                    break
                except OSError:
                    continue
        return self.words

    def knows(self, word):
        w = word.lower()
        if w.endswith("'s"):
            w = w[:-2]
        return len(w) < 2 or w in self.load() or w in self.extra

    def mistakes(self, text, cursor=None):
        """[(start, word)] of misspelled words, without the one being typed at the cursor.
        Codes, links, @mentions, #channels, CAPITALS and names in mid-sentence are skipped."""
        if not self.load():
            return []
        text = text.replace("\u2019", "'")
        plain = re.sub(r"@\[[^\]]*\]", lambda m: " " * len(m.group()), text)
        out = []
        for tok in re.finditer(r"\S+", plain):
            if re.search(r"[0-9@#/\\_=<>]|\w\.\w", tok.group()):
                continue
            starts = not plain[:tok.start()].strip() or plain[:tok.start()].rstrip()[-1] in ".!?"
            for m in re.finditer(r"[^\W\d_]+(?:'[^\W\d_]+)*", tok.group()):
                w, at = m.group(), tok.start() + m.start()
                if not w.isascii() or (w[1:] != w[1:].lower()) or (w[0].isupper() and not (starts and m.start() == 0)):
                    continue
                if cursor is not None and at < cursor <= at + len(w) and cursor == len(text):
                    continue
                if not self.knows(w):
                    out.append((at, w))
        return out

    def suggest(self, word, count=4):
        """The most likely intended words, best first."""
        w = word.lower()
        found = []
        for c in self.load() | self.extra:
            if abs(len(c) - len(w)) > 2 or not (c[:1] == w[:1] or c[:1] in w[1:2] or c[1:2] == w[:1]):
                continue
            cost = spell_cost(w, c)
            if cost <= (2 if len(w) > 4 else 1):
                found.append((cost - (0.5 if c in SPELL_COMMON else 0), c[:1] != w[:1], "'" in c, c))
        best = [c for *_, c in sorted(found)[:count]]
        return [c[:1].upper() + c[1:] for c in best] if word[:1].isupper() else best


def spell_lexer(chat):
    """Underlines misspelled words in the input line."""
    from prompt_toolkit.lexers import Lexer

    class SpellLexer(Lexer):
        def invalidation_hash(self):             # redraw when the cursor leaves a word, too
            try:
                at = get_app().current_buffer.cursor_position
            except Exception:
                at = None
            return at, chat.spell_active(), len(chat.speller.extra)

        def lex_document(self, document):
            def line(n):
                text = document.lines[n]
                if n or not chat.spell_active(text):
                    return [("", text)]
                parts, at = [], 0
                for start, word in chat.speller.mistakes(text, document.cursor_position):
                    parts += [("", text[at:start]), ("ansired underline", text[start:start + len(word)])]
                    at = start + len(word)
                return parts + [("", text[at:])]
            return line

    return SpellLexer()


class ChatCompleter(Completer):
    """Tab completion for commands, contact names, channel names, and admin commands."""

    def __init__(self, chat):
        self.chat = chat

    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        if self.chat.admin_contact() is not None and not text.startswith("/"):
            low = text.lower()
            for acmd in ADMIN_COMMANDS:
                if acmd.startswith(low):
                    yield Completion(acmd, start_position=-len(text), display=acmd.strip())
            return
        if text.startswith("/") and " " not in text:
            for cmd in COMMANDS:
                if cmd.startswith(text):
                    yield Completion(cmd + " ", start_position=-len(text), display=cmd)
            return
        cmd, _, arg = text.partition(" ")
        arg_l = arg.lower()
        if cmd == "/ch":
            for idx, name in self.chat.channels.items():
                if name.lower().lstrip("#").startswith(arg_l.lstrip("#")) or str(idx) == arg:
                    yield Completion(name, start_position=-len(arg), display=f"{idx}: {name}")
        elif cmd == "/notify":
            for opt in ("all", "dm", "off", "sound on", "sound off"):
                if opt.startswith(arg_l):
                    yield Completion(opt, start_position=-len(arg), display=opt)
        elif cmd in ("/showadverts", "/adverts"):
            for mode in ("all", "new", "off"):
                if mode.startswith(arg_l):
                    yield Completion(mode, start_position=-len(arg), display=mode)
        elif cmd == "/contacts":
            for opt in CONTACT_SORTS:
                if opt.startswith(arg_l):
                    yield Completion(opt, start_position=-len(arg), display=opt)
        elif cmd == "/add":
            for key, c in getattr(self.chat.mc, "pending_contacts", {}).items():
                name = c.get("adv_name", "")
                if arg_l in name.lower() or arg_l in key.lower():
                    yield Completion(name or key, start_position=-len(arg),
                                     display=name or key[:12],
                                     display_meta=CONTACT_TYPES.get(c.get("type"), ""))
        elif cmd in CONTACT_ARG_CMDS or cmd in REPEATER_ARG_CMDS:
            if cmd == "/path" and " " in arg:
                _, _, rest = arg.rpartition(" ")
                rest_l = rest.lower()
                for opt in ("direct", "flood", "best"):
                    if opt.startswith(rest_l):
                        yield Completion(opt, start_position=-len(rest), display=opt)
                for c in sorted(self.chat.mc.contacts.values(), key=lambda c: c["adv_name"].lower()):
                    if c.get("type") not in (2, 3):
                        continue
                    name = c["adv_name"]
                    if rest_l in name.lower():
                        yield Completion(name, start_position=-len(rest), display=name,
                                         display_meta=CONTACT_TYPES.get(c.get("type"), ""))
                return
            for c in sorted(self.chat.mc.contacts.values(), key=lambda c: c["adv_name"].lower()):
                if cmd in REPEATER_ARG_CMDS and c.get("type") not in (2, 3):
                    continue
                if cmd == "/room" and c.get("type") != 3:
                    continue
                name = c["adv_name"]
                if arg_l in name.lower():
                    yield Completion(name, start_position=-len(arg), display=name,
                                     display_meta=CONTACT_TYPES.get(c.get("type"), ""))


VOICE_MODEL = "base.en"     # offline Whisper model; downloaded (~145 MB) on first use
VOICE_RATE = 16000
VOICE_CHUNK = 0.1           # seconds per level check
VOICE_SILENCE = 0.8         # stop after this much quiet once speech has started
VOICE_NO_SPEECH = 6.0       # give up if nothing is said for this long
VOICE_MAX = 20.0            # never record longer than this


def recorder_command():
    """A command that writes 16 kHz mono 16-bit raw audio from the default microphone to stdout."""
    import shutil
    if shutil.which("parecord"):
        return ["parecord", "--raw", "--format=s16le", f"--rate={VOICE_RATE}", "--channels=1",
                "--latency-msec=50"]
    if shutil.which("arecord"):
        return ["arecord", "-q", "-f", "S16_LE", "-r", str(VOICE_RATE), "-c", "1", "-t", "raw"]
    return None


class Voice:
    """Push-to-talk speech recognition, entirely offline (faster-whisper)."""

    def __init__(self):
        self.model = None
        self.state = None            # None, "loading", "listening", "transcribing"
        self.stop_event = None
        self.level = 0.0
        self.last_timing = None      # (seconds of audio, seconds to recognize)
        self.lock = asyncio.Lock()

    async def load(self, quiet=False):
        async with self.lock:
            return await self._load(quiet)

    async def _load(self, quiet):
        if self.model is not None:
            return True
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            if quiet:
                return False
            if FROZEN:
                info(f"{RED}voice recognition isn't included in this build of meshchat")
            else:
                info(f"{RED}voice needs faster-whisper; install it with: "
                     f"{sys.executable} -m pip install faster-whisper")
            return False
        self.state = "loading"
        if not quiet:
            info(f"loading voice model ({VOICE_MODEL}); the first time this downloads about 145 MB...")
        try:
            self.model = await asyncio.to_thread(
                WhisperModel, VOICE_MODEL, device="cpu", compute_type="int8")
        except Exception as e:
            if not quiet:
                info(f"{RED}could not load the voice model: {e}")
            return False
        finally:
            self.state = None
        return True

    async def record(self, on_update):
        """Record until the speaker pauses (or stop() is called).

        Returns raw audio trimmed to just after the last speech, b"" if nothing was
        said, or None if recording failed."""
        import numpy as np
        cmd = recorder_command()
        if cmd is None:
            info(f"{RED}no recorder found (need parecord or arecord)")
            return None
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        chunk_bytes = int(VOICE_RATE * VOICE_CHUNK) * 2
        audio, calib = bytearray(), []
        noise = None            # background level, keeps adapting until speech starts
        peak = 0.0              # recent speech loudness (slowly decays)
        heard, quiet, speech_end, elapsed = False, 0.0, 0, 0.0
        self.state, self.stop_event = "listening", asyncio.Event()
        try:
            while elapsed < VOICE_MAX and not self.stop_event.is_set():
                try:
                    data = await asyncio.wait_for(proc.stdout.readexactly(chunk_bytes), 2)
                except (asyncio.IncompleteReadError, asyncio.TimeoutError):
                    info(f"{RED}the microphone stopped sending audio")
                    break
                audio += data
                elapsed += VOICE_CHUNK
                rms = float(np.sqrt(np.mean(np.frombuffer(data, np.int16).astype(np.float32) ** 2)))
                if noise is None:                        # first 0.2 s: background level
                    calib.append(rms)
                    if len(calib) >= 2:
                        noise = sum(calib) / len(calib)
                    continue
                if not heard:
                    start = max(3 * noise, 300)
                    self.level = min(1.0, rms / (start * 4))
                    if rms > start:
                        heard, peak, speech_end = True, rms, len(audio)
                    else:
                        noise = 0.9 * noise + 0.1 * rms   # follow fans, hum, etc.
                        if elapsed >= VOICE_NO_SPEECH:
                            break
                else:
                    peak = max(peak * 0.97, rms)
                    end = max(2 * noise, 0.2 * peak, 250)  # well below your voice, above the room
                    self.level = min(1.0, rms / (peak * 1.2))
                    if rms > end:
                        quiet, speech_end = 0.0, len(audio)
                    else:
                        quiet += VOICE_CHUNK
                        if quiet >= VOICE_SILENCE:
                            break
                on_update()
        finally:
            if proc.returncode is None:
                proc.terminate()
            await proc.wait()
            self.state, self.level = None, 0.0
            on_update()
        if not heard:
            return b""
        keep = speech_end + int(VOICE_RATE * 0.3) * 2   # a little tail so last words aren't cut
        return bytes(audio[:keep])

    async def transcribe(self, audio, hint=""):
        import numpy as np
        samples = np.frombuffer(audio, np.int16).astype(np.float32) / 32768.0
        self.state = "transcribing"

        def run():
            segments, _ = self.model.transcribe(
                samples, language="en", beam_size=1, condition_on_previous_text=False,
                without_timestamps=True,
                initial_prompt=hint or None, vad_filter=False)
            return " ".join(seg.text.strip() for seg in segments).strip()
        try:
            return await asyncio.to_thread(run)
        finally:
            self.state = None

    def stop(self):
        if self.stop_event is not None:
            self.stop_event.set()


# ---------- self-update (packaged copies only) ----------
def version_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) or (0,)


def http_get(url, dest=None, timeout=15):
    """GET over HTTPS: the body as bytes, or saved to dest. Blocking; run in a thread."""
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": f"meshchat/{VERSION}",
                                               "Accept": "application/octet-stream, application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if dest is None:
            return r.read()
        with open(dest, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
    return None


def latest_release():
    """(version, {asset name: download url}) of the newest release, or raises."""
    data = json.loads(http_get(f"https://api.github.com/repos/{UPDATE_REPO}/releases/latest", timeout=8))
    return data["tag_name"].lstrip("v"), {a["name"]: a["browser_download_url"] for a in data.get("assets", [])}


def install_kind():
    """'single' (one-file program), 'voice' (folder with the voice libraries) or 'source'."""
    if not FROZEN:
        return "source"
    here = os.path.dirname(os.path.realpath(sys.executable))
    return "voice" if os.path.isdir(os.path.join(here, "_internal")) else "single"


def install_update(assets):
    """Download, verify and install the new version over this one. Blocking; returns a message."""
    import hashlib, tarfile, tempfile
    kind = install_kind()
    name = "meshchat-voice-linux-x86_64.tar.gz" if kind == "voice" else "meshchat-linux-x86_64.tar.gz"
    if name not in assets or "SHA256SUMS" not in assets:
        raise RuntimeError(f"the release has no {name}")
    exe = os.path.realpath(sys.executable)
    with tempfile.TemporaryDirectory(prefix="meshchat-update-", dir=os.path.dirname(os.path.dirname(exe))) as tmp:
        tgz = os.path.join(tmp, name)
        http_get(assets[name], tgz, timeout=60)
        sums = http_get(assets["SHA256SUMS"]).decode()
        want = next((ln.split()[0] for ln in sums.splitlines() if ln.strip().endswith(name)), None)
        h = hashlib.sha256()
        with open(tgz, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        if not want or h.hexdigest() != want:
            raise RuntimeError("the download is damaged (checksum mismatch); nothing was changed")
        with tarfile.open(tgz) as t:
            t.extractall(tmp, filter="data")
        if kind == "single":
            new = os.path.join(tmp, "meshchat", "meshchat")
            os.chmod(new, 0o755)
            staged = exe + ".new"
            shutil.copy2(new, staged)
            os.replace(staged, exe)                       # the running copy keeps working until exit
        else:
            app = os.path.dirname(exe)                    # ~/.local/share/meshchat-app
            new = os.path.join(tmp, "meshchat-voice", "app")
            old = app + ".old"
            shutil.rmtree(old, ignore_errors=True)
            staged = app + ".new"
            shutil.rmtree(staged, ignore_errors=True)
            shutil.copytree(new, staged, symlinks=True)
            os.rename(app, old)
            os.rename(staged, app)
            shutil.rmtree(old, ignore_errors=True)
    return name


# ---------- /observer: feed heard packets to MeshCore observer networks ----------
# url, and how to log in: "token" = a login signed by the companion itself, no account needed.
# The message format follows github.com/agessaman/meshcore-packet-capture (MIT).
OBSERVER_NETWORKS = {
    "letsmesh": {"url": "wss://mqtt-us-v1.letsmesh.net:443/", "auth": "token"},
    "letsmesh-eu": {"url": "wss://mqtt-eu-v1.letsmesh.net:443/", "auth": "token"},
    "meshmapper": {"url": "wss://mqtt.meshmapper.net:443/", "auth": "token"},
    "meshomatic": {"url": "wss://us-east.meshomatic.net:443/mqtt", "auth": "token"},
    "waev": {"url": "wss://mqtt.waev.app:443/", "auth": "token", "ttl": 3600, "retain": False},
}
OBSERVER_SCHEMES = {"mqtt": ("tcp", False, 1883), "mqtts": ("tcp", True, 8883),
                    "ws": ("websockets", False, 80), "wss": ("websockets", True, 443)}


def observer_url(url):
    """(host, port, transport, tls, path) of a broker address, or None if it isn't one."""
    from urllib.parse import urlsplit
    try:
        u = urlsplit(url)
        transport, tls, port = OBSERVER_SCHEMES[u.scheme.lower()]
        return (u.hostname, u.port or port, transport, tls, u.path or "/") if u.hostname else None
    except (KeyError, ValueError):
        return None


def observer_packet(raw, snr, rssi, name, key):
    """The message observers publish for one received packet, or None if it is cut short."""
    from datetime import datetime, timezone
    if len(raw) < 2:
        return None
    route, kind = raw[0] & 3, (raw[0] >> 2) & 15
    at = 5 if route in (0, 3) else 1                     # transport codes come before the path
    if len(raw) <= at:
        return None
    size, count = (raw[at] >> 6) + 1, raw[at] & 63
    path, payload = raw[at + 1:at + 1 + size * count], raw[at + 1 + size * count:]
    if len(path) < size * count:
        return None
    digest = hashlib.sha256(bytes([kind]) + (bytes([raw[at], 0]) if kind == 9 else b"") + payload)
    now = datetime.now(timezone.utc)
    msg = {"origin": name, "origin_id": key.upper(), "timestamp": now.isoformat(), "type": "PACKET",
           "direction": "rx", "time": now.strftime("%H:%M:%S"), "date": now.strftime("%d/%m/%Y"),
           "len": str(len(raw)), "packet_type": str(kind), "route": "FFDT"[route],
           "payload_len": str(len(payload)), "raw": raw.hex().upper(), "SNR": str(snr), "RSSI": str(rssi),
           "hash": digest.hexdigest()[:16].upper()}
    if route == 2:
        msg["path"] = ",".join(path[i:i + size].hex() for i in range(0, len(path), size))
    return msg


class Observer:
    """Sends every packet the companion hears to the chosen networks. Packets go out exactly
    as heard (channel and private texts stay encrypted); the private key stays in the radio."""
    STATUS_EVERY = 300
    RETRY = 120                                          # seconds before signing in again

    def __init__(self, chat):
        self.chat = chat
        self.links = {}          # network -> {"client", "state", "sent", "expires", "task"}
        self.device = None       # model and firmware, asked once

    @property
    def config(self):
        return self.chat.settings.get("observer", {})

    def network(self, name):
        return self.config.get("custom", {}).get(name) or OBSERVER_NETWORKS.get(name)

    @property
    def me(self):
        info_ = self.chat.mc.self_info or {}
        return info_.get("name", "?"), info_.get("public_key", "").upper()

    def topic(self, kind):
        return f"meshcore/{self.config['region']}/{self.me[1]}/{kind}"

    def start(self):
        """Connect to the networks that are on and not connected yet."""
        if not self.config.get("region"):
            return
        for name in self.config.get("on", []):
            if name not in self.links and self.network(name):
                link = self.links[name] = {"client": None, "state": "connecting", "sent": 0, "expires": 0}
                link["task"] = self.chat.spawn(self.run(name, link))

    def stop(self, name=None):
        """Disconnect. Returns the threads that finish it: an unreachable network can take a while."""
        ending = []
        for n in [name] if name else list(self.links):
            link = self.links.pop(n, None)
            if not link:
                continue
            link["task"].cancel()
            client = link["client"]
            if client is not None:
                if client.is_connected():
                    client.publish(self.topic("status"), self.status_text("offline"),
                                   retain=self.network(n).get("retain", True) if self.network(n) else True)
                client.disconnect()
                t = threading.Thread(target=client.loop_stop, daemon=True)
                t.start()
                ending.append(t)
        return ending

    async def token(self, net, host):
        """(login token, when it expires), signed inside the companion."""
        from Crypto.PublicKey import ECC
        from Crypto.Signature import eddsa
        now, key = int(time.time()), self.me[1]
        expires = now + net.get("ttl", 86400)
        b64 = lambda d: base64.urlsafe_b64encode(json.dumps(d, separators=(",", ":")).encode()).rstrip(b"=")
        text = b64({"alg": "Ed25519", "typ": "JWT"}) + b"." + b64(
            {"publicKey": key, "iat": now, "exp": expires, "aud": net.get("audience", host),
             "client": f"meshchat/{VERSION}"})
        why = "no answer"
        for attempt in range(3):         # another command in between can spoil a signature
            ev = await self.chat.mc.commands.sign(text)
            if ev.type != EventType.ERROR:
                sig = ev.payload.get("signature", b"")
                sig = bytes.fromhex(sig) if isinstance(sig, str) else bytes(sig)
                try:
                    eddsa.new(eddsa.import_public_key(bytes.fromhex(key)), "rfc8032").verify(text, sig)
                    return f"{text.decode()}.{sig.hex()}", expires
                except ValueError:
                    why = "the signature was wrong"
            else:
                why = str(ev.payload)
            await asyncio.sleep(1)
        raise RuntimeError(f"the companion couldn't sign the login ({why})")

    def status_text(self, status, stats=None):
        from datetime import datetime, timezone
        name, key = self.me
        s = self.chat.mc.self_info or {}
        msg = {"status": status, "timestamp": datetime.now(timezone.utc).isoformat(), "origin": name,
               "origin_id": key}
        if status == "online":
            msg.update(self.device or {"model": "unknown", "firmware_version": "unknown"})
            msg["radio"] = ",".join(str(s.get(k, 0)) for k in ("radio_freq", "radio_bw", "radio_sf", "radio_cr"))
            msg["client_version"] = f"meshchat/{VERSION}"
            if stats:
                msg["stats"] = stats
        return json.dumps(msg)

    async def stats(self):
        out = {}
        for query in ("get_stats_core", "get_stats_radio", "get_stats_packets"):
            try:
                ev = await getattr(self.chat.mc.commands, query)()
                if ev.type != EventType.ERROR:
                    out.update(ev.payload)
            except Exception:
                pass
        if "recv" in out:
            out["packets_received"], out["packets_sent"] = out["recv"], out.get("sent", 0)
        return out

    def login_result(self, name, link, error):
        """Runs in the event loop after each connection attempt or loss."""
        state = f"refused: {error}" if error else "connected"
        if state != link["state"]:
            link["state"] = state
            self.chat.log("STAT", "observer", name, state)
            info(f"{YELLOW if error else GREEN}observer {name}: {state}")
        link["changed"].set()

    async def run(self, name, link):
        """Keep one network connected: sign in, report status, renew the login in time."""
        try:
            import paho.mqtt.client as mqtt
        except ImportError:
            link["state"] = "needs paho-mqtt (pip install paho-mqtt)"
            info(f"{YELLOW}observer {name}: {link['state']}")
            return
        net = self.network(name)
        host, port, transport, tls, path = observer_url(net["url"])
        loop = asyncio.get_running_loop()
        link["changed"] = asyncio.Event()
        retain = net.get("retain", True)
        if self.device is None:
            try:
                q = (await self.chat.mc.commands.send_device_query()).payload or {}
                self.device = {"model": str(q.get("model", "unknown")), "firmware_version": str(q.get("ver", "unknown"))}
            except Exception:
                pass
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, transport=transport,
                             client_id=f"meshchat_{self.me[1][:14]}")
        # paho calls these from its own thread
        client.on_connect = lambda c, u, f, reason, p: loop.call_soon_threadsafe(
            self.login_result, name, link, str(reason) if reason.is_failure else None)

        def lost(c, u, f, reason, p):
            def note():
                if link["state"] == "connected":
                    link["state"] = "reconnecting"
            loop.call_soon_threadsafe(note)
        client.on_disconnect = lost
        client.reconnect_delay_set(5, 300)
        if tls:
            client.tls_set()
        if transport == "websockets":
            client.ws_set_options(path=path)
        client.will_set(self.topic("status"), self.status_text("offline"), retain=retain)
        started = False
        while True:
            try:
                if net["auth"] == "token" and (time.time() > link["expires"] - net.get("ttl", 86400) * 0.2
                                               or link["state"].startswith("refused")):
                    token, link["expires"] = await self.token(net, host)
                    client.username_pw_set(f"v1_{self.me[1]}", token)
                elif net["auth"] == "password" and not started:
                    client.username_pw_set(net.get("user", ""), self.chat.passwords.get(f"observer:{name}", ""))
                if not started:
                    link["client"] = client
                    client.connect_async(host, port, keepalive=55)
                    client.loop_start()
                    started = True
                if client.is_connected():
                    client.publish(self.topic("status"), self.status_text("online", await self.stats()), retain=retain)
            except (RuntimeError, OSError, ValueError) as e:
                if link["state"] != f"problem: {e}":
                    link["state"] = f"problem: {e}"
                    info(f"{YELLOW}observer {name}: {e}; trying again")
            link["changed"].clear()
            try:                                         # a new connection reports its status at once
                await asyncio.wait_for(link["changed"].wait(),
                                       self.STATUS_EVERY if client.is_connected() else self.RETRY)
                if link["state"].startswith("refused"):
                    await asyncio.sleep(self.RETRY)
            except asyncio.TimeoutError:
                pass

    def packet(self, p):
        """Pass on one received packet (an RX_LOG_DATA payload)."""
        up = [k for k in self.links.values() if k["client"] is not None and k["client"].is_connected()]
        if not up:
            return
        try:
            msg = observer_packet(bytes.fromhex(p.get("payload") or ""), p.get("snr"), p.get("rssi"), *self.me)
        except (ValueError, TypeError):
            return
        if msg:
            text = json.dumps(msg)
            for link in up:
                link["client"].publish(self.topic("packets"), text)
                link["sent"] += 1

    def show(self):
        region = self.config.get("region")
        info(f"observer feed; region {region or 'not set (/observer region <airport code>)'}")
        for name in self.config.get("on", []):
            link = self.links.get(name)
            print(f"   {name:<14} {link['state'] + ', ' + str(link['sent']) + ' packets sent' if link else 'waiting'}")
        if not self.config.get("on"):
            print("   off. /observer on <network> to start; /observer list for the networks")


class Chat:
    def __init__(self, mc, log_file=DEFAULT_LOG_FILE):
        self.mc = mc
        self.log_file = log_file
        self.link = "Bluetooth"   # or "USB"
        self.channels = {}      # idx -> name
        self.channel_keys = {}  # idx -> secret key (16 bytes)
        self.target = None      # ("dm", public_key) or ("ch", idx)
        self.prev_target = None
        self.last_dm_key = None
        self.unread = {}        # target -> unread count
        self.admin_key = None   # public_key while in /admin mode
        self.held_line = None   # last line held back as a command without its "/"
        self.passwords = load_passwords()
        self.settings = load_settings()
        self.retries = {**DEFAULT_RETRIES, **self.settings.get("retries", {})}
        self.adverts = self.settings.get("adverts", "all")
        self.asking = False
        self.notify_mode = self.settings.get("notify", "dm")      # all, dm, off
        self.notify_sound = self.settings.get("notify_sound", True)
        self.notify_batch = None
        self.bot_on = self.settings.get("bot_on", False)          # walk-test auto-replies
        self.bot_allow = set(self.settings.get("bot_allow", []))  # public keys it answers
        self.bot_tests = []                                       # this session's results
        self.map_web = None       # task serving the map page (/map web)
        self.meshkit_links = {}   # name -> (time, link, repeaters), from MeshKit Bot on #test
        self.ack_last = {}        # #test sender -> time of last "N hops to ..." reply
        self.ack_sent = []        # times of the replies in the last hour
        self.link_changes = 0     # times the link to the companion dropped or came back
        self.report_pending = set()   # keys of people whose "report" is being prepared
        self.speller = Speller()
        self._spell_cycle = None  # the word F7 is changing and its suggestions
        self.last_report = None   # (time, entries, how many answered) of the last mesh check
        self.report_lock = asyncio.Lock()
        self._kept = None         # messages of /channels keep, loaded when first needed
        self._missed_asked = {}   # key -> (time of last "missed" request, already told to wait)
        self._missed_listed = {}  # key -> time they were last sent the list of channels
        self._missed_times = []   # times of answered "missed" requests, for the hourly limit
        self._missed_seen = {}    # (key, channel) -> messages already sent to that person
        self._missed_lock = asyncio.Lock()
        self.bot_last = {}                                        # key -> time of last reply
        self.observer = Observer(self)
        self.voice = Voice()
        self.voice_busy = False      # a voice recording is starting, running or being recognized
        self.voice_auto = self.settings.get("voice_auto", False)
        if self.adverts not in ("all", "new", "off"):
            self.adverts = "all"
        self.sessions = {}      # public_key -> {"admin": bool, "ts": float}
        self.connected = getattr(mc, "is_connected", True)
        self.prompt_session = None
        self._dm_locks = {}     # public_key -> asyncio.Lock
        self._bg_tasks = set()
        self._auto_done = set()   # automatic battery checks already run ("YYYY-MM-DD label")
        self._admin_waiters = {}  # public_key -> list[asyncio.Future]
        self._cli_capture = {}    # public_key -> list[Future]: replies read by code, not shown
        self.split_fd = None      # pipe to the /split pane while it is open
        self.split_tty = None     # that pane's terminal device, to ask its width
        self._rx_packets = {}     # pkt_hash -> first copy heard of recent adverts and DMs

    # ---------- state & helpers ----------
    def dm_contact(self, key):
        return self.mc.contacts.get(key) if key else None

    def current_dm_contact(self):
        if self.target and self.target[0] == "dm":
            return self.dm_contact(self.target[1])
        return None

    def admin_contact(self):
        return self.dm_contact(self.admin_key)

    def invalidate_ui(self):
        if self.prompt_session is not None:
            try:
                self.prompt_session.app.invalidate()
            except Exception:
                pass

    def voice_hint(self):
        """Names Whisper should expect, so callsigns and node names are spelled right."""
        names = [c["adv_name"] for c in self.mc.contacts.values()] + list(self.channels.values())
        return "MeshCore mesh radio chat. Names: " + ", ".join(names)[:600] + "."

    def cmd_voice(self, arg):
        words = arg.lower().split()
        if words[:1] == ["auto"]:
            if words[1:2] in (["on"], ["off"]):
                self.voice_auto = words[1] == "on"
                self.settings["voice_auto"] = self.voice_auto
                save_settings(self.settings)
            info("voice: " + ("sends what you say right away (never in admin sessions)"
                              if self.voice_auto else
                              "puts what you say in the input line; press Enter to send"))
            return
        if arg:
            info("usage: /voice   or   /voice auto on|off")
            return
        self.voice_toggle()

    def voice_toggle(self):
        """Ctrl+Space, F2 or /voice: start listening, or stop a recording in progress."""
        if self.voice.state == "listening":
            self.voice.stop()
        elif self.voice.state is None and not self.voice_busy:
            self.voice_busy = True
            self.spawn(self.voice_input())

    async def voice_input(self):
        self.voice_busy = True
        try:
            await self._voice_input()
        finally:
            self.voice_busy = False

    async def _voice_input(self):
        if not await self.voice.load():
            return
        audio = await self.voice.record(self.invalidate_ui)
        if audio is None:
            return
        if len(audio) < VOICE_RATE * 2 * 0.3:
            info("voice: didn't hear anything")
            return
        self.invalidate_ui()
        t0 = time.monotonic()
        text = await self.voice.transcribe(audio, self.voice_hint())
        self.voice.last_timing = (len(audio) / (VOICE_RATE * 2), time.monotonic() - t0)
        self.invalidate_ui()
        if not text:
            info("voice: couldn't make out any words")
            return
        auto = (self.voice_auto and self.admin_key is None and self.target is not None
                and not text.startswith("/"))
        if auto:
            info(f"voice: {text}")
            await self.handle(text, typed=False)     # speech is never a command
            return
        buf = self.prompt_session.default_buffer if self.prompt_session else None
        if buf is None:
            info(f"voice: {text}")
            return
        sep = " " if buf.text and not buf.text.endswith(" ") else ""
        buf.insert_text(sep + text)
        self.invalidate_ui()

    async def check_update(self, force=False):
        """Say when a newer version is published (packaged copies; at most once a day)."""
        if not force and (install_kind() == "source" or self.settings.get("update_check") is False
                          or time.time() - self.settings.get("update_checked", 0) < 86400):
            return None
        try:
            latest, assets = await asyncio.wait_for(asyncio.to_thread(latest_release), 12)
        except Exception as e:
            if force:
                info(f"{YELLOW}couldn't check for updates: {e}")
            return None
        self.settings["update_checked"] = time.time()
        save_settings(self.settings)
        if version_tuple(latest) > version_tuple(VERSION):
            info(f"{GREEN}meshchat {latest} is available (you have {VERSION}): type /update{RESET}")
            return latest, assets
        if force:
            info(f"you have the newest version ({VERSION})")
        return None

    async def cmd_update(self, arg):
        """/update [check on|off]: install the newest version from GitHub."""
        words = arg.lower().split()
        if words[:1] == ["check"] and words[1:2] in (["on"], ["off"]):
            self.settings["update_check"] = words[1] == "on"
            save_settings(self.settings)
            info(f"daily update check {words[1]}")
            return
        if words:
            info("usage: /update   or   /update check on|off")
            return
        info(f"meshchat {VERSION}; checking {UPDATE_REPO} for a newer version...")
        if install_kind() == "source":
            try:
                latest, _ = await asyncio.wait_for(asyncio.to_thread(latest_release), 12)
                info(f"newest published: {latest}. You run meshchat from source: update with git pull.")
            except Exception as e:
                info(f"{YELLOW}couldn't check: {e}")
            return
        found = await self.check_update(force=True)
        if not found:
            return
        latest, assets = found
        info(f"downloading meshchat {latest}" + (" (about 130 MB with voice)" if install_kind() == "voice"
                                                 else " (about 15 MB)") + "...")
        try:
            await asyncio.to_thread(install_update, assets)
        except Exception as e:
            info(f"{RED}update failed: {e}{RESET}{YELLOW} (your current version is unchanged)")
            return
        info(f"{GREEN}meshchat {latest} installed. Quit (/quit) and start meshchat again to use it.{RESET}")

    async def sync_clock(self):
        """Set the companion's clock from this computer if it is off (as the phone app does)."""
        try:
            ev = await self.mc.commands.get_time()
            dev = ev.payload.get("time", 0) if ev.type != EventType.ERROR else 0
            if dev and abs(dev - time.time()) > 60:
                r = await self.mc.commands.set_time(int(time.time()))
                if r.type != EventType.ERROR:
                    info(f"companion clock was off by {uptime_text(abs(dev - time.time()))}; set it")
        except Exception:
            pass

    MANAGE_ACTIONS = ("ping", "telemetry", "share", "export", "reset", "remove")

    def _contact_and_action(self, arg, actions):
        """'<name with spaces> [action]' -> (contact, action or None)."""
        c, rest = self.split_contact_and_rest(arg)
        if c is not None:
            return c, (rest.lower() or None)
        words = arg.split()
        action = None
        if len(words) > 1 and words[-1].lower() in actions:
            action, arg = words[-1].lower(), " ".join(words[:-1])
        return self.find_contact(arg), action

    async def cmd_manage(self, arg):
        """Everything about one contact, plus actions on it."""
        await self.mc.ensure_contacts(follow=True)
        if not arg:
            c = self.current_dm_contact() or self.admin_contact()
            if not c:
                info("usage: /manage <contact> [" + "|".join(self.MANAGE_ACTIONS) + "]")
                return
            action = None
        else:
            c, action = self._contact_and_action(arg, self.MANAGE_ACTIONS)
            if not c:
                return
        if action is None:
            await self.show_contact(c)
            print(f"   {DIM}actions: /manage {c['adv_name']} ping | telemetry | share | export | "
                  f"reset (forget route) | remove{RESET}")
        elif action == "ping":
            await self.ping(c)
        elif action == "telemetry":
            await self.telemetry(c)
        elif action == "share":
            ev = await self.mc.commands.share_contact(c["public_key"])
            info(f"shared {c['adv_name']}'s advert with radios in direct range" if ev.type != EventType.ERROR
                 else f"{RED}share failed: {ev.payload}")
        elif action == "export":
            ev = await self.mc.commands.export_contact(c["public_key"])
            if ev.type == EventType.CONTACT_URI:
                info(f"{c['adv_name']} contact card (others can import it):")
                print(f"   {ev.payload['uri']}")
            else:
                info(f"{RED}export failed: {ev.payload}")
        elif action == "reset":
            await self.reset_route(c)
        elif action == "remove":
            await self.handle(f"/remove {c['adv_name']}")
        else:
            info("actions: " + ", ".join(self.MANAGE_ACTIONS))

    async def reset_route(self, c):
        """Forget the saved route to a contact (in this companion; nothing is transmitted)."""
        n, was = c.get("out_path_len", -1), ""
        if n is not None and n >= 0:
            was = " (it was " + (" → ".join(self.path_names(c.get("out_path", ""), c.get("out_path_hash_mode")))
                                 if n else "direct") + ")"
        ev = await self.mc.commands.reset_path(c)
        if ev.type == EventType.ERROR:
            info(f"{RED}{c['adv_name']}: reset failed: {ev.payload}")
            return False
        c["out_path"], c["out_path_len"] = "", -1
        self.invalidate_ui()
        info(f"{c['adv_name']}: route forgotten{was}; the next message floods and finds a new one")
        return True

    async def ping(self, c):
        """Round trip to a contact by path discovery: time, hops each way, and routes."""
        name = c["adv_name"]
        info(f"pinging {name}...")
        t0 = time.monotonic()
        ev = await self.mc.commands.send_path_discovery_sync(c, min_timeout=10)
        rtt = time.monotonic() - t0
        if ev is None or ev.type == EventType.ERROR:
            info(f"{YELLOW}{name}: no answer after {rtt:.1f}s (off, out of range, or busy)")
            self.log("STAT", "ping", name, f"no answer after {rtt:.1f}s")
            return
        p = ev.payload

        def route(kind):
            n = p.get(f"{kind}_path_len", -1)
            if n is None or n < 0:
                return "?"
            if n == 0:
                return "direct"
            size = p.get(f"{kind}_path_hash_len") or 1
            names = self.path_names(p.get(f"{kind}_path", ""), size - 1)
            return f"{n} hop{'s' if n != 1 else ''}: " + " → ".join(names)
        info(f"{GREEN}{name} answered in {rtt:.1f}s{RESET}{YELLOW}; there: {route('out')}; "
             f"back: {route('in')}")
        self.log("STAT", "ping", name, f"{rtt:.1f}s out={route('out')} in={route('in')}")

    def format_lpp(self, items):
        """Readable lines from Cayenne LPP telemetry readings."""
        units = {"voltage": "V", "temperature": "°C", "humidity": "%", "barometer": "hPa",
                 "current": "A", "power": "W", "altitude": "m", "percentage": "%",
                 "luminosity": "lux"}
        me = self.mc.self_info or {}
        lines = []
        for it in items or []:
            t, v, ch = it.get("type", "?"), it.get("value"), it.get("channel")
            if isinstance(v, dict) and ("latitude" in v or "lat" in v):
                lat, lon = v.get("latitude", v.get("lat")), v.get("longitude", v.get("lon"))
                text = f"{lat:.6f}, {lon:.6f}"
                if v.get("altitude") is not None:
                    text += f", {v['altitude']} m ({v['altitude'] / FEET:.0f} ft) altitude"
                if me.get("adv_lat") or me.get("adv_lon"):
                    d = self.distance_m(me["adv_lat"], me["adv_lon"], lat, lon)
                    text += f"  ({distance_text(d)}" + \
                            f" {bearing_text(me['adv_lat'], me['adv_lon'], lat, lon)})"
                lines.append(("position", text))
            elif isinstance(v, dict):
                lines.append((t, ", ".join(f"{k} {x}" for k, x in v.items())))
            else:
                val = f"{v:g}" if isinstance(v, float) else str(v)
                extra = ""
                if t == "voltage" and isinstance(v, (int, float)) and 3.0 < v < 4.4:
                    extra = f" (~{battery_pct(int(v * 1000))}%)"
                text = f"{val} {units.get(t, '')}".strip() + extra
                if t == "distance" and isinstance(v, (int, float)):
                    text = distance_text(v)
                if t == "temperature" and isinstance(v, (int, float)):     # Fahrenheit first
                    text = f"{v * 9 / 5 + 32:.1f} °F ({v:.1f} °C)"
                lines.append((t, text))
            if ch not in (None, 1):
                lines[-1] = (f"{lines[-1][0]} [ch {ch}]", lines[-1][1])
        return lines

    async def telemetry(self, c=None):
        """Telemetry (battery, temperature, position, sensors) of this companion or a contact."""
        if c is None:
            ev = await self.mc.commands.get_self_telemetry()
            items = ev.payload.get("lpp") if ev.type != EventType.ERROR else None
            who = (self.mc.self_info or {}).get("name", "this companion")
        else:
            who = c["adv_name"]
            if c.get("type") in (2, 3):
                ok, responded = await self.login(c, quiet=True)
                if not ok:
                    info(f"{YELLOW}{who}: " + ("login refused" if responded else "no answer to login"))
                    return
            info(f"asking {who} for telemetry...")
            items = await self.mc.commands.req_telemetry_sync(c, min_timeout=10)
        if items is None:
            info(f"{YELLOW}{who}: no telemetry (no answer, or that node doesn't share telemetry "
                 "with you)")
            return
        print(f"   {BOLD}{who}{RESET} telemetry")
        rows = self.format_lpp(items) or [("", "nothing reported")]
        for k, v in rows:
            print(f"   {DIM}{k:<20}{RESET}{v}")
        if c is not None and c.get("type") in (2, 3) and not any("temp" in k.lower() for k, _ in rows) \
                and not self.sessions.get(c["public_key"], {}).get("admin"):
            info(f"{DIM}a repeater shares only its battery with guests; for temperature and sensors, "
                 f"log in as admin once (/admin {who} <password>), then /telemetry {who} again{RESET}")
        self.log("STAT", "telemetry", who, "; ".join(f"{k} {v}" for k, v in rows))

    def _distance_text(self, c):
        """'0.7 mi NE' from this companion to contact c, or '' if a position is missing."""
        me = self.mc.self_info or {}
        if not c or not self.has_loc(c) or not (me.get("adv_lat") or me.get("adv_lon")):
            return ""
        d = self.distance_m(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"])
        dist = distance_text(d)
        return f"{dist} {bearing_text(me['adv_lat'], me['adv_lon'], c['adv_lat'], c['adv_lon'])}"

    async def cmd_neighbors(self, arg):
        """Which nodes a repeater hears directly, with signal quality."""
        await self.mc.ensure_contacts(follow=True)
        targets = list(self.repeaters_matching(arg)) if arg else []
        if len(targets) > 1:
            reps = [c for c in targets if c.get("type") == 2]
            targets = reps or targets
        if len(targets) != 1:
            info("usage: /neighbors <repeater or room>" if not targets and not arg else
                 ("matches: " + ", ".join(c["adv_name"] for c in targets) if targets
                  else f"no repeater matching '{arg}'"))
            return
        c = targets[0]
        if c.get("type") != 2:
            info(f"{YELLOW}{c['adv_name']} is a room server; only repeaters keep a neighbor list. "
                 f"Try /discover to see what's in range of you.")
            return
        ok, responded = await self.login(c, quiet=True)
        if not ok:
            info(f"{YELLOW}{c['adv_name']}: " + ("login refused" if responded else "no answer to login"))
            return
        info(f"asking {c['adv_name']} which nodes it hears...")
        res = await self.mc.commands.fetch_all_neighbours(c, min_timeout=10)
        if not res:
            info(f"{YELLOW}{c['adv_name']}: no answer (out of range, busy, or older firmware)")
            return
        rows = sorted(res.get("neighbours", []), key=lambda n: -n.get("snr", -99))
        print(f"   {BOLD}{c['adv_name']}{RESET} hears {len(rows)} node{'s' if len(rows) != 1 else ''} directly"
              f"  {DIM}(SNR: above 0 good, below -10 weak){RESET}")
        for n in rows:
            nc = self.mc.get_contact_by_key_prefix(n["pubkey"])
            name = nc["adv_name"] if nc else f"[{n['pubkey']}]"
            kind = CONTACT_TYPES.get(nc.get("type"), "") if nc else ""
            snr = n.get("snr", 0)
            col = GREEN if snr >= 0 else (YELLOW if snr >= -10 else RED)
            dist = ""
            if nc and self.has_loc(nc) and self.has_loc(c):   # how far the neighbor is from the repeater
                d = self.distance_m(c["adv_lat"], c["adv_lon"], nc["adv_lat"], nc["adv_lon"])
                dist = distance_text(d) + " from it"
            note = ""
            if nc and nc.get("type") != 2:     # repeaters only track repeater adverts
                note = f"  {YELLOW}(old entry: from when it was a repeater; {kind}s aren't tracked){RESET}"
            print(f"   {name:<24} {DIM}{kind:<9}{RESET}{col}SNR {snr:>5.1f}{RESET}  "
                  f"{DIM}heard {self.ago(n.get('secs_ago', 0))}{('  ' + dist) if dist else ''}{RESET}{note}")
        self.log("STAT", "neighbors", c["adv_name"],
                 " ".join(f"{n['pubkey']}:{n.get('snr', 0)}" for n in rows))

    DISCOVER_TYPES = {"companions": 2, "repeaters": 4, "rooms": 8, "sensors": 16}

    async def cmd_discover(self, arg):
        """Ask every radio in direct range to answer; list who did and how well."""
        note = ""
        if arg.lower().split()[:1] == ["history"]:
            self.discover_history(" ".join(arg.split()[1:]))
            return
        if arg.lower().split()[:1] == ["note"]:
            note = " ".join(arg.split()[1:]).replace(";", ",").replace("|", "/").strip()
            if not note:
                info("usage: /discover note <label>   e.g. /discover note 5.6 dBi antenna")
                return
            arg = ""
        if arg and arg.lower() not in ("all", "repeaters", "repeater"):
            info("usage: /discover   (only repeaters answer discovery; to check a room server or "
                 "a person, use /ping <name>)")
            return
        mask = 0xFF
        found = {}

        def on_resp(ev):
            if ev.payload.get("tag") == tag_hex:
                found[ev.payload.get("pubkey", "")] = ev.payload
        tag = random.randint(1, 0xFFFFFFFF)
        tag_hex = tag.to_bytes(4, "little").hex()
        sub = self.mc.dispatcher.subscribe(EventType.DISCOVER_RESPONSE, on_resp)
        try:
            ev = await self.mc.commands.send_node_discover_req(mask, prefix_only=True, tag=tag)
            if ev is None or ev.type == EventType.ERROR:
                info(f"{RED}couldn't send the discover request")
                return
            info("asking repeaters in direct range to answer (about 8 s)...")
            last, start = -1, time.monotonic()
            while time.monotonic() - start < 20:          # stop 5 s after the last answer
                await asyncio.sleep(1)
                if len(found) != last:
                    last, quiet_since = len(found), time.monotonic()
                elif time.monotonic() - quiet_since >= 5 and time.monotonic() - start >= 8:
                    break
        finally:
            sub.unsubscribe()
        me = self.companion_name()
        if not found:
            self.log("STAT", "discover", me, (f"note {note} | " if note else "") + "none answered")
            info("no repeater in direct range answered (repeaters limit how often they answer; "
                 "try again in a minute)")
            return
        entries = []
        for pk, n in found.items():
            nc = self.mc.get_contact_by_key_prefix(pk)
            nm = (nc["adv_name"] if nc else f"[{pk[:8]}]").replace(";", ",")
            entries.append(f"{nm} out {n.get('SNR_in', 0):.2f} in {n.get('SNR', 0):.2f} "
                           f"rssi {n.get('RSSI', 0)}")
        self.log("STAT", "discover", me, (f"note {note} | " if note else "") + "; ".join(sorted(entries)))
        types = {1: "companion", 2: "repeater", 3: "room", 4: "sensor"}
        print(f"   {len(found)} repeater{'s' if len(found) != 1 else ''} in direct range  "
              f"{DIM}(you→them = how well they hear you; them→you = how well you hear them; "
              f"(new) = not in your contacts){RESET}")
        for pk, n in sorted(found.items(), key=lambda kv: -kv[1].get("SNR", -99)):
            nc = self.mc.get_contact_by_key_prefix(pk)
            name = f"{nc['adv_name']:<24}" if nc else \
                f"{'[' + pk[:8] + '] (new)':<24}".replace("(new)", f"{YELLOW}(new){RESET}")
            dist = self._distance_text(nc)
            print(f"   {name} {DIM}{types.get(n.get('node_type'), '?'):<10}{RESET}"
                  f"you→them SNR {n.get('SNR_in', 0):>5.1f}   them→you SNR {n.get('SNR', 0):>5.1f}"
                  f" RSSI {n.get('RSSI', 0)}{('  ' + DIM + dist + RESET) if dist else ''}")

    DISCOVER_LINE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\s+STAT\s+discover\s+(.+?): (.*)$")
    DISCOVER_ENTRY = re.compile(r"^(.+?) out (-?[\d.]+) in (-?[\d.]+) rssi (-?\d+)$")

    def discover_runs(self):
        """[(time, note, {name: (out_snr, in_snr, rssi)})] from the discover runs in the log."""
        runs = []
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    m = self.DISCOVER_LINE.match(line.rstrip("\n"))
                    if not m:
                        continue
                    when, _who, rest = m.groups()
                    note = ""
                    if rest.startswith("note ") and " | " in rest:
                        note, rest = rest[5:].split(" | ", 1)
                    heard = {}
                    for part in rest.split("; "):
                        e = self.DISCOVER_ENTRY.match(part.strip())
                        if e:
                            heard[e.group(1)] = (float(e.group(2)), float(e.group(3)), int(e.group(4)))
                    t = time.mktime(time.strptime(when, "%Y-%m-%d %H:%M:%S"))
                    runs.append((t, note.strip(), heard))
        except OSError:
            pass
        return runs

    def discover_history(self, query=""):
        """Average the saved /discover runs per note (untagged runs: per day)."""
        runs = self.discover_runs()
        if query:
            runs = [r for r in runs if query.lower() in r[1].lower()]
        if not runs:
            info("no saved /discover runs" + (f" with a note matching '{query}'" if query else "")
                 + " yet (each /discover is saved from now on)")
            return
        groups = {}
        for t, note, heard in runs:
            label = note or time.strftime("%b %d", time.localtime(t)) + " (no note)"
            groups.setdefault(label, []).append((t, heard))
        avg = lambda xs: sum(xs) / len(xs)
        for label, rs in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
            span = time.strftime("%b %d %H:%M", time.localtime(rs[0][0]))
            if len(rs) > 1:
                span += " - " + time.strftime("%b %d %H:%M", time.localtime(rs[-1][0]))
            print(f"   {BOLD}{label}{RESET}  {DIM}{len(rs)} run{'s' if len(rs) != 1 else ''}, {span}{RESET}")
            names = sorted({n for _, h in rs for n in h}, key=str.lower)
            if not names:
                print(f"      {DIM}nobody answered{RESET}")
            for n in names:
                vals = [h[n] for _, h in rs if n in h]
                rssi = [v[2] for v in vals]
                spread = f" ({min(rssi)} to {max(rssi)})" if len(vals) > 1 else ""
                print(f"      {n:<24} answered {len(vals)}/{len(rs)}  you→them SNR {avg([v[0] for v in vals]):>5.1f}"
                      f"  them→you SNR {avg([v[1] for v in vals]):>5.1f}  RSSI {avg(rssi):>6.1f}{spread}")
        print(f"   {DIM}SNR stops rising near +12 dB on strong links; compare RSSI and who answers. "
              f"A difference under ~3 dB is within normal variation.{RESET}")

    async def cmd_location(self, arg):
        """Set this companion's position (used for distances; shared only if sharing is on)."""
        si = self.mc.self_info or {}
        words = arg.replace(",", " ").split()
        if words[:1] == ["share"] and words[1:2] in (["on"], ["off"]):
            ev = await self.mc.commands.set_advert_loc_policy(1 if words[1] == "on" else 0)
            if ev.type != EventType.ERROR:
                si["adv_loc_policy"] = 1 if words[1] == "on" else 0
                info("your position " + ("will be included in your adverts" if words[1] == "on"
                                         else "will not be shared in adverts"))
            return
        if words == ["off"]:
            lat = lon = 0.0
        elif len(words) == 2:
            try:
                lat, lon = float(words[0]), float(words[1])
            except ValueError:
                lat = None
            if lat is None or not (-90 <= lat <= 90 and -180 <= lon <= 180):
                info("usage: /location <lat> <lon>   e.g. /location 34.8935 -80.8425")
                return
        else:
            lat0, lon0 = si.get("adv_lat") or 0, si.get("adv_lon") or 0
            pos = f"{lat0:.6f}, {lon0:.6f}" if (lat0 or lon0) else "not set"
            shared = "shared in adverts" if si.get("adv_loc_policy") else "not shared"
            info(f"position: {pos} ({shared}). /location <lat> <lon> | off | share on|off")
            return
        ev = await self.mc.commands.set_coords(lat, lon)
        if ev.type == EventType.ERROR:
            info(f"{RED}couldn't set the position: {ev.payload}")
            return
        si["adv_lat"], si["adv_lon"] = lat, lon
        info("position cleared" if not (lat or lon) else
             f"position set to {lat:.6f}, {lon:.6f}; distances now show in /info and /manage"
             + ("" if si.get("adv_loc_policy") else " (not shared with others)"))

    async def cmd_private_key(self):
        """Show this companion's private key, after a warning."""
        print(f"   {RED}{BOLD}The private key IS this companion's identity.{RESET} Anyone who has it "
              "can read your private messages and pretend to be you. Only use it to back up the "
              "companion or move its identity to new hardware.")
        if not await self._confirm("Show the private key? [y/N] "):
            info("not shown")
            return
        ev = await self.mc.commands.export_private_key()
        if ev.type == EventType.PRIVATE_KEY:
            print(f"   {ev.payload['private_key'].hex()}")
        elif ev.type == EventType.DISABLED:
            info(f"{YELLOW}this companion's firmware doesn't allow exporting the private key")
        else:
            info(f"{RED}couldn't read the private key: {ev.payload}")

    # ---------- walk-test bot ----------
    BOT_FILE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "walktest.csv") \
        if not FROZEN else os.path.expanduser("~/.local/share/meshchat/walktest.csv")

    def cmd_bot(self, arg):
        """/bot [on [names] | off | add <name> | remove <name> | stats]"""
        words = arg.split()
        sub = words[0].lower() if words else ""
        names = " ".join(words[1:])
        if sub in ("on", "add") and names:
            c = self.find_contact(names)
            if not c:
                return
            self.bot_allow.add(c["public_key"])
        elif sub == "remove" and names:
            c = self.find_contact(names)
            if c:
                self.bot_allow.discard(c["public_key"])
        if sub == "on":
            if not self.bot_allow:
                info("usage: /bot on <contact>   (the companion you'll walk with, e.g. /bot on MyPhone)")
                return
            self.bot_on = True
        elif sub == "off":
            self.bot_on = False
        elif sub == "stats":
            self.bot_stats_print()
            return
        elif sub not in ("", "add", "remove"):
            info("usage: /bot on [contact] | off | add <contact> | remove <contact> | stats")
            return
        self.settings["bot_on"], self.settings["bot_allow"] = self.bot_on, sorted(self.bot_allow)
        save_settings(self.settings)
        who = ", ".join(self.contact_name(k) for k in sorted(self.bot_allow)) or "nobody"
        info(f"walk-test bot {'ON' if self.bot_on else 'off'}; answers: {who}"
             + (". Send it any message; 'stats' = summary, 'help' = commands. Results go to "
                f"{self.BOT_FILE}" if self.bot_on else ""))
        self.invalidate_ui()

    def bot_stats_text(self, key=None):
        """Summary of this session's tests: one person's (key) or everyone's."""
        t = [x for x in self.bot_tests if key is None or x.get("key") == key]
        if not t:
            return "no tests yet: send me any private message to start one"
        snrs = [x["snr"] for x in t if x["snr"] is not None]
        hops = [x["hops"] for x in t if isinstance(x["hops"], int)]
        far = [x["dist"] for x in t if x["dist"] is not None]
        parts = [f"{len(t)} test{'s' if len(t) != 1 else ''} since {time.strftime('%H:%M', time.localtime(t[0]['time']))}"]
        if snrs:
            parts.append(f"SNR best {max(snrs):+.1f} worst {min(snrs):+.1f}")
        if hops:
            parts.append("all direct" if max(hops) == 0 else f"max {max(hops)} hop{'s' if max(hops) != 1 else ''}")
        if far:
            parts.append(f"farthest {max(far) / METERS_PER_MILE:.2f} mi")
        return ", ".join(parts)

    def bot_stats_print(self):
        info("walk test, everyone: " + self.bot_stats_text())
        for k in sorted({x["key"] for x in self.bot_tests}):
            info(f"   {self.contact_name(k)}: " + self.bot_stats_text(k))

    @staticmethod
    def bot_command(text):
        """'stats' / 'help' if the message is one of the bot's commands ("Stats." counts)."""
        word = (text or "").strip().lower().strip(" .!?,")
        return word if word in ("stats", "help", "ping", "trace", "report", "trend", "route") else ("help" if (text or "").strip() == "?" else "")

    async def bot_reply(self, sender, m, in_room=None):
        """Answer a walk-test message with how well it was heard, and record it."""
        key, now = sender["public_key"], time.time()
        if now - self.bot_last.get(key, 0) < 5:          # never loop with another bot
            return
        sent = m.get("sender_timestamp") or 0
        if 120 < now - sent < 2 * 86400:                 # an old message, not someone walking now
            info(f"{DIM}bot: not answering {sender['adv_name']}'s message from "
                 f"{time.strftime('%H:%M', time.localtime(sent))} (too old to measure){RESET}")
            return
        self.bot_last[key] = now
        text = self.bot_command(m.get("text", ""))
        if in_room and not text:
            return
        if text == "help":
            await self.send_dm(sender, "[bot] Any msg = signal test. Also: stats = summary, "
                                       "ping = round trip, trace = signal per repeater, "
                                       "report = batteries, trend = drain, route = map")
            return
        if text == "report":
            await self.bot_report(sender)
            return
        if text == "trend":
            await self.bot_trend(sender)
            return
        if text == "route" and not in_room:
            await self.send_dm(sender, self.bot_route_text(sender, m))
            return
        if text in ("ping", "trace", "route") and in_room:
            await self.send_dm(sender, f"[bot] send '{text}' to me privately, not in {in_room}")
            return
        if text == "stats" and in_room:              # a room post can't be measured: summary only
            have = any(x["key"] == key for x in self.bot_tests)
            note = f" (to run a test, message me privately, not in {in_room})" if have else ""
            await self.send_dm(sender, fit("[bot] " + self.bot_stats_text(key) + note))
            return
        try:
            rs = await self.mc.commands.get_stats_radio()
            rssi = rs.payload.get("last_rssi") if rs.type != EventType.ERROR else None
        except Exception:
            rssi = None
        snr = m.get("SNR")
        n = m.get("path_len", -1)
        if n == 255:
            hops, how = "route", "along its saved route"
        elif n is None or n < 0:
            hops, how = None, ""
        else:
            hops, how = n, "direct" if n == 0 else f"{n} hop{'s' if n != 1 else ''}"
        await asyncio.sleep(1.5)                         # let the companion learn the route back
        await self.mc.ensure_contacts(follow=True)
        c = self.mc.contacts.get(key, sender)
        back = ""
        if c.get("out_path_len", -1) > 0:
            back = "via " + ">".join(self.path_names(c.get("out_path", ""), c.get("out_path_hash_mode")))
        me = self.mc.self_info or {}
        dist = None
        if self.has_loc(c) and (me.get("adv_lat") or me.get("adv_lon")):
            dist = self.distance_m(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"])
        self.bot_tests.append({"key": key, "time": now, "snr": snr, "rssi": rssi, "hops": hops, "dist": dist})
        num = sum(1 for x in self.bot_tests if x["key"] == key)
        parts = [f"[bot] #{num} {time.strftime('%H:%M', time.localtime(now))}"]
        if snr is not None:
            parts.append(f"SNR {snr:+.1f}")
        if rssi is not None:
            parts.append(f"RSSI {rssi}")
        if how:
            parts.append(how)
        if back:
            parts.append(back)
        if dist is not None:
            fresh = now - (c.get("last_advert") or 0) < 600
            parts.append(f"{dist / METERS_PER_MILE:.2f} mi" + ("" if fresh else " (old position)"))
        reply = ", ".join(parts)
        if len(reply.encode()) > MAX_BYTES and back:      # long route names: drop them first
            parts.remove(back)
            reply = ", ".join(parts)
        reply = fit(reply)
        try:
            new = not os.path.exists(self.BOT_FILE)
            os.makedirs(os.path.dirname(self.BOT_FILE), exist_ok=True)
            fd = os.open(self.BOT_FILE, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)  # has positions
            with open(fd, "a", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["time", "from", "message", "snr", "rssi", "hops", "route_back",
                                "lat", "lon", "distance_m"])
                lat, lon = (c.get("adv_lat"), c.get("adv_lon")) if self.has_loc(c) else ("", "")
                blank = lambda v: "" if v is None else v
                w.writerow([time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(now)), c["adv_name"],
                            " ".join(m.get("text", "").split()), blank(snr), blank(rssi), blank(hops),
                            back, lat, lon, "" if dist is None else round(dist)])
        except OSError as e:
            info(f"{YELLOW}bot: couldn't save the test to {self.BOT_FILE}: {e}")
        res = await self.send_dm(c, reply) or {}
        if text == "stats":                          # a private 'stats' is a test, then the summary
            await self.send_dm(c, fit("[bot] stats: " + self.bot_stats_text(key)))
        elif text == "ping":                         # the test reply above was the ping
            await self.send_dm(c, self.bot_ping_text(res))
        elif text == "trace":
            await self.send_dm(c, fit(await self.bot_trace_text(c, snr)))

    @staticmethod
    def bot_ping_text(res):
        """How long the reply took to reach the walker and confirm back."""
        if not res.get("delivered"):
            return "[bot] ping: my reply was not confirmed, so no round-trip time"
        n = res.get("attempts", 1)
        tries = "1st try" if n <= 1 else f"{n} tries"
        how = "by flood" if res.get("flood") else "by route"
        rtt = res.get("rtt")
        t = f"{rtt:.1f} s" if rtt is not None else "?"
        return f"[bot] ping: round trip {t} ({tries}, {how})"

    async def bot_trace_text(self, c, snr):
        """Trace the repeaters between here and the walker, in plain text."""
        hops, _, _ = self._contact_trace_hops(c)
        if c.get("out_path_len", -1) == 0 or not hops:
            if c.get("out_path_len", -1) == 0:
                heard = f" (your signal here SNR {snr:+.1f})" if snr is not None else ""
                return f"[bot] trace: you're direct to me, no repeaters in between{heard}"
            return "[bot] trace: no route to you known yet; send another message, then trace"
        payload, err = await self.run_trace(hops)
        if err:
            return f"[bot] trace: no answer from the repeaters ({err})"
        nodes = payload.get("path") or []
        steps = []
        for n in nodes:
            v = f"{n['snr']:+.1f}" if n.get("snr") is not None else "?"
            steps.append(f"{self.format_hop(n['hash'], include_hex=False)} {v}" if "hash" in n
                         else f"back to me {v}")
        snrs = [n["snr"] for n in nodes if n.get("snr") is not None]
        worst = f" (weakest {min(snrs):+.1f})" if snrs else ""
        return "[bot] trace: me > " + " > ".join(steps) + worst

    async def cmd_advert(self, arg):
        """Send the companion's advert: zero-hop (radios in direct range) or flood (whole mesh)."""
        if arg not in ("", "flood", "local"):
            info("usage: /advert   (nearby radios only)   or   /advert flood   (whole mesh)")
            return
        flood = arg == "flood"
        ev = await self.mc.commands.send_advert(flood=flood)
        if ev.type == EventType.ERROR:
            info(f"{RED}advert failed: {ev.payload}")
        else:
            name = (self.mc.self_info or {}).get("name", "companion")
            info(f"sent {'flood' if flood else 'zero-hop'} advert for {name}"
                 + (" (repeaters pass it across the mesh)" if flood else
                    " (heard by radios in direct range)"))

    async def cmd_rxgain(self, words):
        """Show or set the radio's receive boost (set radio.rxgain) through the CLI tunnel."""
        if words and words[0].lower() not in ("on", "off"):
            info("usage: /companion rxgain [on|off]")
            return
        cmd = f"set radio.rxgain {words[0].lower()}" if words else "get radio.rxgain"
        try:
            ev = await self.mc.commands.run_cli_command(cmd)
        except Exception as e:
            info(f"{RED}rxgain: {e}")
            return
        if ev.type == EventType.ERROR:
            info(f"{YELLOW}this companion's firmware doesn't take that command "
                 "(it needs MeshCore v1.14 or newer)")
            return
        reply = (ev.payload or {}).get("text", "").strip().lstrip(">").strip()
        if not words:
            info(f"receive boost (rxgain): {reply or '?'}")
        elif reply.upper().startswith("OK"):
            info(f"receive boost turned {words[0].lower()} (check with /companion rxgain after a restart to confirm it was saved)")
        else:
            info(f"{YELLOW}rxgain: {reply or 'no reply'}")

    async def companion_cli(self, cmd):
        """Run a text command on the companion (firmware v1.14+); returns the reply or None."""
        try:
            ev = await self.mc.commands.run_cli_command(cmd)
        except Exception as e:
            info(f"{RED}{cmd}: {e}")
            return None
        if ev.type == EventType.ERROR:
            info(f"{YELLOW}this companion's firmware doesn't take '{cmd}' (it needs MeshCore v1.14 or newer)")
            return None
        return (ev.payload or {}).get("text", "").strip().lstrip(">").strip()

    async def cmd_agc(self, words):
        """Show or set agc.reset.interval (seconds; 0 = off)."""
        if words and not words[0].isdigit():
            info("usage: /companion agc [seconds]   (0 = off)")
            return
        reply = await self.companion_cli(f"set agc.reset.interval {words[0]}" if words
                                         else "get agc.reset.interval")
        if reply is None:
            return
        if not words:
            info(f"AGC reset interval: {reply or '?'} seconds (0 = off)")
        elif reply.upper().startswith("OK"):
            info(f"AGC reset interval set to {words[0]} s")
        else:
            info(f"{YELLOW}agc: {reply or 'no reply'}")

    async def cmd_gps(self, words):
        """Show or switch the companion's GPS receiver (custom var "gps")."""
        if words and words[0].lower() not in ("on", "off"):
            info("usage: /companion gps [on|off]")
            return
        c = self.mc.commands
        if not hasattr(c, "get_custom_vars"):
            info(f"{YELLOW}this meshcore library can't reach the companion's custom settings")
            return
        try:
            ev = await c.get_custom_vars()
        except Exception as e:
            info(f"{RED}gps: {e}")
            return
        cv = ev.payload if ev.type != EventType.ERROR else {}
        if "gps" not in (cv or {}):
            info(f"{YELLOW}this companion has no GPS setting (no GPS receiver, or firmware without it)")
            return
        state = "on" if str(cv["gps"]) not in ("0", "", "off") else "off"
        if not words:
            info(f"GPS is {state}. /companion gps on|off")
            return
        want = words[0].lower()
        if want == state:
            info(f"GPS is already {state}")
            return
        try:
            ev = await c.set_custom_var("gps", "1" if want == "on" else "0")
        except Exception as e:
            info(f"{RED}gps: {e}")
            return
        if ev.type == EventType.ERROR:
            info(f"{RED}the companion refused: {ev.payload}")
            return
        si = self.mc.self_info or {}
        if want == "on":
            info("GPS on. It uses noticeably more battery; a first fix can take a few minutes "
                 "with a view of the sky." + ("" if si.get("adv_loc_policy") else
                                              " Your position isn't shared (/location share on)."))
        else:
            info("GPS off. The position you set with /location is used "
                 + ("and shared." if si.get("adv_loc_policy") else "(not shared)."))

    @staticmethod
    def help_blocks():
        """The help text as (section, lines) blocks: one per command entry (its first line
        plus the more-indented lines under it) or paragraph."""
        text = __doc__.split("Usage:")[1]
        lines = text.splitlines()
        blocks, section, cur = [], "", None
        for i, line in enumerate(lines):
            if not line.strip():
                cur, section = None, ""
                continue
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if not line.startswith(" ") and nxt.startswith("  /"):
                section, cur = line.strip(), None        # a section heading
            elif line.startswith("   ") and cur is not None:
                cur[1].append(line)
            elif line.startswith("  ") or cur is None:
                cur = (section if line.startswith("  ") else "", [line])
                blocks.append(cur)
            else:
                cur[1].append(line)
        return blocks

    def cmd_help_search(self, query):
        """/help <words>: the help entries that mention every word (any order, any case)."""
        words = [w.lower().lstrip("/") or w for w in query.split()]
        hits = [(sec, ls) for sec, ls in self.help_blocks()
                if all(w in (sec + " " + " ".join(ls)).lower() for w in words)]
        if not hits:
            info(f"nothing in /help mentions {' and '.join(repr(w) for w in words)}")
            return
        pat = re.compile("|".join(re.escape(w) for w in sorted(set(words), key=len, reverse=True)),
                         re.IGNORECASE)
        shown = None
        for sec, ls in hits:
            if sec != shown:
                print(f"{BOLD}{sec}{RESET}" if sec else "")
                shown = sec
            for line in help_lines(ls):
                print(pat.sub(lambda m: f"{YELLOW}{m.group(0)}{RESET}", line))
        n = len(hits)
        print(f"{DIM}{n} match{'es' if n != 1 else ''}; /help for everything{RESET}")

    @staticmethod
    async def copy_text(text):
        """Put text on the desktop clipboard; True if a clipboard program took it."""
        tools = [("xclip", "-selection", "clipboard"), ("xsel", "--clipboard", "--input")]
        if os.environ.get("WAYLAND_DISPLAY"):
            tools.insert(0, ("wl-copy",))
        for tool in tools:
            if not shutil.which(tool[0]):
                continue
            try:
                # these stay running to serve the clipboard, so don't hold their output open
                proc = await asyncio.create_subprocess_exec(
                    *tool, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL)
                await asyncio.wait_for(proc.communicate(text.encode()), 3)
                if proc.returncode == 0:
                    return True
            except (OSError, asyncio.TimeoutError):
                pass
        return False

    async def cmd_pubkey(self, query=""):
        """Show the full public key of this companion, or of a contact, and copy it."""
        if query:
            c = self.find_contact(query)
            if not c:
                return
            key, name = c["public_key"], c["adv_name"]
            same = [x for x in self.mc.contacts.values() if x["adv_name"].lower() == name.lower()]
            if len(same) > 1:            # e.g. a reflashed node: don't guess which key is meant
                info(f"{len(same)} contacts are named {name}; nothing copied:")
                for x in sorted(same, key=self.last_heard, reverse=True):
                    t = self.last_heard(x)
                    print(f"{x['public_key']}  {DIM}{CONTACT_TYPES.get(x.get('type'), '?')}, "
                          f"last heard {self.ago(time.time() - t) if t else 'never'}{RESET}")
                return
        else:
            key, name = (self.mc.self_info or {}).get("public_key"), self.companion_name()
        if not key:
            info(f"{RED}the companion hasn't reported its public key")
            return
        info(f"public key of {name}:")
        print(key)
        if await self.copy_text(key):
            info("copied to the clipboard")
        else:
            info("couldn't copy it (needs xclip, xsel or wl-copy); select the line above instead")

    async def cmd_companion(self):
        """Show the connected companion's settings."""
        c = self.mc.commands
        si = self.mc.self_info or {}

        async def get(fn, *a):
            try:
                ev = await fn(*a)
                return ev.payload if ev.type != EventType.ERROR else {}
            except Exception:
                return {}
        dq = await get(c.send_device_query)
        bat = await get(c.get_bat)
        clk = await get(c.get_time)
        tun = await get(c.get_tuning) if hasattr(c, "get_tuning") else {}
        cv = await get(c.get_custom_vars) if hasattr(c, "get_custom_vars") else {}
        onoff = lambda v: "on" if v else "off"
        rows = [
            ("name", si.get("name", "?")),
            ("public key", (si.get("public_key") or "?")[:16] + "...  (/pubkey shows and copies it)"),
            ("hardware", dq.get("model", "?")),
            ("firmware", f"{dq.get('ver', '?')} (built {dq.get('fw_build', '?')})"),
            ("radio", f"{si.get('radio_freq', '?')} MHz, bw {si.get('radio_bw', '?')} kHz, "
                      f"SF{si.get('radio_sf', '?')}, CR{si.get('radio_cr', '?')}"),
            ("tx power", f"{si.get('tx_power', '?')} dBm (max {si.get('max_tx_power', '?')})"),
        ]
        lat, lon = si.get("adv_lat") or 0, si.get("adv_lon") or 0
        rows.append(("location", f"{lat:.5f}, {lon:.5f}" if (lat or lon) else "not set"))
        pol = si.get("adv_loc_policy")
        if pol is not None:
            rows.append(("share location", "yes" if pol else "no"))
        if bat:
            mv = await self.companion_battery() or bat.get("level", 0)   # median of a few samples
            pct = battery_pct(mv) if mv else None
            rows.append(("battery", f"{mv / 1000:.2f} V" + (f" (~{pct}%)" if pct is not None else "")))
            if bat.get("total_kb"):
                rows.append(("storage", f"{bat.get('used_kb', 0)} of {bat['total_kb']} KB used"))
        if clk.get("time"):
            off = clk["time"] - time.time()
            rows.append(("clock", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(clk["time"]))
                         + ("" if abs(off) < 60 else f"  {YELLOW}(off by {uptime_text(abs(off))}){RESET}")))
        rows += [
            ("contacts", f"{len(self.mc.contacts)} (max {dq.get('max_contacts', '?')}); "
                         f"auto-add {'off (manual)' if si.get('manual_add_contacts') else 'on'}"),
            ("channels", ", ".join(f"{i} {n}" for i, n in self.channels.items()) or "none"),
            ("multi acks", onoff(si.get("multi_acks"))),
            ("path hash size", f"{(dq.get('path_hash_mode') or 0) + 1} byte(s)"),
        ]
        if "ble_pin" in dq:
            rows.append(("BLE PIN", "random, shown on screen" if not dq["ble_pin"] else str(dq["ble_pin"])))
        if tun:
            rows.append(("tuning", f"rx delay {tun.get('rx_delay')}, airtime factor "
                                   f"{tun.get('airtime_factor', 0) / 1000:g}"))
        if cv:
            rows.append(("custom vars", ", ".join(f"{k}={v}" for k, v in cv.items())))
        tele = [f"{k.split('_')[-1]} {v}" for k, v in si.items() if k.startswith("telemetry_mode_")]
        if tele:
            rows.append(("telemetry", ", ".join(tele)))
        for k, v in rows:
            print(f"   {k:<15} {v}")

    def spawn(self, coro):
        task = asyncio.create_task(coro)
        self._bg_tasks.add(task)

        def _done(t):
            self._bg_tasks.discard(t)
            if not t.cancelled():
                exc = t.exception()
                if exc is not None:
                    info(f"{RED}background task error: {exc}")

        task.add_done_callback(_done)
        return task

    async def shutdown(self):
        ending = self.observer.stop()
        if ending:                                       # let "offline" reach the networks
            await asyncio.gather(*(asyncio.to_thread(t.join, 1.5) for t in ending))
        self.stop_map_web()
        pending = [t for t in self._bg_tasks if not t.done()]
        for t in pending:
            t.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)

    def log(self, direction, chat, who, text):
        log(direction, chat, who, text, log_file=self.log_file)
        if direction == "STAT" and chat in ("heard", "bat", "health"):
            self.side(f"{DIM}{stamp()}   {chat} {who}: {text}{RESET}")

    # ---------- /split ----------
    def side(self, text):
        """Write a line to the /split pane; False if there is none (then show it here)."""
        if self.split_fd is None:
            return False
        data = (wrap_screen(clean_screen(text), self.split_width()) + "\n").encode("utf-8", "replace")
        try:
            return os.write(self.split_fd, data) == len(data)
        except BlockingIOError:                  # pane not reading (e.g. paused with Ctrl+S)
            return False
        except OSError:                          # the pane was closed
            self.close_split()
            info("the split pane was closed; everything shows here again")
            return False

    def split_width(self):
        """The pane's current width in columns (it can be resized), 0 if unknown."""
        if not self.split_tty:
            return 0
        try:
            # opened only for the moment: holding it would keep a closed pane on screen
            fd = os.open(self.split_tty, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
            try:
                return os.get_terminal_size(fd).columns
            finally:
                os.close(fd)
        except OSError:
            return 0

    def show_message(self, target, text):
        """Show an incoming message: here if it belongs to the current chat, else in the pane."""
        if target == self.target or not self.side(text):
            print(text)

    def close_split(self):
        if self.split_fd is not None:
            os.close(self.split_fd)              # the pane's reader sees the end and exits
            self.split_fd = self.split_tty = None
            self.invalidate_ui()

    @staticmethod
    async def _run_quiet(*cmd):
        """Run a short command; (succeeded, its output or error text)."""
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd, stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE)
        except OSError as e:
            return False, str(e)
        try:
            out, err = await asyncio.wait_for(proc.communicate(), 5)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            return False, "no answer from the terminal"
        return proc.returncode == 0, (out if proc.returncode == 0 else err).decode("utf-8", "replace").strip()

    async def _open_pane(self, below, cmd):
        """Open a pane running cmd beside this one, keeping the cursor here; (ok, error)."""
        if os.environ.get("TMUX"):
            here = ["-t", os.environ["TMUX_PANE"]] if os.environ.get("TMUX_PANE") else []
            return await self._run_quiet("tmux", "split-window", "-d", "-v" if below else "-h", *here,
                                         " ".join(shlex.quote(c) for c in cmd))
        win = os.environ.get("KITTY_WINDOW_ID")
        kitty = next((k for k in ("kitten", "kitty") if shutil.which(k)), None)
        if not win or not kitty:
            return False, "this needs the kitty terminal or tmux"
        # kitty places splits only in its "splits" layout
        ok, err = await self._run_quiet(kitty, "@", "goto-layout", "--match", f"window_id:{win}", "splits")
        if ok:
            ok, err = await self._run_quiet(
                kitty, "@", "launch", "--match", f"window_id:{win}", "--type=window",
                f"--location={'hsplit' if below else 'vsplit'}", "--keep-focus",
                "--title=meshchat: everything else", *cmd)
        if not ok:
            err += "  (kitty.conf needs: allow_remote_control yes)"
        return ok, err

    async def cmd_split(self, arg):
        """/split [right|below|off]: a second pane for everything outside the current chat."""
        arg = arg.lower()
        if arg not in ("", "right", "below", "off"):
            info("usage: /split [right | below | off]")
            return
        if self.split_fd is not None:
            poller = select.poll()
            poller.register(self.split_fd, 0)
            if poller.poll(0):                   # its reader is gone: closed by hand
                self.close_split()
        if arg == "off":
            was_open = self.split_fd is not None
            self.close_split()
            info("split pane closed; everything shows here again" if was_open else "no split pane is open")
            return
        if self.split_fd is not None:
            info("the split pane is already open (/split off closes it)")
            return
        # by default, side by side only if both halves stay readable
        below = arg == "below" or (not arg and shutil.get_terminal_size().columns < 160)
        folder = tempfile.mkdtemp(prefix="meshchat-")       # readable only by this user
        fifo = os.path.join(folder, "pane")
        try:
            os.mkfifo(fifo, 0o600)
            ok, err = await self._open_pane(below, ["sh", "-c", 'stty -echo; tty > "$1.tty"; exec cat "$1"', "sh", fifo])
            if not ok:
                info(f"{RED}couldn't open a split pane: {err}")
                return
            for _ in range(100):                 # until the pane has opened its end
                try:
                    self.split_fd = os.open(fifo, os.O_WRONLY | os.O_NONBLOCK)
                    break
                except OSError:
                    await asyncio.sleep(0.05)
            if self.split_fd is not None:
                with open(fifo + ".tty", encoding="utf-8") as f:     # written before cat started
                    self.split_tty = f.read().strip()
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        if self.split_fd is None:
            info(f"{RED}the split pane opened but isn't responding; close it and try again")
            return
        self.side(f"{YELLOW}* everything outside the current chat shows here{RESET}")
        self.invalidate_ui()
        info("split pane open: this side shows only the current chat (/split off closes it)")

    def set_target(self, new_target):
        if self.target is not None and self.target != new_target:
            self.prev_target = self.target
        self.admin_key = None
        self.target = new_target
        self.unread.pop(new_target, None)
        self.invalidate_ui()
        self.remember_target()

    def remember_target(self):
        """Save the current chat so the next start returns to it."""
        if self.target is None:
            return
        kind, val = self.target
        saved = ({"kind": "ch", "index": val, "name": self.channels.get(val, "")} if kind == "ch"
                 else {"kind": "dm", "key": val})
        if self.settings.get("last_chat") != saved:
            self.settings["last_chat"] = saved
            try:
                save_settings(self.settings)
            except OSError:
                pass

    def restore_target(self):
        """Return to the chat that was open at the last exit. True if it did."""
        saved = self.settings.get("last_chat") or {}
        if saved.get("kind") == "ch":
            idx = saved.get("index")
            if idx in self.channels and self.channels[idx] == saved.get("name", self.channels[idx]):
                self.set_target(("ch", idx))
                info(f"back on channel {idx}: {self.channels[idx]}")
                return True
        elif saved.get("kind") == "dm":
            c = self.dm_contact(saved.get("key"))
            if c:
                self.set_target(("dm", c["public_key"]))
                if c.get("type") == 3:
                    info(f"back in room {c['adv_name']}; logging in...")
                    self.spawn(self.rejoin_room(c))
                else:
                    info(f"back chatting with {c['adv_name']} ({self.route(c)})")
                return True
        return False

    async def rejoin_room(self, c):
        ok, responded = await self.login(c, quiet=True)
        if ok:
            info(f"in room {c['adv_name']}")
        else:
            info(f"{YELLOW}{c['adv_name']}: " + ("login refused; use /room to log in" if responded
                                                 else "no answer; use /room to try again"))

    def effective_max_bytes(self):
        if self.admin_key is None and self.target and self.target[0] == "ch":
            me = (self.mc.self_info or {}).get("name", "")
            if me:
                return max(1, MAX_BYTES - len(f"{me}: ".encode()))
        return MAX_BYTES

    def has_saved_password(self, c):
        return c["public_key"] in self.passwords or c["adv_name"] in self.passwords

    def get_saved_password(self, c):
        key, name = c["public_key"], c["adv_name"]
        entry = self.passwords.get(key)
        if isinstance(entry, dict):
            return entry.get("password")
        if isinstance(entry, str):
            return entry
        if name in self.passwords:
            pw = self.passwords.pop(name)
            pw = pw.get("password") if isinstance(pw, dict) else pw
            if pw is not None:
                self.passwords[key] = {"name": name, "password": pw}
                save_passwords(self.passwords)
            return pw
        return None

    def set_saved_password(self, c, password):
        key, name = c["public_key"], c["adv_name"]
        existing = self.get_saved_password(c)
        if existing == password and key in self.passwords:
            return False
        self.passwords.pop(name, None)
        self.passwords[key] = {"name": name, "password": password}
        save_passwords(self.passwords)
        return True

    def split_name_password(self, arg, room_only=False):
        """Parse '<name> [password]' allowing spaces in contact names."""
        match_fn = (lambda q: [c for c in self.repeaters_matching(q) if c.get("type") == 3]) \
            if room_only else self.repeaters_matching
        if not match_fn(arg) and " " in arg:
            name, _, password = arg.rpartition(" ")
            return name.strip(), password
        return arg, None

    # ---------- setup ----------
    async def load(self):
        await self.mc.commands.get_contacts()
        for idx in range(MAX_CHANNELS):
            ev = await self.mc.commands.get_channel(idx)
            if ev.type == EventType.ERROR:
                break
            name = ev.payload.get("channel_name", "")
            if name:
                self.channels[idx] = name
                self.channel_keys[idx] = ev.payload.get("channel_secret")
        self.mc.subscribe(EventType.CONTACT_MSG_RECV, self.on_dm)
        self.mc.subscribe(EventType.CHANNEL_MSG_RECV, self.on_channel)
        if hasattr(self.mc, "set_decrypt_channel_logs"):
            # match each channel message to the raw packet the radio heard, which carries
            # its path: the last hop in it is the repeater that delivered it to us
            self.mc.set_decrypt_channel_logs(True)
        # raw packets carry the full path of adverts and DMs, which their own events lack
        self.mc.subscribe(EventType.RX_LOG_DATA, self.on_rx_packet)
        self.mc.subscribe(EventType.ADVERTISEMENT, self.on_advert)
        self.mc.subscribe(EventType.NEW_CONTACT, self.on_new_contact)
        self.mc.subscribe(EventType.CONNECTED, self.on_connected)
        self.mc.subscribe(EventType.DISCONNECTED, self.on_disconnected)
        await self.mc.start_auto_message_fetching()
        # The library fetches only one queued message at startup; drain the rest
        # (messages that arrived while no app was connected).
        await self.fetch_stored()
        self.observer.start()
        self.start_map_web()

    def link_state(self):
        """(up now?, changes so far): unequal before and after means the link dropped."""
        return self.connected and self.mc.is_connected, self.link_changes

    async def on_connected(self, _event):
        self.link_changes += 1
        was_down = not self.connected
        self.connected = True
        self.invalidate_ui()
        if was_down:
            self.log_session("reconnected")
            info(f"{GREEN}{self.link} reconnected; syncing contacts and stored messages...")
            await self.mc.ensure_contacts(follow=True)
            n = await self.fetch_stored()
            if n:
                info(f"{n} stored message{'s' if n != 1 else ''} fetched")

    def log_session(self, what):
        """Note when meshchat was and wasn't listening."""
        self.log("STAT", "meshchat", self.companion_name(), f"{what} ({self.link}, version {VERSION})")

    async def on_disconnected(self, _event):
        self.link_changes += 1
        self.connected = False
        self.sessions.clear()
        self.invalidate_ui()
        info(f"{YELLOW}{self.link} disconnected; waiting to reconnect...")
        self.log_session("disconnected")

    async def fetch_stored(self):
        """Fetch every message waiting on the companion; returns how many there were.
        Messages fetched here get one summary notification instead of one each."""
        count = 0
        self.notify_batch = []
        try:
            while True:
                ev = await self.mc.commands.get_msg()
                if ev.type in (EventType.NO_MORE_MSGS, EventType.ERROR):
                    return count
                count += 1
                await asyncio.sleep(0.05)
        finally:
            batch, self.notify_batch = self.notify_batch, None
            if batch:
                who = ", ".join(dict.fromkeys(t for t, _ in batch))
                self.notify(f"{len(batch)} message{'s' if len(batch) != 1 else ''} waiting",
                            f"from {who}")

    # ---------- desktop notifications ----------
    def wants_notify(self, kind):
        """kind: 'dm' (private message or room post), 'mention', or 'channel'."""
        mode = self.notify_mode
        return mode == "all" or (mode == "dm" and kind in ("dm", "mention"))

    def notify(self, title, body, kind="dm"):
        """Pop up a desktop notification (and a sound), without blocking the chat."""
        if not self.wants_notify(kind):
            return
        if self.notify_batch is not None:          # draining stored messages: summarize later
            self.notify_batch.append((title, body))
            return
        self.spawn(self._notify(title, body))

    async def _notify(self, title, body):
        import shutil
        safe = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        cmds = []
        if shutil.which("notify-send"):
            cmds.append(["notify-send", "-a", "meshchat", "-i", "mail-message-new",
                         "-c", "im.received", title, safe[:300]])
        sound = "/usr/share/sounds/freedesktop/stereo/message-new-instant.oga"
        if self.notify_sound and shutil.which("paplay") and os.path.exists(sound):
            cmds.append(["paplay", sound])
        for cmd in cmds:
            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
                await asyncio.wait_for(proc.wait(), 10)
            except (OSError, asyncio.TimeoutError):
                pass

    def cmd_notify(self, arg):
        words = arg.lower().split()
        if words and words[0] in ("all", "dm", "off"):
            self.notify_mode = words[0]
            self.settings["notify"] = self.notify_mode
            words = words[1:]
        if words[:1] == ["sound"] and words[1:2] in (["on"], ["off"]):
            self.notify_sound = words[1] == "on"
            self.settings["notify_sound"] = self.notify_sound
            words = words[2:]
        if words:
            info("usage: /notify [all|dm|off] [sound on|off]")
            return
        if arg:
            save_settings(self.settings)
        what = {"all": "every incoming message", "off": "nothing",
                "dm": "private messages, room posts, and channel messages that mention you"}
        info(f"desktop notifications: {what[self.notify_mode]}; sound "
             f"{'on' if self.notify_sound else 'off'}")
        if arg and self.notify_mode != "off":
            self.spawn(self._notify("meshchat", "notifications are on"))

    # ---------- incoming ----------
    def contact_name(self, prefix):
        c = self.mc.get_contact_by_key_prefix(prefix)
        return c["adv_name"] if c else prefix

    @staticmethod
    def hops(msg):
        n = msg.get("path_len", -1)
        if n is None or n < 0 or n == 255:
            return ""
        return " direct" if n == 0 else f" {n} hop{'s' if n != 1 else ''}"

    def delivered_by(self, m):
        """Log details of how a channel message reached us, from the raw packet's path: its
        last hop is the repeater we heard it from. '' when the packet wasn't matched
        (e.g. fetched later from the companion)."""
        path = m.get("path")
        if path is None:
            return ""
        sig = ""
        if m.get("SNR") is not None:
            sig = f", SNR {m['SNR']:+.1f}" + (f" RSSI {m['RSSI']}" if m.get("RSSI") is not None else "")
        mode = m.get("path_hash_mode")
        hops = self.decode_hops(path, mode if mode is not None and mode >= 0 else 0)
        if not hops:
            return f"direct{sig}"
        last = hops[-1]
        name = self.format_hop(last, include_hex=False)
        return f"via {name if name != last else last}{sig}, path {self.full_path(hops)}"

    def full_path(self, hops):
        """Every hop for the log, first repeater first, keeping the codes next to the names."""
        return ",".join(self.format_hop(h) for h in hops)

    RX_KEEP = 300            # raw packets remembered
    RX_DM_MAX_AGE = 120      # seconds between hearing a DM and reading it from the companion

    def on_rx_packet(self, event):
        """Remember raw adverts and DMs. Not async on purpose: the library then runs it
        before it handles the advert/message event that follows."""
        p = event.payload
        self.log_packet(p)
        self.observer.packet(p)
        if p.get("payload_typename") not in ("ADVERT", "TEXT_MSG"):
            return
        # later copies of a flood came by other repeaters; the node acted on the first one
        if p["pkt_hash"] not in self._rx_packets:
            self._rx_packets[p["pkt_hash"]] = {**p, "used": False, "at": time.time()}
            while len(self._rx_packets) > self.RX_KEEP:
                del self._rx_packets[next(iter(self._rx_packets))]

    def log_packet(self, p):
        """One JSON line per packet the radio heard, in packets.log next to the chat log (a
        busy mesh would bury the chat log). A repeat of our own channel message, which shows
        a repeater picked it up, is noted in the chat log too."""
        if not self.log_file:
            return
        row = {"time": time.strftime("%Y-%m-%d %H:%M:%S")}
        for k in ("route_typename", "payload_typename", "pkt_hash", "path_len", "path_hash_size",
                  "path", "snr", "rssi", "transport_code", "chan_name", "adv_key", "payload_length"):
            if p.get(k) not in (None, ""):
                row[k] = p[k]
        if p.get("pkt_payload"):
            row["payload"] = p["pkt_payload"].hex()
        try:
            path = os.path.join(os.path.dirname(os.path.abspath(self.log_file)), "packets.log")
            rotate_log(path, LOG_MAX["packets"])
            fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
            with os.fdopen(fd, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
        except (OSError, TypeError, ValueError):
            pass
        me = (self.mc.self_info or {}).get("name", "")
        text = p.get("message") or ""
        if me and p.get("payload_typename") == "GRP_TXT" and text.startswith(f"{me}: "):
            hops = self.decode_hops(p.get("path", ""), (p.get("path_hash_size") or 1) - 1)
            how = f"via {self.hop_name(hops[-1])}, path {self.full_path(hops)}" if hops else "direct"
            self.log("STAT", "repeat", str(p.get("chan_name", "?")),
                     f"{how}, SNR {p.get('snr')} RSSI {p.get('rssi')} | {text[len(me) + 2:]}")

    def packet_path(self, p):
        """Log text for how a raw packet reached us."""
        sig = f", SNR {p['snr']:+.1f} RSSI {p['rssi']}"
        hops = self.decode_hops(p["path"], p["path_hash_size"] - 1)
        if p["route_type"] in (2, 3) and p["payload_typename"] != "ADVERT":
            # repeaters remove themselves from a routed packet, so it arrives without its path
            return f"by the sender's saved route (packet doesn't list the repeaters){sig}"
        if not hops:
            return f"direct{sig}"
        return f"via {self.hop_name(hops[-1])}{sig}, path {self.full_path(hops)}"

    def advert_path(self, key):
        """How the latest advert of this public key arrived ('' if its packet wasn't heard)."""
        p = next((p for p in reversed(list(self._rx_packets.values()))
                  if p.get("adv_key") == key), None)
        return self.packet_path(p) if p else ""

    def dm_path(self, m):
        """How a DM or room post arrived. The raw packet is encrypted, so it is matched by
        the first key byte of both ends, the hop count and the SNR."""
        n = m.get("path_len", 255)
        flood = n is not None and 0 <= n < 255
        ends = (self.mc.self_info or {}).get("public_key", "")[:2] + m["pubkey_prefix"][:2]
        now = time.time()
        for p in self._rx_packets.values():
            if (p["payload_typename"] == "TEXT_MSG" and not p["used"]
                    and now - p["at"] <= self.RX_DM_MAX_AGE
                    and p["pkt_payload"][:2].hex() == ends
                    and (p["route_type"] in (0, 1)) == flood
                    and (not flood or p["path_len"] == n)
                    and ("SNR" not in m or p["snr"] == m["SNR"])):
                p["used"] = True
                if flood:
                    m["route_heard"] = self.decode_hops(p["path"], p["path_hash_size"] - 1)
                return self.packet_path(p)
        return self.path_missing(m)

    @staticmethod
    def path_missing(m):
        n = m.get("path_len", 255)
        if n is None or not 0 <= n < 255:
            return "by the sender's saved route (packet doesn't list the repeaters)"
        return "direct" if n == 0 else f"{n} hop{'s' if n != 1 else ''}, path not captured"

    def _mark_unread(self, target):
        if self.target != target or self.admin_key is not None:
            self.unread[target] = self.unread.get(target, 0) + 1
            self.invalidate_ui()

    async def on_dm(self, event):
        m = event.payload
        name = self.contact_name(m["pubkey_prefix"])
        sender = self.mc.get_contact_by_key_prefix(m["pubkey_prefix"])
        arrived = self.dm_path(m)
        if m.get("txt_type") == TXT_CLI_DATA:            # a repeater's reply to an /admin command
            waiting = [f for f in self._cli_capture.get(sender["public_key"], []) if not f.done()] \
                if sender else []
            if waiting:                                  # asked by a command like /gps
                waiting[0].set_result(m["text"])
                self.log("IN", "admin", name, m["text"].replace("\n", " | "))
                return
            if sender:
                for fut in self._admin_waiters.get(sender["public_key"], []):
                    if not fut.done():
                        fut.set_result(True)
            for i, line in enumerate(m["text"].splitlines() or [""]):
                lead = f"{DIM}{stamp()}{RESET} {BLUE}{BOLD}{name} ⟩{RESET} " if i == 0 else "        "
                print(f"{lead}{line}")
            self.log("IN", "admin", name, m["text"].replace("\n", " | "))
            return
        if sender and sender.get("type") == 3:          # a post relayed by a room server
            sig = m.get("signature", "")
            author = self.contact_name(sig) if sig else "?"
            if sig and author == sig:
                author = f"[{sig}]"
            self.show_message(("dm", sender["public_key"]),
                              f"{DIM}{stamp(m.get('sender_timestamp'))}{RESET} {MAGENTA}[room {name}]{RESET} "
                              f"{CYAN}{BOLD}{author}{RESET}: {m['text']}")
            self.log("IN", f"room {name}", author, m["text"])
            self.log("STAT", "heard", author, f"room {name} {arrived}")
            self._mark_unread(("dm", sender["public_key"]))
            self.notify(f"{author} in {name}", m["text"])
            if self.bot_on and sig and self.bot_command(m["text"]):   # walk-test 'stats' posted in a room
                who = next((k for k in self.bot_allow if k.startswith(sig.lower())), None)
                if who and who in self.mc.contacts:
                    self.spawn(self.bot_reply(self.mc.contacts[who], m, in_room=name))
            return
        snr = f" SNR {m['SNR']:.1f}" if "SNR" in m else ""
        self.show_message(("dm", sender["public_key"]) if sender else None,
                          f"{DIM}{stamp(m.get('sender_timestamp'))}{RESET} {GREEN}{BOLD}"
                          f"{name}{RESET} {DIM}(DM{self.hops(m)}{snr}){RESET}: {m['text']}")
        self.log("IN", "DM", f"{name}{self.hops(m)}{snr}", m["text"])
        self.log("STAT", "heard", name, f"DM {arrived}")
        self.notify(name, m["text"])
        if sender:
            self.last_dm_key = sender["public_key"]
            self._mark_unread(("dm", sender["public_key"]))
            wanted = self.missed_request(m["text"]) if sender.get("type") == 1 else None
            if wanted:
                self.spawn(self.send_missed(sender, *wanted, m.get("sender_timestamp")))
            elif self.bot_on and sender["public_key"] in self.bot_allow:
                self.spawn(self.bot_reply(sender, m))

    async def on_channel(self, event):
        m = event.payload
        idx = m["channel_idx"]
        ch = self.channels.get(idx, f"ch{idx}")
        text = m["text"]
        sender, sep, body = text.partition(": ")
        if not sep:
            sender, body = "?", text
        me = (self.mc.self_info or {}).get("name", "")
        mention = bool(me and me.lower() in body.lower())
        tag = f" {YELLOW}{BOLD}[mention]{RESET}" if mention else ""
        heard = self.delivered_by(m)
        self.show_message(("ch", idx),
                          f"{DIM}{stamp(m.get('sender_timestamp'))}{RESET} {MAGENTA}[{ch}]{RESET}{tag} "
                          f"{CYAN}{BOLD}{sender}{RESET}{DIM}{self.hops(m)}{RESET}: {body}")
        self.log("IN", f"#{ch.lstrip('#')}", f"{sender}{self.hops(m)}", body)
        self.log("STAT", "heard", sender, f"#{ch.lstrip('#')} {heard or self.path_missing(m)}")
        wanted = self.missed_request(body, ch.lower()) if sender not in ("?", me) else None
        if wanted:
            self.spawn(self.missed_in_channel(idx, sender, *wanted, m.get("sender_timestamp")))
        else:
            self.keep_message(idx, sender, body, m.get("sender_timestamp"))
        self._mark_unread(("ch", idx))
        self.notify(f"{sender} in {ch}", body, "mention" if mention else "channel")
        self.note_meshkit(ch, sender, body)
        reply = self.test_ack(ch, sender, body, m)
        if reply:
            self.spawn(self.send_test_ack(idx, reply, sender))

    # ---------- /ack: the customary "N hops to <place>" answer to a test on #test ----------
    ACK_EVERY = 600                  # seconds between replies to the same sender
    ACK_PER_HOUR = 20                # replies per hour, everyone together

    def test_ack(self, ch, sender, body, m):
        """The reply owed to this channel message, or None. Only short test/ping messages
        from people are answered: answering bots or replies would loop."""
        place = self.settings.get("ack_place")
        me = (self.mc.self_info or {}).get("name", "")
        if not place or ch.lower() != "#test" or sender in ("?", me):
            return None
        if re.search(r"\U0001F916|\bbot\b", sender, re.I) or "@[" in body:
            return None
        if len(body) > 40 or not re.search(r"\b(test|testing|ping)\b", body, re.I):
            return None
        now, n = time.time(), m.get("path_len", -1)
        sent = m.get("sender_timestamp") or 0
        if n is None or not 0 <= n < 255 or 120 < now - sent < 2 * 86400:   # unknown hops, or old
            return None
        self.ack_last = {k: t for k, t in self.ack_last.items() if now - t < 3600}
        self.ack_sent = [t for t in self.ack_sent if now - t < 3600]
        if now - self.ack_last.get(sender, 0) < self.ACK_EVERY or len(self.ack_sent) >= self.ACK_PER_HOUR:
            return None
        self.ack_last[sender] = now
        self.ack_sent.append(now)
        how = "direct" if n == 0 else f"{n} hop{'s' if n != 1 else ''}"
        return fit(f"@[{sender}] {how} to {place}")

    async def send_test_ack(self, idx, text, sender=""):
        """Answer a test with the route link MeshKit's bot posts for it. Only MeshKit can make
        those, and it answers about one test in four: with none in time, send `text` (N hops),
        or nothing after /ack hops off."""
        began = time.time()
        hops = self.settings.get("ack_hops", True)
        if not hops:
            text = ""
        wait = self.MESHKIT_WAIT_HOPS if hops else self.MESHKIT_WAIT
        await asyncio.sleep(3)                          # let the flood of the test die down
        if self.settings.get("ack_link", True):
            while time.time() - began < wait and self.settings.get("ack_place"):
                when, url, _ = self.meshkit_links.get(sender, (0, "", 0))
                if when >= began - 2:
                    if self.settings.get("ack_mine") and not self.through_mine(url):
                        break                           # not our business: as if there were no link
                    link = f"@[{sender}] route to MeshKit Bot: {url}"
                    me = (self.mc.self_info or {}).get("name", "")
                    # our name travels in the same 160 bytes; a cut link would be useless
                    if len(link.encode()) <= min(MAX_BYTES, 158 - len(me.encode())):
                        text = link
                    await asyncio.sleep(2)              # let the bot's own post die down
                    break
                await asyncio.sleep(1)
        if text and self.settings.get("ack_place"):     # not switched off while waiting
            self.show_sent(("ch", idx), text, "me (bot)")
            await self.send_channel(idx, text)
        else:                                           # not answered: doesn't use up the limits
            when = self.ack_last.pop(sender, None)
            if when in self.ack_sent:
                self.ack_sent.remove(when)

    def show_sent(self, target, text, who):
        """Show a message not typed here: the bot's, or from the web page."""
        kind, val = target
        where = f"{MAGENTA}[{self.channels.get(val, f'ch{val}')}]{RESET} " if kind == "ch" else ""
        self.show_message(target, f"{DIM}{stamp()}{RESET} {where}{BOLD}{who}{RESET}: {text}")

    # ---------- route links made by MeshKit's bot (meshkit.app) ----------
    MESHKIT_WAIT = 90                # seconds to wait for its answer to a test
    MESHKIT_WAIT_HOPS = 30           # the same when "N hops" is sent without one: not too late
    MESHKIT_RE = re.compile(r"@\[(.+?)\] Heard you through (\d+) repeaters?\b.*?"
                            r"(https://meshkit\.app/p/[A-Za-z0-9_-]+)")

    @staticmethod
    def meshkit_hops(url):
        """The repeater codes in a meshkit.app route link, or None if it isn't as expected:
        a byte whose low half is the code size, two for the day, the codes, and four more."""
        try:
            data = url.rsplit("/", 1)[-1]
            b = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))
        except ValueError:
            return None
        size, codes = (b[0] & 15 if b else 0), b[3:-4]
        if not 1 <= size <= 4 or len(b) < 7 or len(codes) % size:
            return None
        return [codes[i:i + size].hex() for i in range(0, len(codes), size)]

    def through_mine(self, url):
        """True if the route in this link passes one of our own repeaters (/ack link mine). A
        one-byte code fits too many repeaters to count."""
        prefix = self.settings.get("ack_mine", "").lower()
        keys = [c["public_key"] for c in [*self.mc.contacts.values(), *self.heard_nodes().values()]
                if c.get("type") in (2, 3) and c["adv_name"].lower().startswith(prefix)]
        return any(len(h) >= 4 and k.startswith(h) for h in self.meshkit_hops(url) or [] for k in keys)

    def note_meshkit(self, ch, sender, body):
        """Remember the link if this is MeshKit Bot's answer to someone's test."""
        mt = self.MESHKIT_RE.search(body) if sender == "MeshKit Bot" and ch.lower() == "#test" else None
        if mt:
            self.meshkit_links[mt[1]] = (time.time(), mt[3], int(mt[2]))

    def meshkit_link(self, name):
        """(time, link, repeaters) of the latest link for this name, also from the log; or None."""
        if name in self.meshkit_links:
            return self.meshkit_links[name]
        found = None
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    if "meshkit.app/p/" not in line or f"@[{name}]" not in line:
                        continue
                    mt = re.match(r"(\S+ \S+)\s+IN\s+#test\s+MeshKit Bot(?: direct| \d+ hops?)?: (.*)", line)
                    got = self.MESHKIT_RE.search(mt[2]) if mt else None
                    if got and got[1] == name:
                        found = (time.mktime(time.strptime(mt[1], "%Y-%m-%d %H:%M:%S")), got[3], int(got[2]))
        except (OSError, ValueError):
            pass
        return found if found and time.time() - found[0] < 90 * 86400 else None    # links expire

    def bot_route_text(self, sender, m):
        """Answer to a "route" DM: their MeshKit link, else the repeaters the DM came through."""
        got = self.meshkit_link(sender["adv_name"])
        if got:
            when = time.strftime("%H:%M" if time.time() - got[0] < 43200 else "%b %d %H:%M", time.localtime(got[0]))
            text = f"[bot] MeshKit Bot heard you through {got[2]} repeater{'s' if got[2] != 1 else ''} at {when}: {got[1]}"
            return text if len(text.encode()) <= MAX_BYTES else f"[bot] {got[1]}"
        hint = ". For a map link send test in #test, then route here"
        hops = m.get("route_heard")
        if hops is None:
            head = "[bot] your message didn't list its repeaters"
        elif not hops:
            head = "[bot] I heard you direct"
        else:
            head = "[bot] you came via " + ">".join(self.hop_name(h) if "(" not in self.hop_name(h) else h for h in hops)
        room = MAX_BYTES - len(hint.encode())
        if len(head.encode()) > room:
            head = fit(head, room - 3) + "..."
        return head + hint

    def cmd_ack(self, arg):
        """/ack [on <place> | off | link on|mine [name]|off | hops on|off]"""
        words = arg.split()
        sub = words[0].lower() if words else ""
        if sub == "on" and len(words) > 1:
            self.settings["ack_place"] = " ".join(words[1:])
            save_settings(self.settings)
        elif sub == "off":
            self.settings.pop("ack_place", None)
            save_settings(self.settings)
        elif sub == "link" and len(words) in (2, 3) and words[1].lower() == "mine":
            self.settings["ack_link"], self.settings["ack_mine"] = True, words[2] if len(words) == 3 else "TT"
            save_settings(self.settings)
        elif sub in ("link", "hops") and len(words) == 2 and words[1].lower() in ("on", "off"):
            self.settings[f"ack_{sub}"] = words[1].lower() == "on"
            if sub == "link":
                self.settings.pop("ack_mine", None)
            save_settings(self.settings)
        elif sub:
            info("usage: /ack on <place> | off | link on|mine [name]|off | hops on|off")
            return
        place = self.settings.get("ack_place")
        link, hops = self.settings.get("ack_link", True), self.settings.get("ack_hops", True)
        if not place or not (link or hops):
            info("#test replies off" + ("" if not place else " (links and hops are both off)"))
        elif not hops:
            info(f"#test replies ON: only the sender's meshkit.app route link; no reply if MeshKit "
                 f"doesn't make one within {self.MESHKIT_WAIT} s")
        elif self.settings.get("ack_link", True):
            info(f"#test replies ON: the sender's meshkit.app route link, or N hops to {place} "
                 f"if MeshKit doesn't answer them within {self.MESHKIT_WAIT_HOPS} s")
        else:
            info(f"#test replies ON: @[sender] N hops to {place}")
        if place and link and self.settings.get("ack_mine"):
            info(f"only links whose route goes through a repeater named {self.settings['ack_mine']}...")

    # ---------- /channels keep: catch-up for people who missed channel messages ----------
    KEEP_COUNT = 50                  # messages kept per channel
    MISSED_MAX = 10                  # messages sent for a plain "missed"
    MISSED_MOST = 20                 # the most anyone can ask for with "missed <n>"
    MISSED_EVERY = 600               # seconds between requests by the same person
    MISSED_PER_HOUR = 12             # requests answered per hour, everyone together

    def kept_channels(self):
        return self.settings.get("keep_channels", [])

    def is_open_channel(self, idx):
        """True for a hashtag channel whose key is made from its name, so that anyone could
        read it anyway. A "#name" channel can also have a secret key of its own."""
        name = self.channels.get(idx, "")
        return name.startswith("#") and \
            self.channel_keys.get(idx) == hashlib.sha256(name.encode()).digest()[:16]

    def kept_file(self):
        return os.path.join(os.path.dirname(SETTINGS_FILE), "kept.json")

    def load_kept(self):
        """{channel: [[time, sender, text], ...]}, oldest first."""
        if self._kept is None:
            try:
                with open(self.kept_file(), encoding="utf-8") as f:
                    self._kept = json.load(f)
            except (OSError, ValueError):
                self._kept = {}
        return self._kept

    def keep_message(self, idx, sender, text, sent=None):
        """Remember a message of a kept channel (across restarts)."""
        channel = self.channels.get(idx, "").lower()
        if channel not in self.kept_channels() or not self.is_open_channel(idx):
            return
        now = time.time()
        when = sent if sent and now - 7 * 86400 < sent < now + 60 else now    # their clock may be off
        kept = self.load_kept()
        kept[channel] = (kept.get(channel, []) + [[int(when), sender, " ".join(text.split())]])[-self.KEEP_COUNT:]
        self.save_kept()

    def save_kept(self):
        try:
            tmp = self.kept_file() + ".tmp"
            with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
                json.dump(self._kept, f)
            os.replace(tmp, self.kept_file())
        except OSError as e:
            info(f"{YELLOW}couldn't save the kept messages: {e}")

    def missed_request(self, text, channel=None):
        """(kept channel, how many or None for the new ones) that "missed [channel] [n]" asks
        for, sent privately or posted in `channel`. The channel is "?" if it has to be named (or
        isn't kept). None if the message is something else ("missed you!")."""
        words = (text or "").strip().lower().rstrip(" .!?").split()
        kept = self.kept_channels()
        if not kept or not words or words[0] != "missed" or (channel and channel not in kept):
            return None
        words, count = words[1:], None
        if words and re.fullmatch(r"[0-9]{1,4}", words[-1]) and "#" + words[-1] not in kept:
            count = max(1, min(self.MISSED_MOST, int(words.pop())))
        if len(words) > 1:
            return None
        if not words:
            return channel or (kept[0] if len(kept) == 1 else "?"), count
        name = "#" + words[0].lstrip("#")
        if channel:                                      # only that channel's own messages there
            return (name, count) if name == channel else None
        return (name, count) if name in kept else ("?", count) if words[0].startswith("#") else None

    async def missed_in_channel(self, idx, name, channel, count, sent=None):
        """Answer a "missed" posted in the channel, privately, so the channel stays quiet."""
        if not self.is_open_channel(idx):
            return
        await self.mc.ensure_contacts(follow=True)
        people = [c for c in self.mc.contacts.values() if c.get("type") == 1 and c["adv_name"] == name]
        if people:
            person = max(people, key=self.last_heard)
            await asyncio.sleep(3)                       # let the flood of the request die down
            await self.send_missed(person, channel, count, sent)
            return
        now = time.time()
        self._missed_times = [t for t in self._missed_times if now - t < 3600]
        if sent and 600 < now - sent < 7 * 86400 or now - self._missed_listed.get(name, 0) < self.MISSED_EVERY \
                or len(self._missed_times) >= self.MISSED_PER_HOUR:
            return
        self._missed_listed[name] = now
        self._missed_times.append(now)
        text = fit(f"@[{name}] I can't message you yet: send a flood advert, then ask again")
        self.show_sent(("ch", idx), text, "me (bot)")
        await self.send_channel(idx, text)

    async def send_missed(self, person, channel, count=None, sent=None):
        """Privately send someone the kept messages they haven't been sent yet, or the last `count`."""
        now, key = time.time(), person["public_key"]
        if sent and 600 < now - sent < 7 * 86400:        # asked long ago (we were offline)
            return
        last, warned = self._missed_asked.get(key, (0, False))
        self._missed_times = [t for t in self._missed_times if now - t < 3600]
        wait = self.MISSED_EVERY - (now - last)
        if wait > 0 or len(self._missed_times) >= self.MISSED_PER_HOUR:
            if not warned:                               # say so once, then stay quiet
                self._missed_asked[key] = (last if wait > 0 else now, True)
                await self.send_dm(person, "[bot] missed: please wait "
                                   f"{max(1, round(wait / 60)) if wait > 0 else 10} min before asking again")
            return
        if channel == "?":                               # they may ask again at once, by name
            if now - self._missed_listed.get(key, 0) < self.MISSED_EVERY:
                return
            self._missed_listed[key] = now
            self._missed_times.append(now)
            await self.send_dm(person, fit("[bot] send: missed <channel>. Channels: " +
                                           ", ".join(self.kept_channels())))
            return
        self._missed_asked[key] = (now, False)
        self._missed_times.append(now)
        async with self._missed_lock:                    # one person at a time
            kept = list(self.load_kept().get(channel, []))
            seen = self._missed_seen.setdefault((key, channel), [])
            seen[:] = [e for e in seen if e in kept]
            new = [e for e in kept if (count or e not in seen) and e[1] != person["adv_name"]]
            if not new:
                await self.send_dm(person, f"[bot] {channel}: nothing new")
                return
            older = 0 if count else len(new) - self.MISSED_MAX
            new = new[-(count or self.MISSED_MAX):]
            head = f"[bot] {channel}, last {len(new)}" + (f" ({older} older not sent)" if older > 0 else "") + ": "
            sent_count = 0
            for post, complete in self.missed_posts(head, new):
                self.show_sent(("dm", key), post, f"me (bot) -> {person['adv_name']}")
                res = await self.send_dm(person, post) or {}
                if not res.get("delivered"):             # out of reach: don't waste airtime
                    self._missed_asked[key] = (time.time() - self.MISSED_EVERY + 60, False)   # retry in 1 min
                    info(f"{YELLOW}{person['adv_name']} didn't confirm; stopped sending missed messages")
                    return
                seen += [e for e in new[sent_count:complete] if e not in seen]    # only what they confirmed
                sent_count = complete

    @staticmethod
    def missed_posts(head, entries):
        """The messages packed into as few radio messages as possible, long ones split:
        [(text, how many of the messages are complete once this one arrives)]."""
        posts, cur = [], head
        today = time.strftime("%Y%m%d")
        for i, (when, sender, text) in enumerate(entries):
            t = time.localtime(when)
            piece = time.strftime("%H:%M" if time.strftime("%Y%m%d", t) == today else "%b %d %H:%M", t)
            piece += f" {sender}: {text}"
            if cur and cur != head:
                if len((cur + " | " + piece).encode()) <= MAX_BYTES:
                    cur += " | " + piece
                    continue
                posts.append((cur, i))
                cur = ""
            cur += piece
            while len(cur.encode()) > MAX_BYTES:
                part = fit(cur)
                posts.append((part, i))
                cur = cur[len(part):]
        return posts + ([(cur, len(entries))] if cur else [])

    def cmd_keep(self, words):
        """/channels keep [#name [off]]"""
        kept = self.kept_channels()
        if not words:
            info("kept channels: " + (", ".join(kept) or "none") +
                 '. To catch up, anyone can post "missed" or "missed 5" there, or send it to this companion')
            return
        name = "#" + words[0].lstrip("#").lower()
        if len(words) > 1:
            if words[1].lower() != "off" or len(words) > 2:
                info("usage: /channels keep [#name [off]]")
                return
            if name not in kept:
                info(f"{name} isn't kept")
                return
            self.settings["keep_channels"] = [k for k in kept if k != name]
            save_settings(self.settings)
            self.load_kept().pop(name, None)
            self.save_kept()
            info(f"{name} is no longer kept; its stored messages were deleted")
            return
        # only hashtag channels: anyone may ask for the messages, so never a private channel's
        idx = next((i for i, n in self.channels.items() if n.lower() == name), None)
        if idx is None:
            info(f"{name} isn't a hashtag channel on this companion (/channels add {name})")
            return
        if not self.is_open_channel(idx):
            info(f"{YELLOW}{name} has a secret key of its own; not keeping it, because anyone could "
                 "then ask for its messages")
            return
        if name not in kept:
            self.settings["keep_channels"] = kept + [name]
            save_settings(self.settings)
        info(f'keeping the last {self.KEEP_COUNT} messages of {name} from now on. To catch up, anyone can '
             f'post "missed" or "missed 5" there, or send this companion a private "missed {name[1:]}"')

    @staticmethod
    def route(c):
        n = c.get("out_path_len", -1)
        if n is None or n < 0:
            return "flood"
        return "direct" if n == 0 else f"{n} hop{'s' if n != 1 else ''}"

    def log_node(self, c):
        """The node behind an advert: its full key and the position it gave then."""
        if not c or not c.get("public_key"):
            return
        pos = f"{c.get('adv_lat'):.6f},{c.get('adv_lon'):.6f}" if self.has_loc(c) else "none"
        self.log("STAT", "node", c.get("adv_name", "?"),
                 f"{CONTACT_TYPES.get(c.get('type'), '?')}, key {c['public_key']}, pos {pos}, "
                 f"advert time {c.get('last_advert', 0)}")

    async def on_advert(self, event):
        key = event.payload.get("public_key", "")
        is_new = key not in self.mc.contacts
        arrived = self.advert_path(key)
        arrived = f"; heard {arrived}" if arrived else ""
        await self.mc.ensure_contacts(follow=True)      # pick up the updated/new contact
        c = self.mc.contacts.get(key)
        name = c["adv_name"] if c else key[:12]
        kind = CONTACT_TYPES.get(c["type"], "?") if c else "?"
        self.log_node(c)
        if is_new:
            self.log("ADV", "new node", name, f"{kind}{arrived}")
            line = f"{DIM}{stamp()}{RESET} {YELLOW}{BOLD}~ NEW node: {name}{RESET} {DIM}({kind}"
            if not self.side(f"{line}{arrived}){RESET}") and self.adverts != "off":
                print(f"{line}){RESET}")
        else:
            self.log("ADV", "advert", name, f"{kind}, saved route {self.route(c)}{arrived}")
            line = f"{DIM}{stamp()} ~ advert from {name} ({kind}, {self.route(c)}"
            if not self.side(f"{line}{arrived}){RESET}") and self.adverts == "all":
                print(f"{line}){RESET}")

    async def on_new_contact(self, event):
        # only sent when the companion is set to add contacts manually
        c = event.payload
        kind = CONTACT_TYPES.get(c.get("type"), "?")
        name = c.get("adv_name", "?")
        print(f"{DIM}{stamp()}{RESET} {YELLOW}{BOLD}~ NEW node (pending — /add {name}): "
              f"{name}{RESET} {DIM}({kind}){RESET}")
        arrived = self.advert_path(c.get("public_key", ""))
        self.log("ADV", "new (pending)", name, kind + (f"; heard {arrived}" if arrived else ""))
        self.log_node(c)

    # ---------- /heard ----------
    @staticmethod
    def ago(secs, suffix=True):
        secs = max(0, int(secs))
        for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
            if secs >= size:
                return f"{secs // size}{unit}{' ago' if suffix else ''}"
        return "just now" if suffix else "<1m"

    @staticmethod
    def last_heard(c):
        """Best guess at when we last heard from a contact: the newer of the node's own
        advert time (its clock) and the companion's record-update time (our clock)."""
        sent, seen = c.get("last_advert", 0) or 0, c.get("lastmod", 0) or 0
        if Chat.clock_wrong(c, time.time()):
            sent = 0                    # node's clock is off; trust only our own record
        return max(sent, seen)

    @staticmethod
    def clock_wrong(c, now):
        sent, seen = c.get("last_advert", 0) or 0, c.get("lastmod", 0) or 0
        return bool(sent) and (sent > now + 3600 or (seen and seen - sent > 30 * 86400))

    def show_contacts(self, arg=""):
        """/contacts [name|distance|hops]: every contact with its route length and distance.
        Nearest or fewest hops first; unknown distances and flood (no route yet) go last."""
        order = arg.strip().lower() or "name"
        if order not in CONTACT_SORTS:
            info("usage: /contacts [name|distance|hops]")
            return
        me = self.mc.self_info or {}
        has_me = bool(me.get("adv_lat") or me.get("adv_lon"))

        def meters(c):
            if not has_me or not self.has_loc(c):
                return math.inf
            return self.distance_m(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"])

        def hops(c):
            n = c.get("out_path_len", -1)
            return math.inf if n is None or n < 0 else n

        keys = {"name": lambda c: (),
                "distance": lambda c: (meters(c),),
                "hops": lambda c: (hops(c), meters(c))}
        for c in sorted(self.mc.contacts.values(),
                        key=lambda c: (*keys[order](c), c["adv_name"].lower())):
            print(f"   {c['adv_name']:<30} {DIM}{CONTACT_TYPES.get(c['type'], '?'):<10}"
                  f"{self.route(c):<9}{self._distance_text(c)}{RESET}")
        if order == "distance" and not has_me:
            info("set your companion's position (/location) to sort by distance")

    async def show_heard(self, query=""):
        """Contacts sorted by when they were last heard; flags nodes whose clock is clearly wrong."""
        await self.mc.ensure_contacts(follow=True)
        now = time.time()
        rows = [c for c in self.mc.contacts.values() if query.lower() in c["adv_name"].lower()]
        rows.sort(key=self.last_heard, reverse=True)
        if not rows:
            info("no matching contacts")
        for c in rows:
            t = self.last_heard(c)
            heard = self.ago(now - t) if t else "never"
            note = ""
            if self.clock_wrong(c, now):
                sent = time.strftime('%Y-%m-%d', time.localtime(c["last_advert"]))
                note = f"  {RED}(node clock wrong: says {sent}){RESET}"
            print(f"   {c['adv_name']:<28} {DIM}{CONTACT_TYPES.get(c['type'], '?'):<9}{RESET}"
                  f"{heard:>10}   {DIM}{self.route(c)}{RESET}{note}")

    # ---------- /info & paths ----------
    @staticmethod
    def decode_hops(hexpath, mode):
        if mode is None or mode < 0 or not hexpath:
            return []
        size = (mode + 1) * 2                     # hex chars per hop
        return [hexpath[i:i + size] for i in range(0, len(hexpath), size)]

    def format_hop(self, h, include_hex=True):
        matches = [c["adv_name"] for c in self.mc.contacts.values()
                   if c["public_key"].startswith(h) and c.get("type") in (2, 3)]
        if len(matches) == 1:
            return f"{matches[0]} ({h})" if include_hex else matches[0]
        if len(matches) > 1:
            return f"{h} ({'/'.join(matches[:3])}{'…' if len(matches) > 3 else ''}?)"
        return h

    def path_names(self, hexpath, mode):
        """Turn a path (hex string of hop hashes) into repeater names where known."""
        return [self.format_hop(h) for h in self.decode_hops(hexpath, mode)]

    async def cmd_info(self, query):
        await self.mc.ensure_contacts(follow=True)
        c = self.find_contact(query)
        if not c:
            return
        await self.show_contact(c)

    async def show_contact(self, c):
        now = time.time()
        row = lambda k, v: print(f"   {DIM}{k:<20}{RESET}{v}")
        print(f"   {BOLD}{c['adv_name']}{RESET}")
        row("type", CONTACT_TYPES.get(c.get("type"), f"unknown ({c.get('type')})"))
        row("public key", c["public_key"])
        lat, lon = c.get("adv_lat", 0), c.get("adv_lon", 0)
        if lat or lon:
            loc_str = f"{lat:.6f}, {lon:.6f}"
            me = self.mc.self_info or {}
            if me.get("adv_lat") or me.get("adv_lon"):
                d = self.distance_m(me["adv_lat"], me["adv_lon"], lat, lon)
                dist = distance_text(d)
                loc_str += f"  {DIM}({dist} {bearing_text(me['adv_lat'], me['adv_lon'], lat, lon)}){RESET}"
            row("location", loc_str)
        else:
            row("location", "not shared")
        sent = c.get("last_advert", 0)
        if sent:
            clock = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(sent))
            note = f"  {RED}(clock looks wrong){RESET}" if self.clock_wrong(c, now) else ""
            row("advert time", f"{clock}  {DIM}(node's own clock){RESET}{note}")
        t = self.last_heard(c)
        row("last heard", self.ago(now - t) if t else "never")
        # route we use to reach it and route its latest advert arrived on
        route_str, advert_str, adv = await self._route_and_advert_info(c)
        row("route to it", route_str)
        n = c.get("out_path_len", -1)
        if n is not None and n > 0:
            row("out path (hex)", f"{c.get('out_path', '')}  {DIM}({(c.get('out_path_hash_mode') or 0) + 1}-byte hops){RESET}")
        row("advert came via", advert_str)
        hops = []
        if n is not None and n >= 0:
            hops.append(f"{n} by saved route")
        if adv and adv.get("path_len", -1) >= 0:
            hops.append(f"{adv['path_len']} by last advert")
        row("hops away", ", ".join(hops) if hops else "unknown (no route or advert path yet)")

    async def _route_and_advert_info(self, c):
        out = self.path_names(c.get("out_path", ""), c.get("out_path_hash_mode"))
        n = c.get("out_path_len", -1)
        route_str = ("flood (no saved path)" if n is None or n < 0
                     else ("direct (zero hops)" if n == 0 else " → ".join(out)))
        ev = await self.mc.commands.get_advert_path(c)
        advert_payload = None
        if ev.type == EventType.ADVERT_PATH:
            advert_payload = ev.payload
            a = ev.payload
            if a.get("path_len", -1) == 0:
                arrived = "direct (heard it without a repeater)"
            elif a.get("path_len", -1) > 0:
                arrived = " → ".join(self.path_names(a["path"], a["path_hash_mode"])) + " → you"
            else:
                arrived = "unknown"
        else:
            arrived = f"{DIM}not recorded{RESET}"
        return route_str, arrived, advert_payload

    # ---------- /trace, /bestpath, /path ----------
    @staticmethod
    def _is_hex(s):
        return bool(s) and len(s) % 2 == 0 and all(ch in "0123456789abcdefABCDEF" for ch in s)

    def _repeater_by_prefix(self, hex_prefix):
        p = hex_prefix.lower()
        matches = [c for c in self.mc.contacts.values()
                   if c["public_key"].lower().startswith(p) and c.get("type") in (2, 3)]
        return matches[0] if len(matches) == 1 else None

    def _min_unique_width(self, contacts_list, widths=(2, 4, 8)):
        reps = [c for c in self.mc.contacts.values() if c.get("type") in (2, 3)]
        for w in widths:
            ok = True
            for target in contacts_list:
                pref = target["public_key"][:w].lower()
                hits = [r for r in reps if r["public_key"][:w].lower() == pref]
                if len(hits) > 1:
                    ok = False
                    break
            if ok:
                return w
        return widths[-1]

    def _normalize_hops(self, items, valid_widths, truncate_6_to_4=False):
        """Convert contacts or hex prefixes into (list_of_uniform_hex_hops, width) or (None, None)."""
        if not items:
            return [], valid_widths[0]
        resolved, raw_lengths = [], []
        for item in items:
            if isinstance(item, dict):
                resolved.append(item)
            else:
                rep = self._repeater_by_prefix(item)
                if rep is not None:
                    resolved.append(rep)
                else:
                    h = item.lower()
                    if truncate_6_to_4 and len(h) == 6:
                        h = h[:4]       # trace supports 1, 2, 4, 8 byte hashes (not 3-byte)
                    resolved.append(h)
                    raw_lengths.append(len(h))
        if raw_lengths:
            if len(set(raw_lengths)) != 1 or raw_lengths[0] not in valid_widths:
                return None, None
            width = raw_lengths[0]
        else:
            known = [x for x in resolved if isinstance(x, dict)]
            width = self._min_unique_width(known, valid_widths)
        return [x["public_key"][:width].lower() if isinstance(x, dict) else x for x in resolved], width

    def _normalize_trace_hops(self, items):
        hops, _ = self._normalize_hops(items, (2, 4, 8, 16), truncate_6_to_4=True)
        return hops

    def _normalize_path_hops(self, items):
        if not items:
            return "", 0
        hops, width = self._normalize_hops(items, (2, 4, 6))
        if hops is None:
            return None, None
        return "".join(hops), (width // 2) - 1

    def _parse_hop_tokens(self, tokens, valid_hex_lengths):
        """Parse repeater names or hex prefixes into items for _normalize_hops; returns (items, err)."""
        items = []
        for tok in tokens:
            if self._is_hex(tok):
                if len(tok) not in valid_hex_lengths:
                    allowed = ", ".join(str(x) for x in valid_hex_lengths)
                    return None, f"invalid hex hop '{tok}' (use {allowed} hex chars)"
                items.append(tok.lower())
            else:
                matches = self.repeaters_matching(tok)
                if len(matches) == 1:
                    items.append(matches[0])
                elif matches:
                    return None, "ambiguous repeater '" + tok + "': " + ", ".join(m["adv_name"] for m in matches)
                else:
                    return None, f"no repeater/room matching '{tok}'"
        return items, None

    def _roundtrip_trace_hops(self, outbound_hops, target_contact=None):
        """Build round-trip trace hop list from one-way outbound hops (and optional repeater target)."""
        if target_contact is not None and target_contact.get("type") in (2, 3):
            items = list(outbound_hops) + [target_contact] + list(reversed(outbound_hops))
        elif outbound_hops:
            items = list(outbound_hops) + list(reversed(outbound_hops[:-1]))
        else:
            return None
        return self._normalize_trace_hops(items)

    @staticmethod
    def _snr_color(snr):
        if snr >= 5:
            return GREEN
        if snr > 0:
            return YELLOW
        return RED

    def format_trace_chain(self, nodes):
        parts = ["you"]
        for n in nodes:
            snr = n.get("snr")
            snr_txt = f"{self._snr_color(snr)}{snr:+.2f} dB{RESET}" if snr is not None else "?"
            dest = self.format_hop(n["hash"]) if "hash" in n else "you"
            parts.append(f"──({snr_txt})──▶ {dest}")
        return " ".join(parts)

    async def run_trace(self, hops):
        """Send a trace along *hops* (list of equal-length hex prefixes) and return (payload, error)."""
        if not hops:
            return None, "no hops to trace"
        tag = random.randint(1, 0xFFFFFFFF)
        expected_tags = {tag}
        fut = asyncio.get_running_loop().create_future()

        def on_trace(event):
            p = event.payload or {}
            a = event.attributes or {}
            ev_tag = p.get("tag", a.get("tag"))
            if ev_tag in expected_tags and not fut.done():
                fut.set_result(p)

        sub = self.mc.dispatcher.subscribe(EventType.TRACE_DATA, on_trace)
        try:
            ev = await self.mc.commands.send_trace(auth_code=0, tag=tag, flags=None, path=",".join(hops))
            if ev.type == EventType.ERROR:
                return None, f"trace failed: {ev.payload}"
            ack = (ev.payload or {}).get("expected_ack")
            if isinstance(ack, (bytes, bytearray)) and len(ack) == 4:
                expected_tags.add(int.from_bytes(ack, "little"))
            ms = (ev.payload or {}).get("suggested_timeout", 0)
            wait = max(0.05, ms / 1000 * 1.5) if ms else TRACE_DEFAULT_TIMEOUT
            try:
                payload = await asyncio.wait_for(fut, timeout=wait)
            except asyncio.TimeoutError:
                return None, "timeout waiting for trace reply"
            return payload, None
        finally:
            sub.unsubscribe()

    def _contact_trace_hops(self, c):
        out_hops = self.hop_list(c)
        if c.get("type") in (2, 3):
            return self._roundtrip_trace_hops(out_hops, c), c, None
        if out_hops:
            note = (f"{DIM}({c['adv_name']} is a {CONTACT_TYPES.get(c.get('type'), 'contact')} node; "
                    f"tracing repeater path to its last hop){RESET}")
            return self._roundtrip_trace_hops(out_hops), c, note
        return None, c, (f"{c['adv_name']} is a {CONTACT_TYPES.get(c.get('type'), 'contact')} node with no "
                         "saved repeater path (only repeaters/rooms forward trace packets)")

    def _resolve_trace_tokens(self, arg):
        # Support contact names containing spaces when no comma is used
        if "," not in arg:
            q = arg.strip().lower()
            matches = [c for c in self.mc.contacts.values() if c["adv_name"].lower() == q]
            if not matches and " " in q:
                matches = [c for c in self.mc.contacts.values() if q in c["adv_name"].lower()]
            if len(matches) == 1:
                return self._contact_trace_hops(matches[0])

        tokens = [t for t in arg.replace(",", " ").split() if t]
        if not tokens:
            return None, None, "usage: /trace [contact | hop1,hop2,...]"
        if len(tokens) == 1:
            tok = tokens[0]
            if self._is_hex(tok):
                if len(tok) not in (2, 4, 8, 16):
                    return None, None, "hex hop length must be 2, 4, 8, or 16 characters"
                return [tok.lower()], None, None
            c = self.find_contact(tok)
            return self._contact_trace_hops(c) if c else (None, None, None)

        items, err = self._parse_hop_tokens(tokens, (2, 4, 8, 16))
        if err:
            return None, None, err
        hops = self._normalize_trace_hops(items)
        if hops is None:
            return None, None, "hex hops in one trace must all have the same length (2, 4, 8, or 16 chars)"
        return hops, None, None

    async def cmd_trace(self, arg):
        await self.mc.ensure_contacts(follow=True)
        if not arg:
            c = self.admin_contact() or self.current_dm_contact()
            if c is None:
                info("usage: /trace [contact | hop1,hop2,...]")
                return
            arg = c["adv_name"]
        hops, target_c, note = self._resolve_trace_tokens(arg)
        if hops is None:
            if note:
                info(note)
            return
        if note:
            info(note)
        route_lbl = " → ".join(self.format_hop(h) for h in hops)
        info(f"tracing: you → {route_lbl} → you ...")
        payload, err = await self.run_trace(hops)
        if err:
            info(f"{YELLOW}trace: {err}")
            self.log("STAT", "trace", target_c["adv_name"] if target_c else ",".join(hops), f"failed: {err}")
            return
        nodes = payload.get("path") or []
        if not nodes:
            info(f"{YELLOW}trace reply had no hop metrics (path_len={payload.get('path_len', 0)})")
            return
        chain = self.format_trace_chain(nodes)
        snrs = [n["snr"] for n in nodes if "snr" in n]
        summary = f"  {DIM}(min {min(snrs):+.2f} dB, avg {sum(snrs)/len(snrs):+.2f} dB){RESET}" if snrs else ""
        print(f"   {chain}{summary}")
        who = target_c["adv_name"] if target_c else ",".join(hops)
        self.log("STAT", "trace", who, " ".join(f"{n.get('hash', 'you')}:{n.get('snr', '?')}" for n in nodes))

    async def _confirm(self, question):
        if self.prompt_session is None:
            return False
        try:
            ans = await self.ask(question)
        except (EOFError, KeyboardInterrupt):
            return False
        return ans.strip().lower() in ("y", "yes")

    async def _set_contact_path(self, c, out_hops):
        """Apply *out_hops* (empty list = direct 0-hop) to contact *c* on the companion."""
        path_hex, mode = self._normalize_path_hops(out_hops)
        if path_hex is None:
            info(f"{RED}cannot encode path (hops must be 1, 2, or 3 bytes each)")
            return False
        ev = await self.mc.commands.change_contact_path(c, path_hex, path_hash_mode=mode)
        if ev.type == EventType.ERROR:
            info(f"{RED}failed to set path for {c['adv_name']}: {ev.payload}")
            return False
        c["out_path"] = path_hex
        c["out_path_hash_mode"] = mode
        c["out_path_len"] = len(out_hops)
        self.invalidate_ui()
        return True

    async def _reset_contact_path(self, c):
        ev = await self.mc.commands.reset_path(c)
        if ev.type == EventType.ERROR:
            info(f"{RED}failed to reset path to {c['adv_name']}: {ev.payload}")
            return False
        c["out_path"], c["out_path_len"] = "", -1
        self.invalidate_ui()
        info(f"path to {c['adv_name']} reset; next message will flood")
        return True

    def _candidate_direct_repeaters(self, target, limit=3):
        """Return direct/recent repeaters as 1-hop bridge candidates for *target*."""
        me = self.mc.self_info or {}
        has_me = bool(me.get("adv_lat") or me.get("adv_lon"))
        reps = [r for r in self.mc.contacts.values()
                if r.get("type") in (2, 3) and r["public_key"] != target["public_key"]
                and r.get("out_path_len") == 0]
        if self.has_loc(target):
            reps.sort(key=lambda r: (
                self.distance_m(target["adv_lat"], target["adv_lon"], r["adv_lat"], r["adv_lon"])
                + (self.distance_m(me["adv_lat"], me["adv_lon"], r["adv_lat"], r["adv_lon"])
                   if has_me else 0)
                if self.has_loc(r) else float("inf"),
                -self.last_heard(r),
            ))
        else:
            reps.sort(key=self.last_heard, reverse=True)
        return reps[:limit]

    async def cmd_bestpath(self, arg):
        await self.mc.ensure_contacts(follow=True)
        c = self.find_contact(arg) if arg else (self.admin_contact() or self.current_dm_contact())
        if not c:
            if not arg:
                info("usage: /bestpath <contact>")
            return
        is_rep = c.get("type") in (2, 3)
        candidates = []   # list of (label, out_hops_list_or_contacts)
        seen_keys = set()

        def add_cand(label, hops):
            path_hex, _ = self._normalize_path_hops(hops)
            if path_hex is None:
                return
            # Avoid looping hops or passing through target itself
            tpref = c["public_key"].lower()
            hop_hexes = [h["public_key"][:4].lower() if isinstance(h, dict) else h.lower() for h in hops]
            if len(hop_hexes) != len(set(hop_hexes)):
                return
            if any((isinstance(hops[i], dict) and hops[i]["public_key"] == c["public_key"])
                   or (not isinstance(hops[i], dict) and self._repeater_by_prefix(h) is c)
                   for i, h in enumerate(hop_hexes)):
                return
            key = tuple(h["public_key"] if isinstance(h, dict) else h.lower() for h in hops)
            if key not in seen_keys:
                seen_keys.add(key)
                candidates.append((label, hops))

        if is_rep:
            add_cand("direct", [])
        cur_hops = self.hop_list(c)
        cur_len = c.get("out_path_len", -1)
        if cur_len == 0:
            add_cand("direct", [])
        elif cur_len > 0 and cur_hops:
            add_cand("saved", cur_hops)

        adv_ev = await self.mc.commands.get_advert_path(c)
        if adv_ev.type == EventType.ADVERT_PATH:
            ap = adv_ev.payload
            if ap.get("path_len", -1) == 0:
                add_cand("direct", [])
            elif ap.get("path_len", -1) > 0:
                adv_hops = list(reversed(self.decode_hops(ap.get("path", ""), ap.get("path_hash_mode"))))
                if adv_hops:
                    add_cand("advert", adv_hops)

        if is_rep:
            for r in self._candidate_direct_repeaters(c, limit=3):
                if len(candidates) >= 5:
                    break
                add_cand(f"via {r['adv_name']}", [r])
        elif hasattr(self.mc.commands, "send_path_discovery_sync"):
            info(f"discovering paths to {c['adv_name']}...")
            disc = await self.mc.commands.send_path_discovery_sync(c)
            if disc is not None and disc.type != EventType.ERROR:
                dp = disc.payload or {}
                dlen = dp.get("out_path_len", -1)
                if dlen == 0:
                    add_cand("discovered", [])
                elif dlen > 0 and dp.get("out_path"):
                    dmode = max(0, (dp.get("out_path_hash_len", 1) or 1) - 1)
                    dhops = self.decode_hops(dp["out_path"], dmode)
                    if dhops:
                        add_cand("discovered", dhops)

        if is_rep and len(candidates) <= 1 and hasattr(self.mc.commands, "send_path_discovery_sync"):
            disc = await self.mc.commands.send_path_discovery_sync(c)
            if disc is not None and disc.type != EventType.ERROR:
                dp = disc.payload or {}
                if dp.get("out_path_len", 0) > 0 and dp.get("out_path"):
                    dmode = max(0, (dp.get("out_path_hash_len", 1) or 1) - 1)
                    dhops = self.decode_hops(dp["out_path"], dmode)
                    if dhops:
                        add_cand("discovered", dhops)

        if not candidates:
            info(f"no candidate paths found for {c['adv_name']} (try /flood or send a message first)")
            return

        results = []
        for idx, (label, hops) in enumerate(candidates):
            trace_hops = self._roundtrip_trace_hops(hops, c if is_rep else None)
            if trace_hops:
                if idx > 0:
                    await asyncio.sleep(TRACE_PROBE_GAP)
                hop_desc = "direct" if not hops else " → ".join(
                    h["adv_name"] if isinstance(h, dict) else self.format_hop(h) for h in hops)
                info(f"probing {label} ({hop_desc})...")
                payload, err = await self.run_trace(trace_hops)
                if payload and payload.get("path"):
                    snrs = [n["snr"] for n in payload["path"] if "snr" in n]
                    min_snr = min(snrs) if snrs else -99.0
                    avg_snr = sum(snrs) / len(snrs) if snrs else -99.0
                    results.append({"label": label, "hops": hops, "ok": True,
                                    "min_snr": min_snr, "avg_snr": avg_snr, "nodes": payload["path"]})
                else:
                    results.append({"label": label, "hops": hops, "ok": False, "err": err or "no reply"})
            else:
                # Direct 0-hop for a non-repeater cannot be traced via send_trace
                results.append({"label": label, "hops": hops, "ok": True,
                                "min_snr": None, "avg_snr": None, "nodes": None})

        working = [r for r in results if r["ok"]]
        if not working:
            info(f"{YELLOW}none of the {len(results)} candidate path(s) replied to trace")
            return

        # Rank: traced > untraced direct, solid SNR (>= -7 dB) before marginal, fewer hops, higher min SNR
        working.sort(key=lambda r: (
            r["min_snr"] is None,
            (r["min_snr"] < -7.0) if r["min_snr"] is not None else False,
            len(r["hops"]),
            -(r["min_snr"] if r["min_snr"] is not None else -99.0),
            -(r["avg_snr"] if r["avg_snr"] is not None else -99.0),
        ))
        best = working[0]
        cur_norm = "" if cur_len == 0 else (None if cur_len < 0 else c.get("out_path", "").lower())
        best_hex, best_mode = self._normalize_path_hops(best["hops"])

        print(f"\n {BOLD}Route comparison for {c['adv_name']}{RESET}")
        for r in results:
            route_txt = "direct (0 hops)" if not r["hops"] else " → ".join(
                h["adv_name"] if isinstance(h, dict) else self.format_hop(h) for h in r["hops"])
            mark = f"{GREEN}★{RESET}" if r is best else (" " if r["ok"] else f"{RED}✗{RESET}")
            if not r["ok"]:
                metric = f"{DIM}{r.get('err', 'failed')}{RESET}"
            elif r["min_snr"] is not None:
                metric = f"min {self._snr_color(r['min_snr'])}{r['min_snr']:+.2f} dB{RESET}, avg {r['avg_snr']:+.2f} dB"
            else:
                metric = f"{DIM}untraced (direct chat){RESET}"
            print(f"   {mark} {r['label']:<18} {route_txt:<36} {metric}")

        if cur_norm is not None and best_hex == cur_norm:
            info(f"{GREEN}current path to {c['adv_name']} is already the best tested")
            return

        best_desc = "direct (0 hops)" if not best["hops"] else " → ".join(
            h["adv_name"] if isinstance(h, dict) else self.format_hop(h) for h in best["hops"])
        if await self._confirm(f"Set path for {c['adv_name']} to {best_desc}? [y/N] "):
            if await self._set_contact_path(c, best["hops"]):
                info(f"{GREEN}path to {c['adv_name']} set to {best_desc} (mode {best_mode})")
                self.log("STAT", "bestpath", c["adv_name"], best_desc)
        else:
            info("cancelled")

    async def cmd_path(self, arg):
        await self.mc.ensure_contacts(follow=True)
        if not arg:
            c = self.admin_contact() or self.current_dm_contact()
            if not c:
                info("usage: /path <contact> [hops | direct | flood | best]")
                return
            rest = ""
        else:
            first, _, tail = arg.partition(" ")
            tail = tail.strip()
            if first.lower() in ("direct", "flood", "best") and not any(
                    x["adv_name"].lower() == first.lower() for x in self.mc.contacts.values()):
                c = self.admin_contact() or self.current_dm_contact()
                if not c:
                    info("usage: /path <contact> [hops | direct | flood | best]")
                    return
                rest = arg.strip()
            else:
                c, rest = self.split_contact_and_rest(arg)
                if c is None:
                    c = self.find_contact(first)
                    if not c:
                        return
                    rest = tail

        if not rest:
            route_str, advert_str, _ = await self._route_and_advert_info(c)
            info(f"{c['adv_name']}: route = {route_str}; advert came via {advert_str}")
            return
        low = rest.lower()
        if low == "best":
            await self.cmd_bestpath(c["adv_name"])
            return
        if low == "flood":
            await self._reset_contact_path(c)
            return
        if low == "direct":
            if await self._set_contact_path(c, []):
                info(f"path to {c['adv_name']} set to direct (0 hops)")
            return

        tokens = [t for t in rest.replace(",", " ").split() if t]
        items, err = self._parse_hop_tokens(tokens, (2, 4, 6))
        if err:
            info(f"{RED}{err}" if "invalid hex" in err else err)
            return
        if await self._set_contact_path(c, items):
            desc = " → ".join(h["adv_name"] if isinstance(h, dict) else self.format_hop(h) for h in items)
            info(f"path to {c['adv_name']} set to {desc}")

    # ---------- /analyze ----------
    @staticmethod
    def distance_m(lat1, lon1, lat2, lon2):
        r = 6371000
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dp, dl = p2 - p1, math.radians(lon2 - lon1)
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return 2 * r * math.asin(math.sqrt(a))

    @staticmethod
    def has_loc(c):
        return bool(c.get("adv_lat") or c.get("adv_lon"))

    def hop_list(self, c):
        return self.decode_hops(c.get("out_path", ""), c.get("out_path_hash_mode"))

    def hop_name(self, h):
        return self.format_hop(h, include_hex=False)

    def analyze_scope(self, scope, now):
        """Analyze contact/routing health without performing radio I/O."""
        reps = [c for c in scope if c.get("type") in (2, 3)]
        issues = []          # (severity 0=high .. 2=low, text)

        # quiet repeaters (heard in the last 30 days, but not in 24 h)
        quiet = [c for c in reps if 86400 < now - self.last_heard(c) <= 30 * 86400]
        mine = [c for c in quiet if self.has_saved_password(c)]
        others = [c for c in quiet if not self.has_saved_password(c)]
        for c in sorted(mine, key=self.last_heard, reverse=True):
            issues.append((0, f"Your repeater {c['adv_name']} not heard for "
                              f"{self.ago(now - self.last_heard(c), suffix=False)} (down or out of range?)."))
        if others:
            others.sort(key=self.last_heard, reverse=True)
            names = ", ".join(f"{c['adv_name']} ({self.ago(now - self.last_heard(c), suffix=False)})"
                              for c in others)
            issues.append((1 if len(others) < 3 else 2,
                           f"{len(others)} repeater{'s' if len(others) != 1 else ''} not heard in over a day: "
                           f"{names}. Normal for distant ones only reached by occasional flood adverts."))

        # clocks
        for c in scope:
            if self.clock_wrong(c, now):
                issues.append((1, f"{c['adv_name']}'s clock is wrong (says "
                                  f"{time.strftime('%Y-%m-%d', time.localtime(c['last_advert']))}); "
                                  "its adverts may be ignored. Set it with 'time' or log in from the app."))

        # locations and clustering
        no_loc_mine = [c["adv_name"] for c in reps if not self.has_loc(c) and self.has_saved_password(c)]
        no_loc_other = [c["adv_name"] for c in reps if not self.has_loc(c) and not self.has_saved_password(c)]
        if no_loc_mine:
            issues.append((1, f"No location set on your repeater{'s' if len(no_loc_mine) != 1 else ''}: "
                              + ", ".join(no_loc_mine) + "."))
        if no_loc_other:
            issues.append((2, f"No location set on {len(no_loc_other)} other repeater{'s' if len(no_loc_other) != 1 else ''}: "
                              + ", ".join(no_loc_other) + "."))
        located = [c for c in reps if self.has_loc(c)]
        clusters, seen = [], set()
        for i, a in enumerate(located):
            if a["public_key"] in seen:
                continue
            group = [a]
            for b in located[i + 1:]:
                if b["public_key"] not in seen and self.distance_m(
                        a["adv_lat"], a["adv_lon"], b["adv_lat"], b["adv_lon"]) < 100:
                    group.append(b)
            if len(group) > 1:
                seen.update(g["public_key"] for g in group)
                clusters.append(group)
        for g in clusters:
            issues.append((1, f"{len(g)} repeaters within 330 ft of each other: "
                              + ", ".join(x["adv_name"] for x in g)
                              + ". They cover the same area but each repeats every flood; "
                                "consider moving all but one."))

        # routing
        first_hops, direct, flood, routed = {}, 0, 0, 0
        for c in scope:
            hops = self.hop_list(c)
            n = c.get("out_path_len", -1)
            if n is None or n < 0:
                flood += 1
            elif n == 0:
                direct += 1
            else:
                routed += 1
                first_hops[hops[0]] = first_hops.get(hops[0], 0) + 1
            if len(hops) != len(set(hops)):
                issues.append((0, f"Saved path to {c['adv_name']} loops ("
                                  + " → ".join(self.hop_name(h) for h in hops)
                                  + f"). Fix with /to {c['adv_name']} then /flood."))
            elif len(hops) >= 4:
                issues.append((2, f"Saved path to {c['adv_name']} is {len(hops)} hops; "
                                  "a /flood may find a shorter one."))
        if routed >= 3 and first_hops:
            h, n = max(first_hops.items(), key=lambda x: x[1])
            if n / routed >= 0.8:
                issues.append((1, f"{100 * n / routed:.0f}% of your saved routes go through "
                                  f"{self.hop_name(h)}: if it fails, you lose those routes. "
                                  "A second repeater you can reach directly would add redundancy."))

        return {
            "located": located,
            "first_hops": first_hops,
            "direct": direct,
            "flood": flood,
            "routed": routed,
            "issues": issues,
        }

    async def cmd_analyze(self, query=""):
        await self.mc.ensure_contacts(follow=True)
        now = time.time()
        allc = list(self.mc.contacts.values())
        scope = [c for c in allc if query.lower() in c["adv_name"].lower()] if query else allc
        H = lambda t: f"\n {BOLD}{t}{RESET}"

        # 1. this companion
        print(H(f"This companion ({(self.mc.self_info or {}).get('name', '?')})"))
        core = await self.mc.commands.get_stats_core()
        radio = await self.mc.commands.get_stats_radio()
        extra_issues = []
        if core.type == EventType.STATS_CORE and radio.type == EventType.STATS_RADIO:
            c_, r_ = core.payload, radio.payload
            up = max(1, c_.get("uptime_secs", 1))
            duty = 100 * r_.get("tx_air_secs", 0) / up
            print(f"   battery {bat_text(c_.get('battery_mv', 0))}   noise floor {r_.get('noise_floor')} dBm   "
                  f"last SNR {r_.get('last_snr')}   uptime {uptime_text(up)}")
            print(f"   airtime: sent {r_.get('tx_air_secs', 0)} s, received {r_.get('rx_air_secs', 0)} s "
                  f"({duty:.2f}% transmitting)   errors {c_.get('errors', 0)}")
            if r_.get("noise_floor", -120) > -95:
                extra_issues.append((1, f"High noise floor at the companion ({r_['noise_floor']} dBm): "
                                        "something nearby is interfering with reception."))
            if c_.get("errors", 0):
                extra_issues.append((2, f"The companion reports {c_['errors']} internal errors."))
        else:
            print(f"   {DIM}stats not available{RESET}")

        # 2. activity
        buckets = [("last hour", 3600), ("last 24 h", 86400), ("last 7 days", 7 * 86400),
                   ("last 30 days", 30 * 86400), ("older", float("inf"))]
        def bucket(c):
            age = now - self.last_heard(c)
            return next(name for name, lim in buckets if age <= lim)
        print(H(f"Nodes{' matching ' + repr(query) if query else ''}: {len(scope)}"))
        types = {}
        for c in scope:
            tname = CONTACT_TYPES.get(c.get("type"), "other")
            types[tname] = types.get(tname, 0) + 1
        print("   " + ",  ".join(f"{n} {t}{'s' if n != 1 else ''}" for t, n in sorted(types.items())))
        counts = {b: 0 for b, _ in buckets}
        for c in scope:
            counts[bucket(c)] += 1
        print("   heard: " + ",  ".join(f"{counts[b]} in {b}" if b != "older" else f"{counts[b]} older"
                                          for b, _ in buckets))

        report = self.analyze_scope(scope, now)
        issues = extra_issues + report["issues"]

        # 3. routing
        print(H("Routing"))
        print(f"   {report['direct']} direct,  {report['routed']} via a saved path,  "
              f"{report['flood']} flood (no saved path)")
        for h, n in sorted(report["first_hops"].items(), key=lambda x: -x[1]):
            share = 100 * n / max(1, report["routed"])
            print(f"   first hop {self.hop_name(h):<24} carries {n} route{'s' if n != 1 else ''} ({share:.0f}%)")

        # 4. nearest repeaters to you
        me = self.mc.self_info or {}
        if me.get("adv_lat") or me.get("adv_lon"):
            near = sorted(((self.distance_m(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"]), c)
                           for c in report["located"]), key=lambda x: x[0])[:5]
            if near:
                print(H("Nearest repeaters with a location"))
                for d, c in near:
                    dist = distance_text(d)
                    print(f"   {c['adv_name']:<28} {dist:>8}   heard {self.ago(now - self.last_heard(c))}")
        elif report["located"]:
            print(H("Nearest repeaters with a location"))
            print(f"   {DIM}set your companion's coordinates to measure distances to repeaters{RESET}")

        # 5. findings
        print(H(f"Findings ({len(issues)})"))
        if not issues:
            print(f"   {GREEN}nothing stands out{RESET}")
        marks = {0: f"{RED}!!{RESET}", 1: f"{YELLOW}! {RESET}", 2: f"{DIM}- {RESET}"}
        for sev, text in sorted(issues, key=lambda x: x[0]):
            print(f"   {marks[sev]} {text}")
        print(f"\n   {DIM}Passive report from data on the companion. /health checks your repeaters "
              f"over the air.{RESET}")
        self.log("STAT", "analyze", query or "all", f"{len(scope)} nodes, {len(issues)} findings")

    # ---------- repeaters: login, /bat, /health, /admin ----------
    def repeaters_matching(self, query):
        q = query.lower()
        exact = [c for c in self.mc.contacts.values()
                 if c.get("type") in (2, 3) and c["adv_name"].lower() == q]
        if exact:
            return exact
        return sorted((c for c in self.mc.contacts.values()
                       if c.get("type") in (2, 3) and q in c["adv_name"].lower()),
                      key=lambda c: c["adv_name"].lower())

    async def login(self, c, password=None, quiet=False, require_admin=False, force=False):
        """Log in to a repeater/room. Uses the given password, else the saved one, else
        tries a guest login with an empty password. Returns (ok, responded)."""
        name, key = c["adv_name"], c["public_key"]
        cached = self.sessions.get(key)
        if not force and password is None and cached is not None:
            if not require_admin or cached["admin"] or not self.has_saved_password(c):
                return True, True
        pw = password if password is not None else (self.get_saved_password(c) or "")
        if not quiet:
            info(f"logging in to {name}...")
        ev = await self.mc.commands.send_login_sync(c, pw, min_timeout=8)
        if ev is None or ev.type != EventType.LOGIN_SUCCESS:
            self.sessions.pop(key, None)
            if not quiet:
                why = "no answer" if ev is None else "login refused (wrong password?)"
                info(f"{RED}{name}: {why}")
            return False, ev is not None
        is_adm = bool(ev.payload.get("is_admin", False))
        self.sessions[key] = {"admin": is_adm, "ts": time.time()}
        if password is not None and self.set_saved_password(c, password):
            info(f"password for {name} saved")
        return True, True

    async def get_status(self, c):
        """A repeater's status as (status, None), or (None, why). Failures are logged too."""
        st, err = await self._get_status(c)
        if not st:
            self.log("STAT", "health", c["adv_name"], f"no answer: {err or 'no status reply'}")
        return st, err

    async def _get_status(self, c):
        key = c["public_key"]
        was_cached = key in self.sessions
        ok, responded = await self.login(c, quiet=True)
        if not ok:
            return None, ("login refused" if responded else "no answer to login")
        st = await self.mc.commands.req_status_sync(c, min_timeout=8)
        if st:
            return st, None
        if was_cached:
            self.sessions.pop(key, None)
            ok, responded = await self.login(c, quiet=True, force=True)
            if not ok:
                return None, ("login refused" if responded else "no answer to login")
            st = await self.mc.commands.req_status_sync(c, min_timeout=8)
            if st:
                return st, None
        return None, "no answer to status request"

    async def repeater_cli(self, c, line, timeout=ADMIN_REPLY_TIMEOUT):
        """Send one line to a repeater's command line (needs an admin login) and return its
        reply without the leading '> ', or None when it doesn't answer."""
        key = c["public_key"]
        fut = asyncio.get_running_loop().create_future()
        queue = self._cli_capture.setdefault(key, [])
        queue.append(fut)
        try:
            self.log("OUT", "admin", f"me -> {c['adv_name']}", line)
            ev = await self.mc.commands.send_cmd(c, line)
            if ev is None or ev.type == EventType.ERROR:
                return None
            reply = await asyncio.wait_for(fut, timeout)
            return reply.strip().removeprefix(">").strip()
        except asyncio.TimeoutError:
            return None
        finally:
            if fut in queue:
                queue.remove(fut)
            if not queue:
                self._cli_capture.pop(key, None)

    def gui_help(self, web):
        """Help for the web page (web) or the window version: [(heading, [(name, text), ...])]."""
        kept = ", ".join(self.kept_channels())
        me = (self.mc.self_info or {}).get("name", "this companion")
        both = lambda on_web, in_window: on_web if web else in_window
        chats = [("Open a chat", "Click it in the list on the left. " + both(
                     "A dot and bold text mean new messages.", "The number in brackets counts new messages.")),
                 ("Find someone", "Type part of the name in Search contacts. Without a search, the list shows only "
                                  "channels and people you have talked with."),
                 ("Send", "Type in the box at the bottom and press Enter or Send. The counter shows how much of the "
                          "longest possible message you have used; red means too long. The box grows as you type, "
                          "so you can see the whole message. Pasted line breaks are sent as spaces.")]
        if web:
            chats += [("Reply", "Click reply next to a message. It is sent as @[name] and your text, so people on "
                                "other apps see whom you answer. Cancel or Esc stops it."),
                      ("Threads / By time", "Threads puts answers under the message they belong to, newest activity at "
                                            "the bottom. The mesh doesn't record what a message answers, so it goes by the "
                                            "@[name]. By time is the plain list."),
                      ("Commands", "Commands that start with / work only in meshchat itself, not on this page.")]
        else:
            chats += [("Find text", "Ctrl+F searches the open chat."),
                      ("Activity", "The first line of the list: adverts, notices and the output of commands."),
                      ("Commands", "Nearly all of meshchat's commands also work here, typed in the message box. "
                                   "/help lists them; /help battery shows those about batteries.")]
        path = [("Reset path", "Forgets the saved route to the person or room whose chat is open, for when messages stop "
                               "arriving. Nothing is sent; your next message floods the mesh and finds a new route. It "
                               "resets only your side: they reset theirs in their own app.")]
        if web:
            path += [("route", "Next to a message: draws the repeaters it came through on the map. Repeaters that aren't in "
                               "your contacts are named from adverts heard earlier, so a full contact list doesn't "
                               "matter. One that shows only a code, such as 0ffb, hasn't been heard advertising yet."),
                     ("Map", "Latest route draws the newest message's path. All contacts shows everyone who shares a "
                             "position.")]
        repeaters = [
            ("Open", both("Click Repeaters at the top and choose one. Those with a saved password come first.",
                          "Click Repeaters at the top, or right-click a repeater in the list. You can type part of a name.")),
            ("Status", "Battery, uptime, noise and signal."),
            ("Neighbors", "Which repeaters it hears directly, and how well. Above 0 is good, below -10 is weak."),
            ("Telemetry", "Battery, temperature, position and other sensors."),
            ("Ping", "Whether it answers, how fast, and the route there and back."),
            ("Details", "What your companion knows about it. Nothing is sent."),
            ("Reset path", "Forgets your saved route to it."),
            ("Passwords", both("Control needs the repeater's admin password. This page uses only saved ones: type "
                               "/admin and the repeater's name in meshchat once to save it.",
                               "Control needs the repeater's admin password. It asks once and saves it. Log in... "
                               "replaces a saved password."))]
        control = [
            ("Send advert", "The repeater announces itself to the mesh."),
            ("Sync clock / Clock", "Sets its clock from this computer, or shows it."),
            ("Firmware", "Shows its version. A harmless way to test the password."),
            ("GPS, GPS on, GPS off", "Shows or switches its GPS. Off saves battery."),
            ("Reboot", "Restarts it. It doesn't answer this; check Status a minute later."),
            ("Settings", "Choose one, press Read to see it, type a new value and press Change."),
            ("Other command", "Any other repeater command, for example: get path.hash.mode"),
            ("Be careful", "Changes ask first. A wrong radio, tx or repeat setting can cut a repeater off, so that "
                           "only someone at the repeater can fix it."),
            ("No answer", "Try again: weak links often miss one. After a change, Read the setting before repeating it.")]
        altitude = [
            ("1. GPS on", "It needs a fix, which can take several minutes."),
            ("2. Ground height", "Once per repeater. Asks first, because it sends the position to the US Geological Survey."),
            ("3. Altitude", "Feet above sea level, and above the ground. One reading is often off by 30 to 50 ft."),
            ("4. GPS off", "Saves the battery. The saved ground height stays."),
            ("If it is always off", "/altitude correction <feet>, typed in meshchat, is added to every reading.")]
        out = [("Chats", chats), ("Paths" + (" and map" if web else ""), path), ("Repeaters: checks", repeaters),
               ("Repeaters: control", control), ("How high is a repeater?", altitude)]
        out.append(("Automatic replies in #test", [
            ("What it does", "When someone posts a test in #test, meshchat can pass on the route link that MeshKit Bot "
                             "makes for them. Now: " + (
                                 "off." if not self.settings.get("ack_place") or not self.settings.get("ack_link", True)
                                 else f"only routes through repeaters named {self.settings['ack_mine']}..."
                                 if self.settings.get("ack_mine") else "every link.")),
            ("/ack link mine", "Only links whose route goes through your own repeaters (names that start with TT; another "
                               "start: /ack link mine <name>). Typed in meshchat, like the next two."),
            ("/ack link on", "Every link MeshKit Bot makes."),
            ("/ack off", "No replies in #test.")]))
        if kept:
            out.append((f"Missed messages in {kept}", [
                ("missed 5", f"Anyone who posts this in the channel, or sends it to {me}, privately gets the last 5 "
                             f"messages (up to {self.MISSED_MOST})."),
                ("missed", "Only the ones they haven't been sent yet."),
                ("They need", f"{me} in their contacts, and can ask once every {self.MISSED_EVERY // 60} minutes. Messages "
                              "are collected only while meshchat runs.")]))
        return out

    # ---------- repeater panels (window version and web page) ----------
    PANEL_CHECKS = (("Status", "status"), ("Neighbors", "neighbors"), ("Telemetry", "telemetry"),
                    ("Ping", "ping"), ("Details", "details"), ("Altitude", "altitude"),
                    ("Ground height", "ground"), ("Reset path", "reset"))
    PANEL_LINES = (("Send advert", "advert"), ("Sync clock", "clock sync"), ("Clock", "clock"),
                   ("Firmware", "ver"), ("GPS", "gps"), ("GPS on", "gps on"), ("GPS off", "gps off"), ("Reboot", "reboot"))
    PANEL_SETTINGS = (("name", "its name on the mesh"), ("tx", "transmit power, dBm"),
                      ("radio", "MHz,kHz,SF,CR; then reboot"), ("repeat", "on or off"),
                      ("advert.interval", "minutes between nearby adverts, 0 = off"),
                      ("flood.advert.interval", "hours between mesh-wide adverts, 0 = off"),
                      ("flood.max", "most hops it passes on"), ("agc.reset.interval", "seconds, 0 = never"),
                      ("radio.rxgain", "on or off"), ("lat", "latitude"), ("lon", "longitude"),
                      ("owner.info", "public text about the owner"))
    PANEL_TIMEOUT = 15                                   # seconds to wait for an answer
    HARMLESS = re.compile(r"(ver|board|clock|clock sync|advert|neighbors|gps|get \S+)")

    def panel_nodes(self):
        """Repeaters and rooms for a panel: those with a saved password first."""
        return sorted((c for c in self.mc.contacts.values() if c.get("type") in (2, 3)),
                      key=lambda c: (not self.has_saved_password(c), c["adv_name"].lower()))

    def panel_question(self, c, line):
        """What to ask before sending this command, or None if it changes nothing that matters."""
        if self.HARMLESS.fullmatch(line):
            return None
        name = c["adv_name"]
        if line == "reboot":
            return f"Reboot {name}? It is off the mesh for a short while."
        risky = re.match(r"(set (radio|tx|repeat|freq)|tempradio|erase|start ota|poweroff|shutdown)\b", line)
        return f"Send '{line}' to {name}?" + (
            " A wrong value can cut it off, so that only someone at the repeater can fix it." if risky else "")

    def check_question(self, c, check):
        """What to ask before this check, or None."""
        if check == "ground":
            return (f"Look up the height of the ground under {c['adv_name']}? "
                    "This sends its position to the US Geological Survey.")
        return None

    def panel_needs_password(self, c):
        return not self.has_saved_password(c) and not self.sessions.get(c["public_key"], {}).get("admin")

    async def panel_run(self, c, out, check=None, line=None, password=None):
        """Run one check or one admin command on repeater c; out(text) gets what it prints."""
        token = PANEL.set(out)
        try:
            if not self.connected:
                info(f"{RED}the radio is disconnected")
            elif check is not None:
                await self.mc.ensure_contacts(follow=True)
                name = c["adv_name"]
                await {"status": lambda: self.cmd_health(name), "neighbors": lambda: self.cmd_neighbors(name),
                       "telemetry": lambda: self.telemetry(c), "ping": lambda: self.ping(c),
                       "details": lambda: self.show_contact(c), "altitude": lambda: self.altitude(c),
                       "ground": lambda: self.find_ground(c), "reset": lambda: self.reset_route(c)}[check]()
            else:
                await self.panel_line(c, line, password)
        except Exception as e:
            info(f"{RED}error: {type(e).__name__}: {e}")
        finally:
            PANEL.reset(token)

    async def panel_line(self, c, line, password=None):
        name, key = c["adv_name"], c["public_key"]
        if re.search(r"password|prv\.key", line, re.I):        # would end up in the chat log
            info(f"passwords and keys can't be read or changed here; use /admin {name}")
            return
        if len(line.encode()) > MAX_BYTES:
            info(f"{RED}the command is too long (max {MAX_BYTES} bytes); not sent")
            return
        for attempt in (1, 2):
            ok, responded = await self.login(c, password, quiet=True, require_admin=True)
            if not ok:
                info(f"{RED}{name}: " + ("login refused (wrong password?)" if responded else
                                         "no answer to login (out of range, or a wrong password)"))
                return
            if not self.sessions.get(key, {}).get("admin"):
                info(f"{RED}{name}: that password gives guest access only; not sent")
                return
            print(f"{DIM}{stamp()}{RESET} {BOLD}> {line}{RESET}")
            if line == "reboot":                          # it restarts instead of answering
                reply = await self.repeater_cli(c, line, timeout=3)
                self.sessions.pop(key, None)
                print(f"   {name}: {reply}" if reply else
                      f"   sent; a reboot isn't answered. Check Status in a minute.")
                return
            reply = await self.repeater_cli(c, line, timeout=self.PANEL_TIMEOUT)
            if reply is not None:
                for ln in (reply or "OK").splitlines():
                    print(f"   {ln}")
                return
            self.sessions.pop(key, None)                  # it may have forgotten the login
            if attempt == 1 and self.HARMLESS.fullmatch(line) and line != "advert":
                info(f"no answer; logging in again and repeating it")
                continue
            info(f"{YELLOW}no answer from {name}" + ("" if self.HARMLESS.fullmatch(line) and line != "advert" else
                 ": it may still have done it, so check before repeating"))
            return

    # ---------- altitude ----------
    async def cmd_altitude(self, arg):
        words = arg.split()
        if words[:1] == ["correction"]:
            if len(words) > 1:
                feet = self.feet(words[1])
                if feet is None:
                    info("usage: /altitude correction <feet>   e.g. /altitude correction 100")
                    return
                self.settings["altitude_correction"] = feet
                save_settings(self.settings)
            info(f"{self.settings.get('altitude_correction', 0):+g} ft is added to every GPS altitude")
            return
        feet, ground = None, False
        if len(words) > 2 and words[-2].lower() == "ground":
            feet, ground, words = self.feet(words[-1]), True, words[:-2]
            if feet is None:
                info("usage: /altitude <name> ground <feet>")
                return
        elif len(words) > 1 and words[-1].lower() == "ground":
            ground, words = True, words[:-1]
        targets = self.repeaters_matching(" ".join(words)) if words else []
        if len(targets) != 1:
            info("matches: " + ", ".join(c["adv_name"] for c in targets) if targets else
                 "usage: /altitude <repeater> [ground [<feet>]]")
            return
        c = targets[0]
        if not ground:
            await self.altitude(c)
        elif feet is not None:
            self.save_ground(c, feet, "typed in")
        elif await self._confirm(self.check_question(c, "ground") + " [y/N] "):
            await self.find_ground(c)

    @staticmethod
    def feet(text):
        try:
            v = float(text)
        except ValueError:
            return None
        return v if -2000 < v < 30000 else None          # (nan fails this too)

    def save_ground(self, c, feet, source):
        self.settings.setdefault("ground", {})[c["public_key"]] = {
            "ft": round(feet), "lat": c.get("adv_lat", 0), "lon": c.get("adv_lon", 0), "source": source}
        save_settings(self.settings)
        info(f"the ground at {c['adv_name']} is {feet:.0f} ft above sea level ({source}; saved)")

    async def find_ground(self, c):
        """Ask the US Geological Survey how high the ground is at c's position."""
        if not self.has_loc(c):
            info(f"{YELLOW}{c['adv_name']} doesn't share its position")
            return
        url = ("https://epqs.nationalmap.gov/v1/json?units=Feet&wkid=4326&includeDate=false"
               f"&x={c['adv_lon']:.6f}&y={c['adv_lat']:.6f}")
        try:
            feet = self.feet(json.loads(await asyncio.to_thread(self.fetch_ground, url))["value"])
        except (OSError, ValueError, KeyError, TypeError):
            feet = None
        if feet is None:
            info(f"{YELLOW}no ground height: the survey didn't answer, or doesn't cover that place. "
                 f"You can type it: /altitude {c['adv_name']} ground <feet>")
            return
        self.save_ground(c, feet, "US Geological Survey")

    @staticmethod
    def fetch_ground(url):
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": "meshchat"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read(10000)

    async def altitude(self, c):
        """A repeater's GPS altitude in feet, and its height above the ground if that is known."""
        name, key = c["adv_name"], c["public_key"]
        ok, responded = await self.login(c, quiet=True, require_admin=True)
        if not ok:
            info(f"{YELLOW}{name}: " + ("login refused" if responded else "no answer to login"))
            return
        info(f"asking {name} for its altitude...")
        items = await self.mc.commands.req_telemetry_sync(c, min_timeout=10)
        if items is None:
            info(f"{YELLOW}{name}: no answer (out of range or busy); try again")
            return
        raw = next((i["value"]["altitude"] for i in items if isinstance(i.get("value"), dict)
                    and i["value"].get("altitude")), None)
        if raw is None:
            if not self.sessions.get(key, {}).get("admin"):
                info(f"{YELLOW}{name} tells its altitude only to an admin: /admin {name} <password> once")
                return
            reply = await self.repeater_cli(c, "gps", timeout=self.PANEL_TIMEOUT)
            info(f"{YELLOW}{name} has no altitude to give; its GPS: {reply or 'no answer'}{RESET}. It needs the GPS "
                 "on (gps on) and a fix, which can take several minutes")
            return
        fix = self.settings.get("altitude_correction", 0)
        feet = raw / FEET + fix
        print(f"   {BOLD}{name}{RESET}: about {feet:.0f} ft above sea level (MSL)")
        print(f"   {DIM}GPS reading {raw / FEET:.0f} ft ({raw:g} m)"
              + (f", correction {fix:+g} ft" if fix else ", no correction set") + RESET)
        ground = self.settings.get("ground", {}).get(key)
        moved = ground and self.has_loc(c) and self.distance_m(
            ground["lat"], ground["lon"], c["adv_lat"], c["adv_lon"]) > 50
        if ground and not moved:
            up = feet - ground["ft"]
            print(f"   about {up:.0f} ft above the ground (AGL); ground {ground['ft']} ft, {ground['source']}")
            if up < 0:
                info(f"{YELLOW}that is underground, so the GPS reading needs a correction: /altitude correction")
        else:
            info("height above ground: " + ("it has moved, so look up the ground again" if moved else
                 "the ground's height isn't known yet") + f" (Ground height, or /altitude {name} ground)")
        print(f"   {DIM}one GPS reading is often off by 30 to 50 ft{RESET}")
        self.log("STAT", "altitude", name, f"GPS {raw:g} m, {feet:.0f} ft MSL with correction {fix:+g} ft")

    @staticmethod
    def gps_fix(reply):
        """Read the repeater's answer to 'gps' (e.g. "on, active, fix, 7 sats") as
        (state, text): state is "fix", "nofix", "off", "none" (no GPS) or "?"."""
        r = (reply or "").strip().lower()
        m = re.search(r"(\d+)\s*sat", r)
        sats = f"{m.group(1)} satellite{'s' if m.group(1) != '1' else ''}" if m else ""
        if r.startswith("off"):
            return "off", "off"
        if "no fix" in r:
            return "nofix", "no fix yet" + (f" ({sats} seen)" if sats else "")
        if "fix" in r:
            return "fix", "fix" + (f", {sats}" if sats else "")
        if "find" in r or "unknown" in r or "not" in r:
            return "none", "no GPS on this repeater"
        return "?", reply or "?"

    ADVERT_POLICY = {"none": "location not included in adverts",
                     "share": "adverts send the live GPS position",
                     "prefs": "adverts send the saved position"}

    async def cmd_repeater_gps(self, arg):
        words = arg.split()
        action = ""
        if len(words) > 2 and words[-2].lower() == "advert" and words[-1].lower() in self.ADVERT_POLICY:
            action, words = f"advert {words[-1].lower()}", words[:-2]
        elif len(words) > 1 and words[-1].lower() in ("on", "off", "wait", "setloc", "status"):
            action, words = words[-1].lower(), words[:-1]
        name = " ".join(words)
        if not name:
            info("usage: /gps <repeater> [on | off | wait | setloc | advert none|share|prefs]   "
                 "(this companion's GPS: /companion gps)")
            return
        targets = self.repeaters_matching(name)
        if len(targets) != 1:
            info("matches: " + ", ".join(c["adv_name"] for c in targets) if targets
                 else f"no repeater matching '{name}'")
            return
        c = targets[0]
        rn = c["adv_name"]
        ok, responded = await self.login(c, quiet=True, require_admin=True)
        if not ok:
            info(f"{RED}{rn}: " + ("login refused" if responded else "no answer to login"))
            return
        if not self.sessions.get(c["public_key"], {}).get("admin"):
            info(f"{RED}{rn}: needs an admin login{RESET}; use /admin {rn} <password> once to save it")
            return

        async def ask(line):
            reply = await self.repeater_cli(c, line)
            if reply is None:
                info(f"{RED}{rn} didn't answer '{line}'")
            return reply

        if action in ("on", "off") or action.startswith("advert "):
            reply = await ask(f"gps {action}")
            if reply is None:
                return
            print(f"   {rn}: {reply or 'OK'}")
            if action == "on":
                info("a first fix can take several minutes with a view of the sky; "
                     f"/gps {rn} wait checks until it has one")
            elif action.startswith("advert"):
                info(f"others see the change at its next advert (or send one now: /admin {rn}, "
                     "then advert)")
            return

        reply = await ask("gps")
        if reply is None:
            return
        state, text = self.gps_fix(reply)
        if action == "wait" and state == "nofix":
            info(f"waiting for {rn}'s GPS fix: checking every {GPS_WAIT_EVERY} s, "
                 f"for up to {GPS_WAIT_MAX // 60} min")
            print(f"   {DIM}{stamp()}{RESET} {rn}: {text}")
            deadline, last = time.monotonic() + GPS_WAIT_MAX, text
            while state == "nofix" and time.monotonic() < deadline:
                await asyncio.sleep(GPS_WAIT_EVERY)
                reply = await self.repeater_cli(c, "gps")
                if reply is None:
                    continue
                state, text = self.gps_fix(reply)
                if text != last:
                    print(f"   {DIM}{stamp()}{RESET} {rn}: {text}")
                    last = text
            if state == "nofix":
                info(f"{YELLOW}{rn} still has no fix after {GPS_WAIT_MAX // 60} min "
                     "(antenna inside a box or without a view of the sky?)")
        colour = GREEN if state == "fix" else YELLOW if state in ("nofix", "off") else RED
        print(f"   {BOLD}{rn}{RESET} GPS: {colour}{text}{RESET}")
        self.log("STAT", "gps", rn, reply.replace("\n", " | "))
        if state == "none":
            return
        if action == "setloc":
            if state != "fix":
                info(f"{YELLOW}not saved: the GPS has no fix yet" +
                     (f" (turn it on: /gps {rn} on)" if state == "off" else f" (/gps {rn} wait)"))
                return
            r = await ask("gps setloc")
            if r is None:
                return
            print(f"   {rn}: {r or 'OK'}")

        lat, lon = await ask("get lat"), await ask("get lon")
        try:
            la, lo = float(lat), float(lon)
            pos = f"{la:.6f}, {lo:.6f}" if (la or lo) else "not set"
        except (TypeError, ValueError):
            pos = f"{lat}, {lon}"
        print(f"   saved position: {pos}")
        pol = await ask("gps advert")
        if pol is not None:
            key = next((k for k in self.ADVERT_POLICY if k in pol.lower()), None)
            print(f"   adverts: {pol}" + (f" ({self.ADVERT_POLICY[key]})" if key else ""))
            if key == "none" and pos != "not set":
                info(f"to show this position on the mesh: /gps {rn} advert prefs")
        if state == "fix" and action != "setloc":
            info(f"/gps {rn} setloc saves the GPS position; then GPS off saves solar power "
                 "(with advert prefs the saved position is still sent)")
        elif state == "nofix" and action != "wait":
            info(f"a fix can take several minutes; /gps {rn} wait checks until it has one")

    async def cmd_bat(self, query):
        targets = self.repeaters_matching(query)
        if not targets:
            info(f"no repeater matching '{query}'")
            return
        for c in targets:
            st, err = await self.get_status(c)
            if st:
                print(f"   {c['adv_name']:<28} {bat_text(st['bat'])}")
                self.log("STAT", "bat", c["adv_name"], f"{st['bat']} mV")
            else:
                print(f"   {c['adv_name']:<28} {RED}{err}{RESET}")

    def is_local(self, c):
        """Part of this mesh rather than the wider region: a saved password, or within
        LOCAL_RADIUS_MI of this companion, or (no position to tell) a known route to it."""
        if self.has_saved_password(c):
            return True
        me = self.mc.self_info or {}
        if self.has_loc(c) and (me.get("adv_lat") or me.get("adv_lon")):
            return self.distance_m(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"]) \
                < LOCAL_RADIUS_MI * METERS_PER_MILE
        return c.get("out_path_len", -1) >= 0

    def health_targets(self, quiet=False, everyone=False):
        """The repeaters and rooms of this mesh (everyone: the wider region's too) heard in
        the last week (a status check needs no password)."""
        now = time.time()
        nodes = [c for c in self.mc.contacts.values() if c.get("type") in (2, 3)]
        far = 0
        if not everyone:
            mine = [c for c in nodes if self.is_local(c)]
            far, nodes = len(nodes) - len(mine), mine
        targets = [c for c in nodes if now - self.last_heard(c) < 7 * 86400 or self.has_saved_password(c)]
        targets.sort(key=lambda c: c["adv_name"].lower())
        old = len(nodes) - len(targets)
        if old and not quiet:
            info(f"{DIM}skipping {old} repeater{'s' if old != 1 else ''}/room{'s' if old != 1 else ''} "
                 f"not heard for a week (check one with /health <name>){RESET}")
        if far and not quiet:
            info(f"{DIM}skipping {far} repeater{'s' if far != 1 else ''}/room{'s' if far != 1 else ''} "
                 f"of the wider region (/health all checks them too){RESET}")
        return targets

    def pick_room(self, arg, usage):
        """The room server to post to: the one named, or TTRoom, or the only room."""
        rooms = [c for c in self.mc.contacts.values() if c.get("type") == 3]
        if arg:
            rooms = [c for c in self.repeaters_matching(arg) if c.get("type") == 3]
        elif len(rooms) > 1:
            rooms = [c for c in rooms if c["adv_name"].lower() == "ttroom"] or rooms
        if len(rooms) != 1:
            info(f"usage: {usage}   (which room? " +
                 (", ".join(c["adv_name"] for c in rooms) if rooms else "no room server in contacts") + ")")
            return None
        return rooms[0]

    def report_recipients(self):
        """The contacts set with /report to."""
        return [self.mc.contacts[k] for k in self.settings.get("report_to", []) if k in self.mc.contacts]

    def pick_recipients(self, arg, usage):
        """Who gets a post: the room named, else everyone set with /report to, else a room."""
        if not arg and self.settings.get("report_to"):
            found = self.report_recipients()
            if not found:
                info("nobody set with /report to is in contacts now; nothing sent")
            return found
        room = self.pick_room(arg, usage)
        return [room] if room else []

    def cmd_report_to(self, arg):
        """/report to [name | off]"""
        keys = list(self.settings.get("report_to", []))
        if arg.lower() == "off":
            keys = []
        elif arg:
            c = self.find_contact(arg)
            if not c:
                return
            if c.get("type") not in (1, 3):
                info(f"{c['adv_name']} is a {CONTACT_TYPES.get(c.get('type'), 'node')}; it can't read "
                     "messages (choose a person or a room)")
                return
            if c["public_key"] not in keys:
                keys.append(c["public_key"])
        if arg:
            self.settings["report_to"] = keys
            save_settings(self.settings)
        who = ", ".join(self.contact_name(k) for k in keys)
        info(f"/report and /trend post go to: {who or 'a room server (TTRoom if there are several)'}")

    @staticmethod
    def pack_posts(head, entries):
        """Join entries after head into as few posts as fit the radio limit."""
        posts, cur = [], head
        for i, e in enumerate(entries):
            piece = e + ("." if i == len(entries) - 1 else ", ")
            if len((cur + piece).encode()) > MAX_BYTES and cur.strip():
                posts.append(cur.rstrip(", "))
                cur = "(cont.) "
            cur += piece
        posts.append(cur.rstrip(", "))
        return [fit(p) for p in posts]

    async def post_to(self, recipients, posts, what):
        """Show the posts, ask, then send them (logging in to a room first). Nothing is sent
        without a 'y'."""
        names = " and ".join(c["adv_name"] for c in recipients)
        print(f"   {BOLD}{what} for {names}{RESET}:")
        for p in posts:
            print(f"   {CYAN}{p}{RESET}")
        if not await self._confirm(f"Send this to {names}"
                                   f"{f' as {len(posts)} messages' if len(posts) > 1 else ''}? (y/N) "):
            info("not sent")
            return
        for c in recipients:
            if c.get("type") == 3:
                ok, responded = await self.login(c, quiet=True)
                if not ok:
                    info(f"{RED}couldn't log in to {c['adv_name']}: " +
                         ("login refused" if responded else "no answer"))
                    continue
            for p in posts:
                await self.send_dm(c, p)

    async def check_mesh(self, targets):
        """Check each target and keep the result for report_posts() and the bot's "report".
        False, keeping nothing, if the link to the companion dropped meanwhile: silence then
        says nothing about the repeaters."""
        entries, answered, link = [], 0, self.link_state()
        for c in targets:
            try:
                st, err = await self.get_status(c)
            except Exception:
                st = None
            if not link[0] or self.link_state() != link:
                return False
            name = c["adv_name"]
            if not st:
                entries.append(f"{name} NO ANSWER")
                continue
            answered += 1
            pct = battery_pct(st["bat"])
            flags = []
            if pct < 20:
                flags.append("LOW BATTERY")
            if st["uptime"] < 3600:
                flags.append("restarted")
            if st["noise_floor"] > -95:
                flags.append("noisy")
            entries.append(f"{name} {pct}%" + (" " + " ".join(flags) if flags else ""))
            self.log("STAT", "health", name,
                     f"bat {st['bat']} mV, up {st['uptime']} s, noise {st['noise_floor']}, "
                     f"snr {st['last_snr']}, queue {st['tx_queue_len']}")
        self.last_report = (time.time(), entries, answered)
        return True

    def report_posts(self, head):
        """The last check_mesh() result as short messages."""
        when, entries, answered = self.last_report
        ok = "all answered" if answered == len(entries) else f"{answered} of {len(entries)} answered"
        return self.pack_posts(f"{head}{time.strftime('%b %d %H:%M', time.localtime(when))}, {ok}: ", entries)

    BOT_REPORT_FRESH = 30 * 60       # seconds a report is reused instead of checking again

    async def bot_report(self, sender):
        """Answer "report": battery of every repeater and room, checked at most every 30 min."""
        key = sender["public_key"]
        if key in self.report_pending:                   # already preparing theirs
            return
        self.report_pending.add(key)
        asked = time.time()

        def usable():                    # recent, or the check that was running when they asked
            if not self.last_report:
                return False
            when, _, answered = self.last_report
            return when >= asked or (answered > 0 and asked - when < self.BOT_REPORT_FRESH)

        try:
            if not usable():
                targets = self.health_targets(quiet=True)
                if not targets:
                    await self.send_dm(sender, "[bot] report: no repeaters to check")
                    return
                await self.send_dm(sender, f"[bot] report: checking {len(targets)} nodes, "
                                           "this can take a few minutes")
                async with self.report_lock:             # two people asking share one check
                    if not usable() and not await self.check_mesh(targets):
                        await self.send_dm(sender, "[bot] report: my radio link dropped during the check; "
                                                   "please ask again in a few minutes")
                        return
            for post in self.report_posts("[bot] "):
                await self.send_dm(sender, post)
        finally:
            self.report_pending.discard(key)

    async def cmd_report(self, arg):
        """Check every repeater and room, then send a short mesh health report."""
        words = arg.split(maxsplit=1)
        if words and words[0].lower() == "to":
            self.cmd_report_to(words[1].strip() if len(words) > 1 else "")
            return
        recipients = self.pick_recipients(arg, "/report [room]")
        if not recipients:
            return
        targets = self.health_targets()
        if not targets:
            info("no repeaters or rooms to check")
            return
        info(f"checking {len(targets)} repeaters and rooms for the report...")
        try:
            if not await self.check_mesh(targets):
                info(f"{YELLOW}lost the link to the companion during the check; nothing posted")
                return
        except (asyncio.CancelledError, KeyboardInterrupt):
            info("report cancelled; nothing posted")
            return
        posts = self.report_posts("Mesh health ")
        await self.post_to(recipients, posts, "report (battery % per node)")

    # ---------- battery trend from the log ----------
    COMPANION_BAT_EVERY = 15 * 60                        # seconds between logged companion readings

    def companion_name(self):
        return (self.mc.self_info or {}).get("name") or "this companion"

    async def companion_battery(self, samples=5):
        """This companion's battery in mV (logged so /trend can use it), or None. The
        firmware takes one ADC sample per request, which jumps ~30 mV with load and noise,
        so this takes the median of a few."""
        vals = []
        for i in range(samples):
            try:
                ev = await self.mc.commands.get_bat()
            except Exception:
                break
            mv = (ev.payload or {}).get("level") if ev.type != EventType.ERROR else None
            if mv:
                vals.append(mv)
            if i < samples - 1:
                await asyncio.sleep(0.3)
        if not vals:
            return None
        mv = sorted(vals)[len(vals) // 2]
        self.log("STAT", "bat", self.companion_name(), f"{mv} mV")
        return mv

    async def log_radio_stats(self):
        """Log this companion's noise floor and packet counters (local queries)."""
        for label, query in (("noise", "get_stats_radio"), ("counters", "get_stats_packets")):
            try:
                ev = await getattr(self.mc.commands, query)()
                if ev.type == EventType.ERROR:
                    continue
                values = ", ".join(f"{k} {v}" for k, v in ev.payload.items())
            except Exception:
                continue
            self.log("STAT", label, self.companion_name(), values)

    async def companion_battery_logger(self):
        """Log the companion's battery every 15 minutes while connected (a local query,
        no mesh traffic), so /trend has readings for it."""
        while True:
            if self.connected:
                await self.companion_battery()
                await self.log_radio_stats()
            await asyncio.sleep(self.COMPANION_BAT_EVERY)

    def node_location(self, name):
        """(lat, lon) of a node for sunrise/sunset: its own advertised position, else this
        companion's (the mesh is local), else (None, None)."""
        me = self.mc.self_info or {}
        spots = [c for c in self.mc.contacts.values() if c.get("adv_name") == name]
        if name == me.get("name"):
            spots = [me]
        for c in spots + [me]:
            lat, lon = c.get("adv_lat") or 0, c.get("adv_lon") or 0
            if lat or lon:
                return lat, lon
        return None, None

    @staticmethod
    def companion_trend(readings):
        """Charge and drain rates (%/h) of a companion from (time, mV) readings, and
        whether it is charging or draining now."""
        if len(readings) < 2:
            return None
        pts = []                                         # thin to one reading per 10 minutes
        start = None                                     # first reading of the current bucket
        for t, mv in readings:
            if pts and t - start < 10 * 60:
                pts[-1] = (t, mv)
            else:
                pts.append((t, mv))
                start = t
        sums = {"charge": [0.0, 0.0], "drain": [0.0, 0.0]}
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            hrs = (t1 - t0) / 3600
            if hrs > 3:                                  # gap (meshchat wasn't running): unknown
                continue
            d = battery_pct(v1) - battery_pct(v0)
            if d > 0:
                sums["charge"][0] += d
                sums["charge"][1] += hrs
            elif d < 0 or battery_pct(v1) < 100:         # flat at 100% is a full charger, not drain
                sums["drain"][0] += d
                sums["drain"][1] += hrs
        rate = {k: (d / h if h >= 0.5 else None) for k, (d, h) in sums.items()}
        t_now, v_now = pts[-1]
        now = None                                       # slope over the last ~hour of readings
        recent = [(t, battery_pct(v)) for t, v in readings if t_now - t <= 75 * 60]
        if len(recent) >= 3 and t_now - recent[0][0] >= 20 * 60:
            mt = sum(t for t, _ in recent) / len(recent)     # least squares, so one noisy
            mp = sum(p for _, p in recent) / len(recent)     # reading can't fake a trend
            den = sum((t - mt) ** 2 for t, _ in recent)
            if den:
                now = sum((t - mt) * (p - mp) for t, p in recent) / den * 3600
        return {"companion": True, "now_mv": v_now, "now_pct": battery_pct(v_now), "now_t": t_now,
                "since": pts[0][0], "n": len(readings), "charge": rate["charge"],
                "drain": rate["drain"], "now_rate": now,
                "low": min(v for _, v in pts), "high": max(v for _, v in pts)}

    @staticmethod
    def companion_trend_text(name, tr, short=False):
        pct, r = tr["now_pct"], tr["now_rate"]
        if r is None:
            state = ""
        elif pct >= 100 and r >= -0.5:
            state = "full"
        elif r > 0.5:
            state = f"charging {r:+.0f}%/h (~{(100 - pct) / r:.1f} h to full at this rate)"
        elif r < -0.5:
            state = f"draining {r:+.1f}%/h (~{pct / -r:.0f} h left)"
        else:
            state = "holding steady"
        if short:
            return f"{name} {pct}%" + (f" {state.split(' (')[0]}" if state else "")
        old = time.time() - tr["now_t"] > 3600
        when = f", as of {time.strftime('%b %d %H:%M', time.localtime(tr['now_t']))}" if old else ""
        parts = [f"{name} battery {pct}% ({tr['now_mv'] / 1000:.2f} V{when})"]
        if state:
            parts.append(state + (" (while it was last checked)" if old else ""))
        solar = tr.get("solar")                          # day/night/net, as for solar repeaters
        if solar and (solar["day"] is not None or solar["night"] is not None or solar["net"] is not None):
            parts += [p for p in Chat.trend_parts(name, solar)[1:] if not p.startswith("need ")]
        else:
            if tr["charge"] is not None:
                parts.append(f"charges {tr['charge']:+.0f}%/h")
            if tr["drain"] is not None:
                parts.append(f"drains {tr['drain']:+.1f}%/h")
        if len(parts) == 1:
            parts.append("need 3+ readings over 20+ minutes (logged every 15 min while meshchat runs)")
        return ", ".join(parts)

    LOG_VOLT = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\s+STAT\s+(health|bat|telemetry)\s+(.+?): (.*)$")

    def battery_readings(self):
        """{node name: [(time, mV), ...]} from the battery checks saved in the chat log."""
        path = self.log_file or DEFAULT_LOG_FILE
        out = {}
        try:
            with open_log(path) as f:
                for line in f:
                    mt = self.LOG_VOLT.match(line.rstrip("\n"))
                    if not mt:
                        continue
                    when, kind, name, rest = mt.groups()
                    if kind == "health":
                        mv = re.search(r"bat (\d+) mV", rest)
                        mv = int(mv.group(1)) if mv else None
                    elif kind == "bat":
                        mv = re.match(r"(\d+) mV", rest)
                        mv = int(mv.group(1)) if mv else None
                    else:
                        mv = re.search(r"voltage ([\d.]+) V", rest)
                        mv = round(float(mv.group(1)) * 1000) if mv else None
                    if mv and 2500 < mv < 4500:
                        t = time.mktime(time.strptime(when, "%Y-%m-%d %H:%M:%S"))
                        out.setdefault(name, []).append((t, mv))
        except OSError:
            pass
        for v in out.values():
            v.sort()
        return out

    @staticmethod
    def battery_trend(readings, lat=None, lon=None):
        """Night drain, day charge (%/h) and net change (%/day) from (time, mV) readings of
        a solar node. While the sun charges it the battery reads high, so night drain uses
        only readings in the dark, day charge only readings in sunlight, and the level
        "at rest" is the last reading taken in the dark."""
        if len(readings) < 2:
            return None
        pts = []                                         # thin to one reading per 45 minutes
        start = None                                     # first reading of the current bucket
        for t, mv in readings:
            if pts and t - start < 45 * 60:
                pts[-1] = (t, mv)
            else:
                pts.append((t, mv))
                start = t
        dark = lambda t: is_dark(t, lat, lon)
        sums = {"day": [0.0, 0.0], "night": [0.0, 0.0]}
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            hrs = (t1 - t0) / 3600
            d0 = dark(t0)
            if hrs > 16 or any(dark(t0 + k * 1800) != d0 for k in range(1, int(hrs * 2) + 1)) \
                    or dark(t1) != d0:
                continue                                 # spans dusk or dawn: charge push comes or goes
            k = "night" if d0 else "day"
            sums[k][0] += battery_pct(v1) - battery_pct(v0)
            sums[k][1] += hrs
        rate = {k: (d / h if h >= 1 else None) for k, (d, h) in sums.items()}
        t_now, v_now = pts[-1]
        rests = [(t, v) for t, v in pts if dark(t)]
        rest = rests[-1] if rests and t_now - rests[-1][0] <= 2 * 86400 else None

        def net_from(series):                            # a whole number of days apart (or 2.5+)
            t_end, v_end = series[-1]
            for t, v in series:
                days = (t_end - t) / 86400
                if days >= 0.9 and (abs(days - round(days)) * 24 <= 3 or days >= 2.5):
                    return (battery_pct(v_end) - battery_pct(v)) / days   # earliest: longest span
            return None
        net = (net_from(rests) if rests else None)       # dark to dark: no charge push either end
        if net is None:
            net = net_from(pts)
        return {"now_mv": v_now, "now_pct": battery_pct(v_now), "now_t": t_now, "since": pts[0][0],
                "n": len(readings), "sunlit": not dark(t_now),
                "rest_mv": rest[1] if rest else None, "rest_pct": battery_pct(rest[1]) if rest else None,
                "rest_t": rest[0] if rest else None,
                "day": rate["day"], "night": rate["night"], "net": net,
                "low": min(v for _, v in pts), "high": max(v for _, v in pts)}

    @staticmethod
    def trend_text(name, tr, short=False):
        if tr.get("companion"):
            return Chat.companion_trend_text(name, tr, short)
        sun_rest = tr.get("sunlit") and tr.get("rest_pct") is not None
        if short:
            net = f" {tr['net']:+.0f}%/day" if tr["net"] is not None else ""
            rest = f" ({tr['rest_pct']}% at rest)" if sun_rest else ""
            return f"{name} {tr['now_pct']}%{rest}{net}"
        return ", ".join(Chat.trend_parts(name, tr))

    @staticmethod
    def trend_parts(name, tr):
        old = time.time() - tr["now_t"] > 6 * 3600
        when = f" as of {time.strftime('%b %d %H:%M', time.localtime(tr['now_t']))}" if old else ""
        sun = " in sun" if tr.get("sunlit") else ""
        parts = [f"{name} battery {tr['now_pct']}% ({tr['now_mv'] / 1000:.2f} V{sun}{when})"]
        level = tr["now_pct"]
        if tr.get("sunlit") and tr.get("rest_pct") is not None:
            level = tr["rest_pct"]
            parts.append(f"{tr['rest_pct']}% at rest ({tr['rest_mv'] / 1000:.2f} V "
                         f"{time.strftime('%b %d %H:%M', time.localtime(tr['rest_t']))})")
        if tr["night"] is not None:
            parts.append(f"nights {tr['night']:+.1f}%/h")
        if tr["day"] is not None:
            parts.append(f"days {tr['day']:+.1f}%/h")
        if tr["net"] is not None:
            net = f"net {tr['net']:+.0f}%/day"
            if tr["net"] < -0.5:
                net += f" (~{level / -tr['net']:.0f} days left)"
            elif level >= 97:
                net = "full, keeping up"
            elif tr["net"] > 0.5:
                net += " (gaining)"
            else:
                net += " (holding steady)"
            parts.append(net)
        else:
            parts.append("need readings a day apart for the daily trend")
        return parts

    # ---------- map ----------
    MAP_FILE = os.path.join(os.path.dirname(os.path.realpath(__file__)), "meshmap.html") \
        if not FROZEN else os.path.expanduser("~/.local/share/meshchat/meshmap.html")
    MAP_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Mesh map</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
 html,body,#map{height:100%;margin:0;font:14px system-ui,sans-serif}
 .box{position:absolute;z-index:1000;background:#fff;padding:8px 10px;border-radius:6px;
      box-shadow:0 1px 4px rgba(0,0,0,.3);line-height:1.5}
 #legend{bottom:20px;left:10px} #title{top:10px;left:50px;font-weight:600}
 .dot{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;vertical-align:-1px;border:2px solid #fff;box-shadow:0 0 0 1px #555}
 .line{display:inline-block;width:18px;height:3px;margin-right:6px;vertical-align:3px}
 .pop b{font-size:15px} .pop .k{color:#666;display:inline-block;width:78px}
 #route{top:60px;right:10px;bottom:20px;width:270px;overflow:auto;display:none} #route ol{margin:0;padding-left:24px}
 #route li{margin:6px 0} #route small{display:block;color:#666}
 @media(max-width:850px){.routed #map{height:62%} #route{top:auto;left:0;right:0;bottom:0;width:auto;height:38%;border-radius:0} .routed #legend{display:none}}
 .missing{color:#666;font-size:12px;max-width:260px}
</style></head><body><div id="map"></div>
<div id="title" class="box"></div><div id="legend" class="box"></div>
<div id="route" class="box"></div>
<script>
const D = __DATA__;
const COL = {self:"#7c3aed", repeater:"#2563eb", room:"#ea580c", companion:"#16a34a", sensor:"#64748b"};
const snrCol = s => s >= 5 ? "#16a34a" : s > 0 ? "#ca8a04" : "#dc2626";
if (D.route) document.body.className = "routed";
const map = L.map("map");
// tile.openstreetmap.org and CARTO refuse pages opened from a file (Firefox); these allow it.
// Default: OpenStreetMap France's server, current OpenStreetMap data (Esri's streets are older)
const esri = (svc, label) => L.tileLayer(
  `https://server.arcgisonline.com/ArcGIS/rest/services/${svc}/MapServer/tile/{z}/{y}/{x}`,
  {maxZoom: 19, attribution: label});
const osm = L.tileLayer("https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
  {maxZoom: 19, subdomains: "abc",
   attribution: "&copy; OpenStreetMap contributors, tiles: OSM France / Humanitarian OSM Team"}).addTo(map);
const streets = esri("World_Street_Map", "Tiles &copy; Esri, HERE, Garmin, OpenStreetMap contributors");
const satellite = esri("World_Imagery", "Imagery &copy; Esri, Maxar, Earthstar Geographics");
const topo = L.tileLayer("https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
  {maxZoom: 17, subdomains: "abc",
   attribution: "&copy; OpenStreetMap contributors, SRTM | style &copy; OpenTopoMap (CC-BY-SA)"});
L.control.layers({"OpenStreetMap (newest streets)": osm, "Satellite": satellite,
                  "Terrain (hills)": topo, "Esri streets": streets}, null,
                 {position: "topright"}).addTo(map);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text; return e; };   // textContent: names come off the radio
const ago = t => { if (!t) return "never"; const s = Date.now() / 1000 - t;
  return s < 120 ? "just now" : s < 7200 ? Math.round(s / 60) + " min ago" :
         s < 172800 ? Math.round(s / 3600) + " h ago" : Math.round(s / 86400) + " days ago"; };
// set the view before adding layers: Leaflet's renderer has no bounds until the map has a view
// open on the neighborhood (within 15 km of this companion) when it has company there;
// zoom out for the rest
const me = D.nodes.find(n => n.kind === "self");
const near = me && !D.route ? D.nodes.filter(n => map.distance([me.lat, me.lon], [n.lat, n.lon]) < 15000) : [];
const shown = near.length > 1 && near.length < D.nodes.length ? near : D.nodes;
const pts = shown.map(n => [n.lat, n.lon]).concat(D.walk.map(w => [w.lat, w.lon]));
if (pts.length) map.fitBounds(pts, {padding: [60, 60], maxZoom: 18}); else map.setView([0, 0], 2);
if (shown !== D.nodes) {
  const all = L.latLngBounds(D.nodes.map(n => [n.lat, n.lon]));
  const btn = L.control({position: "topleft"});
  btn.onAdd = () => { const b = el("button", "box", "show all");
    b.style.position = "static"; b.style.cursor = "pointer"; b.style.border = "0"; b.style.font = "inherit";
    b.onclick = () => map.fitBounds(all, {padding: [60, 60]}); return b; };
  btn.addTo(map);
}
const byKey = {}, groupOf = {};
const kindGroup = k => groupOf[k] || (groupOf[k] = L.layerGroup().addTo(map));
for (const n of D.nodes) {
  byKey[n.key] = n;
  const m = L.circleMarker([n.lat, n.lon], {radius: n.kind === "self" ? 9 : 8, color: "#fff", weight: 2,
             fillColor: COL[n.kind] || "#64748b", fillOpacity: 1}).addTo(kindGroup(n.kind));
  const p = el("div", "pop"); p.append(el("b", "", n.name), el("br"));
  const row = (k, v) => { if (v === null || v === undefined || v === "") return;
    p.append(el("span", "k", k), document.createTextNode(v), el("br")); };
  row("type", n.kind === "self" ? "this companion" : n.kind);
  if (n.kind !== "self") row("last heard", ago(n.heard));
  row("battery", n.bat); row("distance", n.dist); row("route", n.route);
  m.bindPopup(p); n.marker = m;
}
// labels: nodes that sit close together on screen share one label, one name per line;
// regrouped on every zoom
function relabel() {
  for (const n of D.nodes) n.marker.unbindTooltip();
  const px = n => map.latLngToContainerPoint([n.lat, n.lon]);
  const groups = [];
  const view = map.getBounds().pad(0.1);        // label what's on screen, not the whole region
  for (const n of D.nodes.filter(n => map.hasLayer(kindGroup(n.kind)) && view.contains([n.lat, n.lon]))) {
    const p = px(n);
    const g = groups.find(g => g.some(o => { const q = px(o); return Math.abs(q.y - p.y) < 22 && Math.abs(q.x - p.x) < 140; }));
    g ? g.push(n) : groups.push([n]);
  }
  for (const g of groups) {
    const t = el("div"); g.forEach((n, i) => { if (i) t.append(el("br")); t.append(document.createTextNode(n.name)); });
    g[0].marker.bindTooltip(t, {permanent: groups.length <= 15, direction: "right", offset: [8, 0]});
    g.slice(1).forEach(n => n.marker.bindTooltip(el("span", "", n.name)));
  }
}
map.on("zoomend moveend", relabel);
for (const l of D.links) {
  const a = byKey[l.a], b = byKey[l.b]; if (!a || !b) continue;
  L.polyline([[a.lat, a.lon], [b.lat, b.lon]], {color: snrCol(l.snr), weight: 3, opacity: .8,
    dashArray: l.old ? "6 6" : null}).bindTooltip(el("span", "", `${a.name} hears ${b.name}: SNR ${l.snr.toFixed(1)}`
    + (l.old ? " (old)" : ""))).addTo(map);
}
for (const w of D.walk) {
  L.circleMarker([w.lat, w.lon], {radius: 5, color: "#000", weight: 1, fillColor: w.snr === null ? "#999" :
    snrCol(w.snr), fillOpacity: .9}).bindTooltip(el("span", "", `walk test ${w.time}: SNR ${w.snr ?? "?"}, ${w.hops}`)).addTo(map);
}
if (D.route) {
  // solid: both ends placed for sure and next to each other; dashed: a guess, or a hop not shown
  let last = -1;
  D.route.forEach((s, i) => {
    if (!s.pos) return;
    if (last >= 0) {
      const sure = last === i - 1 && s.sure && D.route[last].sure;
      L.polyline([D.route[last].pos, s.pos], {color: "#f59e0b", weight: 4, opacity: .9, dashArray: sure ? null : "6 8"}).addTo(map);
    }
    last = i;
  });
  const box = document.getElementById("route"), ol = el("ol"); ol.start = 0; box.style.display = "block";
  for (const s of D.route) { const li = el("li", "", s.name); li.append(el("small", "", s.note));
    if (s.pos) { li.style.cursor = "pointer"; li.onclick = () => map.setView(s.pos, 13); } ol.append(li); }
  box.append(ol, el("small", "missing", "dashed line: a guess, or repeaters in between that can't be placed"));
}
relabel();
document.getElementById("title").textContent = D.title;
const lg = document.getElementById("legend");
for (const [k, label] of [["self", "this companion"], ["repeater", "repeaters"], ["room", "room servers"],
                          ["companion", "companions"], ["sensor", "sensors"]]) {
  const count = D.nodes.filter(n => n.kind === k).length;
  if (!count) continue;
  const d = el("label"); d.style.display = "block"; d.style.cursor = "pointer";
  const cb = el("input"); cb.type = "checkbox"; cb.checked = true; cb.style.margin = "0 6px 0 0";
  cb.onchange = () => { cb.checked ? map.addLayer(kindGroup(k)) : map.removeLayer(kindGroup(k)); relabel(); };
  const s = el("span", "dot"); s.style.background = COL[k];
  d.append(cb, s, k === "self" ? label : `${label} (${count})`); lg.append(d);
}
if (D.links.length) for (const [c, label] of [["#16a34a", "link SNR 5+ (good)"], ["#ca8a04", "link SNR 0-5"],
                                               ["#dc2626", "link SNR below 0"]]) {
  const d = el("div"); const s = el("span", "line"); s.style.background = c; d.append(s, label); lg.append(d);
}
if (D.walk.length) lg.append(el("div", "", "small dots: walk tests (colour = SNR)"));
if (D.missing.length) lg.append(el("div", "missing", "no position: " + D.missing.join(", ")));
</script></body></html>
"""

    async def cmd_map(self, arg, show=True):
        """/map [repeaters]: every contact with a position (repeaters: only repeaters and
        rooms) on a map in the browser, like the app's map."""
        await self.mc.ensure_contacts(follow=True)
        word, _, who = arg.strip().partition(" ")
        if word.lower() == "route":
            await self.map_route(who.strip(), show)
            return
        if word.lower() == "web":
            self.cmd_map_web(who.strip().lower())
            return
        show_all = arg.strip().lower() not in ("repeaters", "repeater", "rooms", "infra")
        kinds = {1: "companion", 2: "repeater", 3: "room", 4: "sensor"}
        me = self.mc.self_info or {}
        has_me = bool(me.get("adv_lat") or me.get("adv_lon"))
        bat = {n: r[-1][1] for n, r in self.battery_readings().items() if r}
        nodes, missing, hidden = [], [], 0
        if has_me:
            nodes.append({"key": me.get("public_key", "self"), "name": me.get("name", "this companion"),
                          "kind": "self", "lat": me["adv_lat"], "lon": me["adv_lon"]})
        else:
            missing.append(f"{me.get('name', 'this companion')} (set with /location)")
        for c in sorted(self.mc.contacts.values(), key=lambda c: c["adv_name"].lower()):
            if c.get("type") not in (2, 3) and not show_all:
                continue
            if not self.has_loc(c):
                if c.get("type") in (2, 3):     # companions often keep their position private
                    missing.append(c["adv_name"])
                else:
                    hidden += 1
                continue
            n = {"key": c["public_key"], "name": c["adv_name"], "kind": kinds.get(c.get("type"), "node"),
                 "lat": c["adv_lat"], "lon": c["adv_lon"], "heard": self.last_heard(c) or None,
                 "route": self.route(c)}
            if c["adv_name"] in bat:
                mv = bat[c["adv_name"]]
                n["bat"] = f"{mv / 1000:.2f} V (~{battery_pct(mv)}%)"
            if has_me:
                d = self.distance_m(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"])
                n["dist"] = distance_text(d) + " " + \
                    bearing_text(me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"])
            nodes.append(n)
        # who hears whom: the latest /neighbors answer of each repeater, from the log
        latest = {}
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    mt = re.match(r"^(\S+ \S+)\s+STAT\s+neighbors\s+(.+?): (.*)$", line.rstrip("\n"))
                    if mt:
                        latest[mt.group(2)] = (mt.group(1), mt.group(3))
        except OSError:
            pass
        by_name = {c["adv_name"]: c for c in self.mc.contacts.values()}
        links, now = [], time.time()
        for name, (when, rest) in latest.items():
            a = by_name.get(name)
            if not a:
                continue
            old = now - time.mktime(time.strptime(when, "%Y-%m-%d %H:%M:%S")) > 7 * 86400
            for item in rest.split():
                pref, _, snr = item.partition(":")
                b = next((c for c in self.mc.contacts.values()
                          if c["public_key"].startswith(pref.lower())), None)
                try:
                    snr = float(snr)
                except ValueError:
                    continue
                if b and b.get("type") == 2:        # repeaters only track repeaters (see /neighbors)
                    links.append({"a": a["public_key"], "b": b["public_key"], "snr": snr, "old": old})
        walk = []
        try:
            with open(self.BOT_FILE, encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    try:
                        lat, lon = float(r["lat"]), float(r["lon"])
                    except (ValueError, TypeError, KeyError):
                        continue
                    snr = float(r["snr"]) if r.get("snr") else None
                    hops = "direct" if r.get("hops") == "0" else f"{r.get('hops') or '?'} hops"
                    walk.append({"lat": lat, "lon": lon, "snr": snr, "time": r.get("time", ""), "hops": hops})
        except OSError:
            pass
        shown = len(nodes) - (1 if has_me else 0)
        if not nodes:
            info("nothing to map: no contact has shared its position" +
                 (f" ({', '.join(missing)})" if missing else ""))
            return
        data = {"title": f"Mesh map, {time.strftime('%b %d %H:%M')}: {shown} "
                         f"{'contacts' if show_all else 'repeaters and rooms'}",
                "nodes": nodes, "links": links, "walk": walk, "missing": missing}
        if not self.write_map(data):
            return
        info(f"map of {shown} node{'s' if shown != 1 else ''}, {len(links)} link{'s' if len(links) != 1 else ''}"
             + (f", {len(walk)} walk tests" if walk else "") + f": {self.MAP_FILE}")
        if missing:
            info(f"{DIM}no position shared by: {', '.join(missing)}{RESET}")
        if hidden:
            info(f"{DIM}{hidden} other contact{'s' if hidden != 1 else ''} keep{'s' if hidden == 1 else ''} "
                 f"their position private{RESET}")
        await self.open_map(show)

    @staticmethod
    def logged_hops(text):
        """Repeater codes from the path in a log line (full_path: "Name (code)", "code (A/B?)"
        or "code"), first repeater first; None if it can't be read."""
        found = re.findall(r"(?:^|,)(?:([0-9a-f]{2}|[0-9a-f]{4}|[0-9a-f]{6})(?= \(|,|$)|"
                           r".*? \(([0-9a-f]{2}|[0-9a-f]{4}|[0-9a-f]{6})\)(?=,|$))", text)
        codes = [a or b for a, b in found]
        return codes if codes and len({len(c) for c in codes}) == 1 else None

    def last_route(self, name=""):
        """The latest logged message whose path is known: {when, who, where, text, hops}."""
        found = partly = last = None             # a whole name wins over part of one
        want = name.lower()
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    mt = re.match(r"(\S+ \S+)\s+(IN|STAT)\s+(.*)", line.rstrip("\n"))
                    if not mt:
                        continue
                    if mt[2] == "IN":
                        last = re.match(r"(#.*?|DM)\s+(.+?)(?: direct| (\d+) hops?)(?: SNR \S+)?: (.*)", mt[3])
                        continue
                    heard = re.match(r"heard\s+(.+?): (?:#\S.*?|DM) (direct\b|via .*?, path (.*))", mt[3])
                    if not heard or not last or not mt[3].startswith("heard") or last[2] != heard[1]:
                        continue
                    hops = [] if heard[2] == "direct" else self.logged_hops(heard[3])
                    if hops is not None and len(hops) == int(last[3] or 0) and want in last[2].lower():
                        partly = {"when": mt[1], "who": last[2], "where": last[1], "text": last[4], "hops": hops}
                        if last[2].lower() == want:
                            found = partly
        except OSError:
            pass
        return found or partly

    LOGGED_NODE = re.compile(r"(\S+ \S+)  STAT node +(.*): (\w+), key ([0-9a-f]{64}), pos (?:none|(-?[\d.]+),(-?[\d.]+)), ")

    def heard_nodes(self):
        """{key: node} of everyone whose advert is in the log but who isn't in the contacts (the
        companion holds only so many), like contacts, with "logged": when that was."""
        kinds, out = {v: k for k, v in CONTACT_TYPES.items()}, {}
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    mt = self.LOGGED_NODE.match(line) if " STAT node " in line else None
                    if mt and mt[4] not in self.mc.contacts:
                        out[mt[4]] = {"public_key": mt[4], "adv_name": mt[2], "type": kinds.get(mt[3]), "logged": mt[1],
                                      "adv_lat": float(mt[5] or 0), "adv_lon": float(mt[6] or 0)}
        except (OSError, ValueError):
            pass
        return out

    def place_hops(self, hops, end, heard=None):
        """[(code, contact or None, sure, names)] for a path. A code several repeaters share is
        given to the one nearest the next known point (`end`: this companion's position).
        heard: more nodes to look among (heard_nodes)."""
        out, at = [], end
        nodes = {**(heard or {}), **self.mc.contacts}
        for h in reversed(hops):
            cands = [c for c in nodes.values()
                     if c["public_key"].startswith(h) and c.get("type") in (2, 3)]
            placed = [c for c in cands if self.has_loc(c)]
            best = None
            if placed:
                best = min(placed, key=lambda c: self.distance_m(*at, c["adv_lat"], c["adv_lon"])) if at else \
                    placed[0] if len(placed) == 1 else None
            if best:
                at = (best["adv_lat"], best["adv_lon"])
            # one byte fits many repeaters, also ones that aren't in the contacts
            out.append((h, best, len(cands) == 1 and len(h) > 2, [c["adv_name"] for c in cands]))
        return out[::-1]

    async def map_route(self, name, show=True):
        """/map route [name]: draw the path of the latest message (from that name)."""
        r = self.last_route(name)
        if not r:
            info(f"no message{f' from {name}' if name else ''} with a known path in the log")
            return
        me = self.mc.self_info or {}
        here = (me["adv_lat"], me["adv_lon"]) if me.get("adv_lat") or me.get("adv_lon") else None
        steps, nodes = [], []

        def add(name_, kind, pos, key, sure=True, note=""):
            steps.append({"name": name_, "sure": sure, "note": note, "pos": pos})
            if pos and key not in {n["key"] for n in nodes}:
                nodes.append({"key": key, "name": name_, "kind": kind, "lat": pos[0], "lon": pos[1]})
        pos = lambda c: (c["adv_lat"], c["adv_lon"]) if c and self.has_loc(c) else None
        heard = self.heard_nodes()
        senders = [c for c in self.mc.contacts.values() if c["adv_name"] == r["who"] and c.get("type") == 1] or \
            [c for c in heard.values() if c["adv_name"] == r["who"] and c.get("type") == 1]
        src = pos(senders[0]) if len(senders) == 1 else None
        add(r["who"], "companion", src, "from", note="sender" + ("" if src else ", position not known"))
        for code, c, sure, names in self.place_hops(r["hops"], here, heard):
            label = c["adv_name"] if c else names[0] if len(names) == 1 else code
            note = code + ("" if c else ", position not known" if names else ", no advert heard from it yet")
            if c and c.get("logged"):
                note += f", not in your contacts; advert of {c['logged'][5:16]}"
            others = [n for n in names if n != label]
            if names and not sure:
                note += ", a guess" + (f": could be {', '.join(others[:3])}" if others else "")
            add(label, "repeater", pos(c), c["public_key"] if c else code, sure, note)
        add(me.get("name", "this companion"), "self", here, "self",
            note="received here" + ("" if here else ", set its position with /location"))
        n = len(r["hops"])
        how = "direct" if not n else f"{n} repeater{'s' if n != 1 else ''}"
        print(f"   {r['who']} {r['where']} {r['when']}, {how}: {r['text'][:80]}")
        for i, st in enumerate(steps):
            print(f"   {i:>3} {st['name']}  {DIM}{st['note']}{RESET}")
        if len(nodes) < 2:
            info("not enough of these share their position to draw a route")
            return
        title = f"Route of {r['who']}'s message, {r['where']} {r['when']}: {how}"
        if self.write_map({"title": title, "nodes": nodes, "links": [], "walk": [], "missing": [], "route": steps}):
            info(f"route map: {sum(bool(s['pos']) for s in steps)} of {len(steps)} points placed: {self.MAP_FILE}")
            await self.open_map(show)

    def write_map(self, data):
        js = json.dumps(data).replace("</", "<\\/")            # can't close the <script> early
        try:
            fd = os.open(self.MAP_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # has positions
            with open(fd, "w", encoding="utf-8") as f:
                f.write(self.MAP_HTML.replace("__DATA__", js))
        except OSError as e:
            info(f"{RED}couldn't write the map: {e}")
            return False
        return True

    # ---------- /map web: the map page for your other computers ----------
    MAP_PORT = 8093

    @staticmethod
    async def tailscale_ip():
        """This computer's Tailscale address, or ''."""
        try:
            p = await asyncio.create_subprocess_exec("tailscale", "ip", "-4", stdout=asyncio.subprocess.PIPE,
                                                     stderr=asyncio.subprocess.DEVNULL)
            out = (await asyncio.wait_for(p.communicate(), 10))[0].decode().split()
            return out[0] if p.returncode == 0 and out else ""
        except (OSError, asyncio.TimeoutError):
            return ""

    def cmd_map_web(self, arg):
        """/map web [on | off]"""
        if arg in ("on", "off"):
            self.settings["map_web"] = arg == "on"
            save_settings(self.settings)
            self.stop_map_web()
            self.start_map_web()
        elif arg:
            info("usage: /map web on | off")
            return
        if not self.settings.get("map_web"):
            info("web page off")
        elif arg != "on":
            info(f"web page on: {self.map_web_url or 'waiting for Tailscale'}")

    map_web_url = ""

    def start_map_web(self):
        if self.settings.get("map_web") and self.map_web is None:
            self.map_web = self.spawn(self.serve_map())

    def stop_map_web(self):
        if self.map_web is not None:
            self.map_web.cancel()
            self.map_web, self.map_web_url = None, ""

    async def serve_map(self):
        """Serve meshchat's web page (chats and map) on the Tailscale address only, and only to
        this computer's owner: never on the local network or the internet."""
        from meshchat_web import WebPage
        page, told = WebPage(self), ""
        while True:
            ip = await self.tailscale_ip()
            try:
                if not ip:
                    raise OSError("Tailscale isn't running")
                if not await page.identify(ip, self.MAP_PORT):
                    raise OSError("couldn't read your account from Tailscale")
                server = await asyncio.start_server(page.request, ip, self.MAP_PORT)
                break
            except OSError as e:                         # e.g. Tailscale still starting after a boot
                if str(e) != told:
                    told = str(e)
                    info(f"{YELLOW}web page: {e}; trying again every minute")
                await asyncio.sleep(60)
        self.map_web_url = f"http://{ip}:{self.MAP_PORT}/"
        info(f"web page: {self.map_web_url} (only for devices with your own Tailscale login)")
        async with server:
            await server.serve_forever()

    async def open_map(self, show=True):
        """Show the map in this computer's browser (show=False: asked for on the web page)."""
        if not show:
            return
        if self.map_web_url:
            info(f"on your other devices: reload {self.map_web_url}")
        if shutil.which("xdg-open"):
            try:
                await asyncio.create_subprocess_exec("xdg-open", self.MAP_FILE,
                                                     stdout=asyncio.subprocess.DEVNULL,
                                                     stderr=asyncio.subprocess.DEVNULL)
            except OSError:
                pass

    async def cmd_trend(self, arg):
        """/trend [name] [post [room]]: battery trend from the logged checks, optionally posted."""
        words = arg.split()
        post_at = next((i for i, w in enumerate(words) if w.lower() == "post"), None)
        room_arg = " ".join(words[post_at + 1:]) if post_at is not None else ""
        name = " ".join(words[:post_at] if post_at is not None else words)
        recipients = []
        if post_at is not None:
            recipients = self.pick_recipients(room_arg, "/trend [name] post [room]")
            if not recipients:
                return
        me = self.companion_name()
        want_me = not name or name.lower() in ("companion", "me", "self") or name.lower() in me.lower()
        if want_me:
            await self.companion_battery()               # fresh reading, joins the saved ones
        if want_me and name:
            names = [me]
        elif name:
            targets = self.repeaters_matching(name)
            if len(targets) != 1:
                info("matches: " + ", ".join(c["adv_name"] for c in targets) if targets
                     else f"no repeater or room matching '{name}'")
                return
            c = targets[0]
            info(f"getting a fresh battery reading from {c['adv_name']}...")
            st, err = await self.get_status(c)            # logged, so it joins the readings
            if st:
                self.log("STAT", "health", c["adv_name"],
                         f"bat {st['bat']} mV, up {st['uptime']} s, noise {st['noise_floor']}, "
                         f"snr {st['last_snr']}, queue {st['tx_queue_len']}")
            else:
                info(f"{YELLOW}{c['adv_name']}: {err}; using the saved readings only")
            names = [c["adv_name"]]
        else:
            names = None
        rows = self.trend_rows(names, show=True)
        if not rows or not recipients:
            if rows:
                print(f"   {DIM}(% from voltage is rough; '/trend {name + ' ' if name else ''}post' "
                      f"sends this as messages){RESET}")
            return
        await self.post_to(recipients, self.trend_posts(rows), "battery trend")

    def trend_rows(self, names, show=False):
        """[(name, trend)] from the saved readings, for the nodes named (None: every repeater
        and room, and this companion)."""
        me = self.companion_name()
        data = self.battery_readings()
        if names is None:                                # nodes as named now (renamed ones drop out)
            current = {c["adv_name"] for c in self.mc.contacts.values() if c.get("type") in (2, 3)}
            names = [me] + sorted((n for n in data if n in current and n != me), key=str.lower)
        rows = []
        for n in names:
            if n == me:
                tr = self.companion_trend(data.get(n, []))
                if tr:                                   # solar charged: day/night view too
                    tr["solar"] = self.battery_trend(data.get(n, []), *self.node_location(n))
                need = "one is saved every 15 minutes while meshchat runs"
            else:
                tr = self.battery_trend(data.get(n, []), *self.node_location(n))
                need = "run /health now and then; each check is saved and used here"
            if not tr:
                if show:
                    info(f"{n}: not enough battery readings yet ({need})")
                continue
            rows.append((n, tr))
            if show:
                print(f"   {BOLD}{n}{RESET}  {DIM}{tr['n']} readings since "
                      f"{time.strftime('%b %d %H:%M', time.localtime(tr['since']))}, "
                      f"range {tr['low'] / 1000:.2f}-{tr['high'] / 1000:.2f} V{RESET}")
                print(f"      {self.trend_text(n, tr)}")
        return rows

    def trend_posts(self, rows, tag=""):
        """trend_rows() as short messages."""
        if len(rows) == 1:
            return [fit(f"{tag}Battery trend {time.strftime('%b %d')}: " + self.trend_text(*rows[0]))]
        return self.pack_posts(f"{tag}Battery trend {time.strftime('%b %d %H:%M')}: ",
                               [self.trend_text(n, tr, short=True) for n, tr in rows])

    async def bot_trend(self, sender):
        """Answer "trend" from the saved readings: this mesh's nodes and this companion."""
        names = [self.companion_name()] + [c["adv_name"] for c in self.health_targets(quiet=True)]
        rows = self.trend_rows(names)
        if not rows:
            await self.send_dm(sender, "[bot] trend: not enough battery readings yet")
            return
        for post in self.trend_posts(rows, "[bot] "):
            await self.send_dm(sender, post)

    AUTO_HEALTH_AFTER_SUNSET = 60 * 60                   # seconds: panels give nothing by then
    AUTO_HEALTH_BEFORE_SUNRISE = 45 * 60
    AUTO_HEALTH_LATE = 2 * 3600                          # missed by more (asleep, offline): skip

    def auto_health_times(self, now):
        """[(when, label)] of the dark-sky checks from yesterday to tomorrow, at this
        companion's position (06:30 / 18:30 without one)."""
        lat, lon = self.node_location(self.companion_name())
        out = []
        for off in (-1, 0, 1):
            t = now + off * 86400
            st = sun_times(lat, lon, t) if lat or lon else None
            if st:
                rise, sett = st
            else:
                lt = time.localtime(t)
                at = lambda h, m: time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, h, m, 0, 0, 0, -1))
                rise, sett = at(7, 15), at(17, 30)
            out.append((rise - self.AUTO_HEALTH_BEFORE_SUNRISE, "before dawn"))
            out.append((sett + self.AUTO_HEALTH_AFTER_SUNSET, "after dark"))
        return sorted(out)

    def next_auto_health(self, now, done):
        """The next check not yet done that is due now (within AUTO_HEALTH_LATE) or later."""
        for t, label in self.auto_health_times(now):
            key = time.strftime("%Y-%m-%d ", time.localtime(t)) + label
            if t >= now - self.AUTO_HEALTH_LATE and key not in done:
                return t, label, key
        return None

    async def auto_health_loop(self):
        """While meshchat runs, check every repeater after dark and before dawn (the
        battery reads at rest then), logging the readings for /trend."""
        done = self._auto_done
        while True:
            now = time.time()
            nxt = self.next_auto_health(now, done) if self.settings.get("auto_health", True) else None
            if nxt is None or nxt[0] > now:              # wake at least every 10 min: suspend,
                wait = 600 if nxt is None else nxt[0] - now   # clock changes, /health auto off
                await asyncio.sleep(min(wait, 600))
                continue
            _, label, key = nxt
            done.add(key)
            if self.connected:
                await self.auto_health_check(label)

    async def auto_health_check(self, label):
        targets = self.health_targets(quiet=True)
        if not targets:
            return
        got, failed = [], []
        for attempt in range(2):                         # one retry, 5 min later, for no answer
            for c in targets:
                try:
                    st, err = await self.get_status(c)
                except Exception:
                    st = None
                if not st:
                    failed.append(c)
                    continue
                got.append(f"{c['adv_name']} {st['bat'] / 1000:.2f} V")
                self.log("STAT", "health", c["adv_name"],
                         f"bat {st['bat']} mV, up {st['uptime']} s, noise {st['noise_floor']}, "
                         f"snr {st['last_snr']}, queue {st['tx_queue_len']}")
            if not failed or attempt:
                break
            targets, failed = failed, []
            await asyncio.sleep(300)
        miss = f"; no answer: {', '.join(c['adv_name'] for c in failed)}" if failed else ""
        info(f"{DIM}{label} battery check: {', '.join(got) or 'nothing'}{miss} (/trend){RESET}")

    def cmd_health_auto(self, words):
        on = self.settings.get("auto_health", True)
        if words and words[0] in ("on", "off"):
            on = words[0] == "on"
            self.settings["auto_health"] = on
            save_settings(self.settings)
        elif words:
            info("usage: /health auto [on|off]")
            return
        if not on:
            info("automatic battery checks off")
            return
        now = time.time()
        nxt = self.next_auto_health(now, self._auto_done)
        when = time.strftime("%a %H:%M", time.localtime(max(nxt[0], now))) if nxt else "?"
        info(f"automatic battery checks on: an hour after sunset and 45 min before sunrise, "
             f"while meshchat runs (next: {nxt[1] if nxt else '?'} {when})")

    async def cmd_health(self, query):
        if query.lower().split()[:1] == ["auto"]:
            self.cmd_health_auto(query.lower().split()[1:])
            return
        if query.lower() in ("all", "everyone"):
            targets = self.health_targets(everyone=True)
        elif query:
            targets = self.repeaters_matching(query)
        else:
            targets = self.health_targets()
        if not targets:
            info("no repeaters to check. Use /health <name>.")
            return
        info(f"checking {len(targets)} repeater{'s' if len(targets) != 1 else ''}...")
        print(f"   {DIM}{'name':<24} {'battery':<16} {'uptime':>8} {'noise':>6} "
              f"{'last SNR':>8} {'queue':>5}  route{RESET}")
        try:
            for c in targets:
                st, err = await self.get_status(c)
                name = c["adv_name"][:24]
                if not st:
                    print(f"   {name:<24} {RED}{err}{RESET}")
                    continue
                noise = st["noise_floor"]
                noise_c = RED if noise > -95 else ""
                q = st["tx_queue_len"]
                q_c = RED if q >= 5 else (YELLOW if q > 0 else "")
                print(f"   {name:<24} {bat_text(st['bat'])}  {uptime_text(st['uptime']):>8} "
                      f"{noise_c}{noise:>6}{RESET} {st['last_snr']:>8.1f} {q_c}{q:>5}{RESET}  "
                      f"{DIM}{self.route(c)}{RESET}")
                self.log("STAT", "health", c["adv_name"],
                         f"bat {st['bat']} mV, up {st['uptime']} s, noise {noise}, snr {st['last_snr']}, "
                         f"queue {q}")
        except (asyncio.CancelledError, KeyboardInterrupt):
            info("health check interrupted")

    async def ask(self, question, is_password=False):
        """One-off question at the prompt. prompt_toolkit keeps options passed to
        prompt_async (like is_password) for every later prompt, so reset them after."""
        self.asking = True
        try:
            return await self.prompt_session.prompt_async(question, is_password=is_password)
        finally:
            self.asking = False
            self.prompt_session.is_password = False

    async def _prompt_password(self, label):
        if self.prompt_session is None:
            return None
        try:
            return await self.ask(label, is_password=True)
        except (EOFError, KeyboardInterrupt):
            return None

    async def cmd_admin(self, arg):
        name, password = self.split_name_password(arg, room_only=False)
        targets = self.repeaters_matching(name)
        if len(targets) != 1:
            info("matches: " + ", ".join(c["adv_name"] for c in targets) if targets
                 else f"no repeater matching '{name}'")
            return
        c = targets[0]
        key = c["public_key"]
        if password is None and not self.has_saved_password(c):
            cached = self.sessions.get(key)
            if not (cached and cached["admin"]):
                entered = await self._prompt_password(f"Admin password for {c['adv_name']} (Enter for guest): ")
                if entered:
                    password = entered
                elif entered is None:
                    info(f"no saved password for {c['adv_name']}; trying guest login "
                         f"(use /admin {c['adv_name']} <password> for admin rights)")
        ok, _ = await self.login(c, password, require_admin=True)
        if ok:
            if not self.sessions.get(key, {}).get("admin"):
                info(f"{RED}logged in to {c['adv_name']} as a guest only{RESET}{YELLOW}: it won't answer "
                     f"commands. Use /admin {c['adv_name']} <admin password>.")
                return
            self.admin_key = key
            self.invalidate_ui()
            info(f"admin session on {c['adv_name']}. Type repeater commands (Tab completes); /done to leave.")

    def cmd_retries(self, arg):
        """Show or set how many times a private message is tried: /retries [direct] [flood]."""
        if arg:
            parts = arg.split()
            try:
                direct = int(parts[0])
                flood = int(parts[1]) if len(parts) > 1 else self.retries["flood"]
            except ValueError:
                info("usage: /retries <direct 1-8> [flood 0-5]   e.g. /retries 4 3")
                return
            if not (1 <= direct <= 8 and 0 <= flood <= 5):
                info("direct must be 1-8 and flood 0-5 (each flood retry is repeated by every repeater)")
                return
            self.retries = {"direct": direct, "flood": flood}
            self.settings["retries"] = self.retries
            save_settings(self.settings)
        d, f = self.retries["direct"], self.retries["flood"]
        info(f"private messages: up to {d} attempt{'s' if d != 1 else ''} along a saved path, then "
             + (f"{f} by flood" if f else "no flood fallback")
             + f" ({d + f} total). With no saved path: {max(1, f)} flood attempt{'s' if max(1, f) != 1 else ''}."
             + (" Saved." if arg else ""))

    async def cmd_room(self, arg):
        """Log in to a room server and make it the current chat."""
        name, password = self.split_name_password(arg, room_only=True)
        targets = [c for c in self.repeaters_matching(name) if c.get("type") == 3]
        if len(targets) != 1:
            info("matches: " + ", ".join(c["adv_name"] for c in targets) if targets
                 else f"no room server matching '{name}'")
            return
        c = targets[0]
        ok, responded = await self.login(c, password, force=True)
        if not ok and responded and password is None and not self.has_saved_password(c):
            entered = await self._prompt_password(f"Room password for {c['adv_name']}: ")
            if entered:
                ok, _ = await self.login(c, entered)
        if ok:
            self.set_target(("dm", c["public_key"]))
            info(f"in room {c['adv_name']}. Posts are stored for members who are offline; "
                 "new posts from others will show here.")

    async def _watch_admin_reply(self, key, name, fut):
        try:
            await asyncio.wait_for(asyncio.shield(fut), timeout=ADMIN_REPLY_TIMEOUT)
        except asyncio.TimeoutError:
            self.sessions.pop(key, None)
            info(f"{YELLOW}no reply from {name} after {ADMIN_REPLY_TIMEOUT:.0f}s "
                 f"(session may have expired; try /admin {name} again)")
        finally:
            waiters = self._admin_waiters.get(key)
            if waiters and fut in waiters:
                waiters.remove(fut)
                if not waiters:
                    self._admin_waiters.pop(key, None)

    async def send_admin(self, line):
        c = self.admin_contact()
        if not c:
            info(f"{RED}admin target no longer in contacts")
            self.admin_key = None
            self.invalidate_ui()
            return
        key, name = c["public_key"], c["adv_name"]
        shown = line if "password" not in line.lower() else \
            line.split()[0] + (" " + line.split()[1] if line.split()[0] == "set" and len(line.split()) > 1 else "") + " ********"
        self.log("OUT", "admin", f"me -> {name}", shown)
        fut = asyncio.get_running_loop().create_future()
        self._admin_waiters.setdefault(key, []).append(fut)
        ev = await self.mc.commands.send_cmd(c, line)
        if ev.type == EventType.ERROR:
            self._admin_waiters[key].remove(fut)
            info(f"{RED}command not sent: {ev.payload}")
            return
        self.spawn(self._watch_admin_reply(key, name, fut))

    # ---------- outgoing chat ----------
    async def send_dm(self, contact, text):
        """Send a private message, serialized per contact, retrying along the saved path
        and then by flood, and report each retry."""
        key = contact["public_key"]
        lock = self._dm_locks.setdefault(key, asyncio.Lock())
        async with lock:
            contact = self.mc.contacts.get(key, contact)
            name = contact["adv_name"]
            self.log("OUT", "DM", f"me -> {name}", text)
            direct_max, flood_max = self.retries["direct"], self.retries["flood"]
            timestamp = int(time.time())          # same on every attempt; the attempt number differs
            sent_codes, early_acks = set(), set()
            sent_at, acked_at = {}, [None]
            acked = asyncio.get_running_loop().create_future()

            def on_ack(event):
                code = event.attributes.get("code")
                if code in sent_codes:
                    if not acked.done():
                        acked_at[0] = time.monotonic()
                        acked.set_result(code)
                else:
                    early_acks.add(code)          # ack arrived before we recorded its code

            sub = self.mc.dispatcher.subscribe(EventType.ACK, on_ack)
            attempts = flood_attempts = 0
            flood = False
            total = None                          # decided by the first attempt's route
            try:
                while not acked.done() and (total is None or attempts < total):
                    # switch from the saved path to flood once the direct attempts are used up
                    if not flood and attempts >= direct_max:
                        if flood_max == 0:
                            break
                        rp = await self.mc.commands.reset_path(contact)
                        if rp.type != EventType.ERROR:
                            contact["out_path"], contact["out_path_len"] = "", -1
                            self.invalidate_ui()
                            info(f"{name}: no confirmation along the saved path, switching to flood")
                        else:
                            info(f"{YELLOW}{name}: couldn't switch to flood, retrying along the saved path")
                    if flood and flood_attempts >= max(1, flood_max):
                        break
                    ev = await self.mc.commands.send_msg(contact, text, timestamp, attempt=attempts)
                    if ev.type == EventType.ERROR:
                        info(f"{RED}{name}: companion refused to send ({ev.payload})")
                        break
                    flood = ev.payload.get("type") == 1
                    if total is None:             # no saved path -> flood only; else path then flood
                        total = max(1, flood_max) if flood else direct_max + flood_max
                    if attempts > 0:
                        how = "by flood" if flood else "along saved path"
                        info(f"{DIM}{name}: retry {attempts + 1}/{total} {how}...")
                    code = ev.payload["expected_ack"].hex()
                    sent_codes.add(code)
                    sent_at[code] = time.monotonic()
                    if code in early_acks and not acked.done():
                        acked_at[0] = time.monotonic()
                        acked.set_result(code)
                    wait = ev.payload.get("suggested_timeout", 5000) / 1000 * 1.2
                    await asyncio.wait([acked], timeout=wait)
                    attempts += 1
                    if flood:
                        flood_attempts += 1
            finally:
                sub.unsubscribe()

            tries = f" after {attempts} attempt{'s' if attempts != 1 else ''}" if attempts > 1 else ""
            route = "by flood" if flood else "along saved path"
            code = acked.result() if acked.done() else None
            rtt = (acked_at[0] - sent_at[code]) if code in sent_at and acked_at[0] else None
            took = f", {rtt:.1f}s" if rtt is not None else ""
            if acked.done():
                info(f"{GREEN}delivered to {name} ✓{tries}")
                self.log("--", "DM", f"me -> {name}", f"(delivered{tries}) {route}{took}")
            else:
                info(f"{RED}no delivery confirmation from {name}{tries}{RESET}{YELLOW} "
                     "(it may still have arrived, or their companion is off)")
                self.log("--", "DM", f"me -> {name}", f"(no delivery confirmation{tries}) {route}")
            return {"delivered": acked.done(), "attempts": attempts, "flood": flood, "rtt": rtt}

    async def send_channel(self, idx, text):
        self.log("OUT", f"#{self.channels[idx].lstrip('#')}", "me", text)
        ev = await self.mc.commands.send_chan_msg(idx, text)
        if ev.type == EventType.ERROR:
            info(f"{RED}channel send failed: {ev.payload}")
            self.log("--", f"#{self.channels[idx].lstrip('#')}", "me", f"(send failed: {ev.payload})")
        else:
            self.keep_message(idx, (self.mc.self_info or {}).get("name", "me"), text)

    # ---------- commands ----------
    def split_contact_and_rest(self, arg):
        """Split '<contact name with spaces> [more words]' by the longest whole name that
        matches a contact exactly. Returns (contact, rest) or (None, None)."""
        words = arg.split()
        by_name = {c["adv_name"].lower(): c for c in self.mc.contacts.values()}
        for n in range(len(words), 0, -1):
            c = by_name.get(" ".join(words[:n]).lower())
            if c:
                return c, " ".join(words[n:])
        return None, None

    def find_contact(self, query):
        q = query.lower()
        contacts = list(self.mc.contacts.values())
        exact = [c for c in contacts if c["adv_name"].lower() == q]
        if exact:
            return exact[0]
        partial = [c for c in contacts if q in c["adv_name"].lower()]
        if len(partial) == 1:
            return partial[0]
        if partial:
            info("matches: " + ", ".join(c["adv_name"] for c in partial))
        else:
            info(f"no contact matching '{query}'")
        return None

    async def cmd_channels(self, arg):
        """/channels add #name | remove <name>: join or leave a hashtag channel."""
        words = arg.split()
        if words and words[0].lower() == "keep":
            self.cmd_keep(words[1:])
            return
        if len(words) != 2 or words[0].lower() not in ("add", "join", "remove", "leave"):
            info("usage: /channels add #name, /channels remove <name>, or /channels keep [#name [off]]")
            return
        if words[0].lower() in ("add", "join"):
            name = "#" + words[1].lstrip("#")
            if any(n.lower() == name.lower() for n in self.channels.values()):
                info(f"{name} is already on this companion (/ch {name})")
                return
            idx = next((i for i in range(MAX_CHANNELS) if i not in self.channels), None)
            if idx is None:
                info(f"{YELLOW}no free channel slot; /channels remove one first")
                return
            ev = await self.mc.commands.set_channel(idx, name)   # key = sha256(name), like the apps
            if ev.type == EventType.ERROR:
                info(f"{RED}the companion refused: {ev.payload}")
                return
            self.channels[idx] = name
            self.channel_keys[idx] = hashlib.sha256(name.encode()).digest()[:16]
            info(f"added {name} as channel {idx}. /ch {name} to chat there")
            return
        idx = self.find_channel(words[1])
        if idx is None:
            return
        if idx == 0:
            info(f"{YELLOW}channel 0 is the public channel; not removing it")
            return
        name = self.channels[idx]
        answer = await self.ask(f"remove channel {idx}: {name} from this companion? [y/N] ")
        if answer.strip().lower() not in ("y", "yes"):
            info("kept")
            return
        ev = await self.mc.commands.set_channel(idx, "", bytes(16))
        if ev.type == EventType.ERROR:
            info(f"{RED}the companion refused: {ev.payload}")
            return
        self.channels.pop(idx, None)
        self.channel_keys.pop(idx, None)
        if name.lower() in self.kept_channels():
            self.cmd_keep([name, "off"])
        if self.target == ("ch", idx):
            self.set_target(("ch", 0))
        info(f"removed {name}")

    def find_channel(self, query):
        if query.isdigit() and int(query) in self.channels:
            return int(query)
        q = query.lower().lstrip("#")
        for idx, name in self.channels.items():
            if q in name.lower().lstrip("#"):
                return idx
        info(f"no channel matching '{query}'")
        return None

    def recent_log_lines(self, target=None, limit=15):
        if not self.log_file:
            return []
        needles = None
        if target is not None:
            kind, val = target
            if kind == "ch":
                ch = self.channels.get(val, f"ch{val}").lstrip("#")
                needles = (f" #{ch} ",)
            else:
                c = self.dm_contact(val)
                if c:
                    cname = c["adv_name"]
                    if c.get("type") == 3:
                        needles = (f" room {cname}", f"me -> {cname}:")
                    else:
                        needles = (f" DM                 {cname}", f" DM                 me -> {cname}:")
        try:
            with open_log(self.log_file) as f:
                lines = [ln.rstrip("\n") for ln in f]
        except OSError:
            return []
        if needles:
            # STAT lines (paths, batteries ...) are measurements, not part of the conversation
            lines = [ln for ln in lines if ln[21:25] != "STAT" and any(n in ln for n in needles)]
        return lines[-limit:]

    def cmd_history(self, arg):
        limit = 15
        if arg:
            if not arg.isdigit() or int(arg) < 1:
                info("usage: /history [count]")
                return
            limit = min(200, int(arg))
        lines = self.recent_log_lines(self.target, limit)
        if not lines:
            info("no matching log history")
            return
        for ln in lines:
            print(f"   {DIM}{ln}{RESET}")

    FIND_SHOW = 30                   # matches shown by /find
    find_draft = ""                  # what was being typed when Ctrl+F was pressed

    def cmd_find(self, arg):
        """/find <text>: the latest messages, in any chat, whose text or sender contains it."""
        if not arg:
            info("usage: /find <text>")
            return
        want, hits = re.compile(re.escape(arg), re.I), []
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    mt = re.match(r"\S+ \S+  (?:IN |OUT)  (.*)", line)     # messages only
                    if mt and not mt[1].startswith("admin ") and want.search(mt[1]):
                        hits.append(line.rstrip("\n"))
        except OSError:
            pass
        for ln in hits[-self.FIND_SHOW:]:
            print("   " + ln[:21] + want.sub(lambda x: f"{YELLOW}{BOLD}{x[0]}{RESET}", ln[21:]))
        n = len(hits)
        info(f"{n} message{'s' if n != 1 else ''} with '{arg}'"
             + (f", latest {self.FIND_SHOW} shown" if n > self.FIND_SHOW else ""))

    def find_key(self, buf):
        """Ctrl+F: put /find in the input line, keeping what was there; again: put it back."""
        if buf.text.startswith("/find"):
            text, self.find_draft = self.find_draft, ""
        else:
            self.find_draft, text = buf.text, "/find "
        buf.text = text
        buf.cursor_position = len(text)

    def cmd_adverts(self, arg):
        if not arg:
            info(f"showing adverts from other nodes: {self.adverts}  "
                 "(/showadverts all|new|off; to send your own, /advert)")
            return
        mode = arg.lower()
        if mode not in ("all", "new", "off"):
            info("usage: /showadverts [all|new|off]   (to send your own advert: /advert)")
            return
        self.adverts = mode
        self.settings["adverts"] = mode
        save_settings(self.settings)
        self.invalidate_ui()
        info(f"showing adverts from other nodes: {mode} (saved)")

    async def cmd_add(self, arg):
        pending = getattr(self.mc, "pending_contacts", {})
        if not arg:
            if not pending:
                info("no pending contacts")
                return
            for key, c in pending.items():
                kind = CONTACT_TYPES.get(c.get("type"), "?")
                print(f"   {c.get('adv_name', '?'):<28} {DIM}{kind:<9} {key[:16]}{RESET}")
            return
        q = arg.lower()
        matches = [(k, c) for k, c in pending.items()
                   if q in c.get("adv_name", "").lower() or k.lower().startswith(q)]
        if len(matches) != 1:
            info("matches: " + ", ".join(c.get("adv_name", k[:12]) for k, c in matches) if matches
                 else f"no pending contact matching '{arg}'")
            return
        key, c = matches[0]
        ev = await self.mc.commands.add_contact(c)
        if ev.type == EventType.ERROR:
            info(f"{RED}failed to add {c.get('adv_name', key[:12])}: {ev.payload}")
            return
        self.mc.pop_pending_contact(key)
        await self.mc.ensure_contacts(follow=True)
        info(f"{GREEN}added contact {c.get('adv_name', key[:12])}")

    TRIM_DAYS = 7                    # /trim without a number

    def trim_protected(self):
        """A test of whether /trim must leave a contact alone: a favourite, one you have a
        saved password for, exchanged private messages with, or set up for the bot or
        reports, the current chat, and repeaters and rooms of this mesh (within range)."""
        keys = set(self.bot_allow) | set(self.settings.get("report_to", []))
        for target in (self.target, self.prev_target):
            if target and target[0] == "dm":
                keys.add(target[1])
        talked = set()
        try:
            with open_log(self.log_file or DEFAULT_LOG_FILE) as f:
                for line in f:
                    if line[26:44].strip() == "DM":
                        talked.add(line[45:])
        except OSError:
            pass
        me = self.mc.self_info or {}
        has_me = bool(me.get("adv_lat") or me.get("adv_lon"))

        def keep(c):
            name = c["adv_name"]
            if c["public_key"] in keys or c.get("flags", 0) & 1 or self.has_saved_password(c):
                return True
            if any(t.startswith((f"me -> {name}:", f"{name}:", f"{name} SNR", f"{name} direct:", f"{name} direct SNR"))
                   or re.match(re.escape(name) + r" \d+ hops?\b", t) for t in talked):
                return True
            return bool(c.get("type") in (2, 3) and has_me and self.has_loc(c) and self.distance_m(
                me["adv_lat"], me["adv_lon"], c["adv_lat"], c["adv_lon"]) < LOCAL_RADIUS_MI * METERS_PER_MILE)
        return keep

    async def cmd_observer(self, arg):
        """/observer [list | region <code> | on <network> | off [network] | add ... | remove <name>]"""
        words = arg.split()
        sub = words[0].lower() if words else ""
        obs, conf = self.observer, dict(self.settings.get("observer", {}))

        def save():
            self.settings["observer"] = conf
            save_settings(self.settings)
        if not sub:
            obs.show()
        elif sub == "list":
            for name, net in {**OBSERVER_NETWORKS, **conf.get("custom", {})}.items():
                print(f"   {name:<14} {DIM}{net['url']}{RESET}{'  on' if name in conf.get('on', []) else ''}")
        elif sub == "region" and len(words) == 2:
            code = words[1].upper()
            if not re.fullmatch(r"[A-Z]{3}", code):
                info("the region is the 3-letter code of the nearest big airport, e.g. CLT")
                return
            obs.stop()                                   # leaves the old region's topic properly
            conf["region"] = code
            save()
            obs.start()
            info(f"observer region {code}")
        elif sub == "on" and len(words) == 2:
            name = words[1].lower()
            net = obs.network(name)
            if not net:
                info(f"no network '{name}'; /observer list shows them, /observer add adds one")
                return
            if not conf.get("region"):
                info("first set your region: /observer region <airport code>, e.g. /observer region CLT")
                return
            if name not in conf.get("on", []):
                info(f"{name} will get every packet this companion hears, as heard (texts stay encrypted, "
                     "except on channels whose key is public), with its name and public key. Usually anyone can see it.")
                if not await self._confirm(f"Start sending to {name}? (y/N) "):
                    info("not started")
                    return
                conf["on"] = conf.get("on", []) + [name]
                save()
            obs.start()
            info(f"observer {name}: connecting...")
        elif sub == "off" and len(words) <= 2:
            names = [words[1].lower()] if len(words) == 2 else list(conf.get("on", []))
            for name in names:
                obs.stop(name)
            conf["on"] = [n for n in conf.get("on", []) if n not in names]
            save()
            info("observer off" if not conf["on"] else "observer still on: " + ", ".join(conf["on"]))
        elif sub == "add" and len(words) in (3, 4):
            name, url, user = words[1].lower(), words[2], words[3] if len(words) == 4 else ""
            if not observer_url(url) or name in OBSERVER_NETWORKS:
                info("usage: /observer add <new name> wss://host:port/path [token | <user>]   (or ws, mqtt, mqtts)")
                return
            net = {"url": url, "auth": "token" if user == "token" else "password" if user else "none"}
            if net["auth"] == "password":
                password = await self._prompt_password(f"Password for {user} on {name}: ")
                if password is None:
                    info("not added")
                    return
                net["user"] = user
                self.passwords[f"observer:{name}"] = password
                save_passwords(self.passwords)
            obs.stop(name)
            conf["custom"] = {**conf.get("custom", {}), name: net}
            save()
            obs.start()
            info(f"added {name}; /observer on {name} to start")
        elif sub == "remove" and len(words) == 2 and words[1].lower() in conf.get("custom", {}):
            name = words[1].lower()
            obs.stop(name)
            conf["custom"] = {k: v for k, v in conf["custom"].items() if k != name}
            conf["on"] = [n for n in conf.get("on", []) if n != name]
            save()
            if self.passwords.pop(f"observer:{name}", None) is not None:
                save_passwords(self.passwords)
            info(f"removed {name}")
        else:
            info("usage: /observer [list | region <code> | on <network> | off [network] | "
                 "add <name> <url> [token | <user>] | remove <name>]")

    async def cmd_trim(self, arg):
        """/trim [days] | keep <count> | undo"""
        words = arg.lower().split()
        if words == ["undo"]:
            await self.trim_undo()
            return
        count = None
        days = self.TRIM_DAYS
        if len(words) == 2 and words[0] == "keep" and words[1].isdigit():
            count = int(words[1])
        elif len(words) == 1 and words[0].isdigit() and int(words[0]) > 0:
            days = int(words[0])
        elif words:
            info("usage: /trim [days]  |  /trim keep <count>  |  /trim undo")
            return
        await self.mc.ensure_contacts(follow=True)
        keep = self.trim_protected()
        spare = sorted((c for c in self.mc.contacts.values() if not keep(c)), key=self.last_heard)
        if count is None:
            gone = [c for c in spare if time.time() - self.last_heard(c) > days * 86400]
            what = f"not heard for {days} days"
        else:
            gone = spare[:max(0, len(self.mc.contacts) - count)]
            what = f"heard longest ago, to leave {count}"
        total = len(self.mc.contacts)
        if not gone:
            info(f"nothing to trim: no unprotected contact {what} ({total} contacts, {len(spare)} unprotected)")
            return
        print(f"   {BOLD}{len(gone)} of {total} contacts, {what}:{RESET}")
        print("   " + ", ".join(c["adv_name"] for c in gone))
        if not await self._confirm(f"Remove these {len(gone)} contacts from this companion? [y/N] "):
            info("nothing removed")
            return
        saved = os.path.join(CONFIG_DIR, "trimmed.json")
        try:                                     # saved first, so /trim undo can bring them back
            os.makedirs(CONFIG_DIR, exist_ok=True)
            with open(saved, "w", encoding="utf-8") as f:
                json.dump(gone, f)
        except (OSError, TypeError) as e:
            info(f"{RED}nothing removed: couldn't save the list for /trim undo ({e})")
            return
        removed = 0
        for c in gone:
            ev = await self.mc.commands.remove_contact(c)
            if ev.type == EventType.ERROR:
                info(f"{RED}failed to remove {c['adv_name']}: {ev.payload}")
                continue
            self.mc.contacts.pop(c["public_key"], None)
            self.sessions.pop(c["public_key"], None)
            self.log("STAT", "trim", c["adv_name"], f"removed, key {c['public_key']}")
            removed += 1
        self.invalidate_ui()
        info(f"removed {removed} contacts; {len(self.mc.contacts)} left. /trim undo puts them back")

    async def trim_undo(self):
        """Add back what the last /trim removed."""
        try:
            with open(os.path.join(CONFIG_DIR, "trimmed.json"), encoding="utf-8") as f:
                gone = json.load(f)
        except (OSError, ValueError):
            info("no trim to undo")
            return
        added = 0
        for c in gone:
            if c["public_key"] in self.mc.contacts:
                continue
            ev = await self.mc.commands.add_contact(c)
            if ev.type == EventType.ERROR:
                info(f"{RED}failed to add {c['adv_name']}: {ev.payload}")
                continue
            added += 1
        await self.mc.ensure_contacts(follow=True)
        self.invalidate_ui()
        info(f"added back {added} contacts")

    async def cmd_remove(self, arg):
        c = self.find_contact(arg)
        if not c:
            return
        name, key = c["adv_name"], c["public_key"]
        if not await self._confirm(f"Remove contact '{name}'? [y/N] "):
            info("cancelled")
            return
        ev = await self.mc.commands.remove_contact(c)
        if ev.type == EventType.ERROR:
            info(f"{RED}failed to remove {name}: {ev.payload}")
            return
        self.mc.contacts.pop(key, None)
        self.sessions.pop(key, None)
        if self.target == ("dm", key):
            self.target = None
        if self.admin_key == key:
            self.admin_key = None
        self.invalidate_ui()
        info(f"removed contact {name}")

    def cmd_back(self):
        if self.last_dm_key and self.dm_contact(self.last_dm_key) and self.target != ("dm", self.last_dm_key):
            c = self.dm_contact(self.last_dm_key)
            self.set_target(("dm", c["public_key"]))
            info(f"chatting with {c['adv_name']} ({CONTACT_TYPES.get(c['type'], '?')}, {self.route(c)})")
            return
        if self.prev_target is not None:
            kind, val = self.prev_target
            if kind == "ch" and val in self.channels:
                self.set_target(self.prev_target)
                info(f"chatting on channel {val}: {self.channels[val]}")
                return
            if kind == "dm" and self.dm_contact(val):
                c = self.dm_contact(val)
                self.set_target(self.prev_target)
                info(f"chatting with {c['adv_name']} ({CONTACT_TYPES.get(c['type'], '?')}, {self.route(c)})")
                return
        info("no previous chat or recent DM to switch to")

    def prompt_text(self):
        adm = self.admin_contact()
        if adm is not None:
            return f"admin@{adm['adv_name']} > "
        if self.target is None:
            return "(no chat - /to <name> or /ch <n>) > "
        kind, val = self.target
        if kind == "ch":
            return f"#{self.channels.get(val, f'ch{val}').lstrip('#')} > "
        c = self.dm_contact(val)
        if c is None:
            return "(contact removed) > "
        if c.get("type") == 3:
            return f"room:{c['adv_name']} > "
        return f"@{c['adv_name']} > "

    # ---------- spell check ----------
    def spell_active(self, text=""):
        """Only messages are checked: not commands, repeater admin lines or passwords."""
        return self.settings.get("spell", True) and not self.asking and self.admin_key is None \
            and not text.lstrip().startswith("/")

    def spell_names(self):
        """Words that are right here: the user's own, and names of contacts and channels."""
        names = " ".join([c["adv_name"] for c in self.mc.contacts.values()] + list(self.channels.values()))
        self.speller.extra = {w.lower() for w in re.findall(r"[A-Za-z']{2,}", names)} | \
            set(self.settings.get("spell_words", []))

    def spell_fix(self, buf):
        """F7: replace the misspelled word at or before the cursor (else the next one) by the
        best suggestion; again: by the next suggestion, and finally the word as typed."""
        text = buf.text
        if self._spell_cycle and self._spell_cycle["text"] == text:
            cyc = self._spell_cycle
            cyc["i"] = (cyc["i"] + 1) % len(cyc["options"])
        else:
            self._spell_cycle = None
            bad = self.speller.mistakes(text) if self.spell_active(text) else []
            if not bad:
                return
            before = [b for b in bad if b[0] <= buf.cursor_position]
            start, word = before[-1] if before else bad[0]
            options = self.speller.suggest(word)
            cyc = self._spell_cycle = {"start": start, "len": len(word), "word": word,
                                       "options": options + [word], "i": 0}
        new, start = cyc["options"][cyc["i"]], cyc["start"]
        cursor = buf.cursor_position
        buf.text = cyc["text"] = text[:start] + new + text[start + cyc["len"]:]
        buf.cursor_position = cursor + len(new) - cyc["len"] if cursor >= start + cyc["len"] else start + len(new)
        cyc["len"] = len(new)

    def spell_hint(self):
        """Toolbar text: the choices after F7, or that F7 has something to fix."""
        try:
            buf = get_app().current_buffer
        except Exception:
            return ""
        cyc = self._spell_cycle
        if cyc and cyc["text"] == buf.text:
            if len(cyc["options"]) == 1:
                return f"no suggestion for {escape(cyc['word'])}"
            return "F7: " + " ".join(f"<b>[{escape(o)}]</b>" if i == cyc["i"] else escape(o)
                                     for i, o in enumerate(cyc["options"]))
        bad = self.speller.mistakes(buf.text, buf.cursor_position) if self.spell_active(buf.text) else []
        return f"F7 fixes: {escape(bad[-1][1])}" if bad else ""

    def cmd_spell(self, arg):
        """/spell [on | off | add <word> | remove <word>]"""
        words = arg.split()
        own = self.settings.get("spell_words", [])
        if words in (["on"], ["off"]):
            self.settings["spell"] = words[0] == "on"
        elif len(words) == 2 and words[0] == "add":
            self.settings["spell_words"] = sorted(set(own) | {words[1].lower()})
        elif len(words) == 2 and words[0] == "remove":
            self.settings["spell_words"] = [w for w in own if w != words[1].lower()]
        elif words:
            info("usage: /spell [on | off | add <word> | remove <word>]")
            return
        if words:
            save_settings(self.settings)
            self.spell_names()
        own = self.settings.get("spell_words", [])
        if not self.speller.load():
            info(f"{YELLOW}no word list on this computer, so no spell check (install the package wamerican)")
            return
        info(f"spell check {'on' if self.settings.get('spell', True) else 'off'}; F7 fixes an underlined word"
             + (f"; your words: {', '.join(own)}" if own else ""))

    def rprompt_text(self):
        try:
            text = get_app().current_buffer.text
        except Exception:
            return ""
        if not text or text.lstrip().startswith("/") or self.admin_key is not None or self.target is None:
            return ""
        used = len(text.encode())
        limit = self.effective_max_bytes()
        if used > limit:
            return HTML(f"<ansired><b>{used}/{limit} B</b></ansired>")
        color = "ansiyellow" if used > limit - 20 else "ansibrightblack"
        return HTML(f"<{color}>{used}/{limit} B</{color}>")

    def toolbar_text(self):
        link = "BLE" if self.link == "Bluetooth" else self.link
        parts = [f"<ansigreen>{link}:ok</ansigreen>" if self.connected
                 else f"<ansired>{link}:disconnected</ansired>"]
        vs = self.voice.state
        if vs == "listening":
            bar = "#" * round(self.voice.level * 10)
            parts.append(f"<ansired>REC [{bar:<10}] speak; pause or press Enter to finish</ansired>")
        elif vs == "transcribing":
            parts.append("<ansiyellow>transcribing...</ansiyellow>")
        elif vs == "loading":
            parts.append("<ansiyellow>loading voice model...</ansiyellow>")
        hint = self.spell_hint()
        if hint:
            parts.insert(1, f"<ansiyellow>{hint}</ansiyellow>")
        adm = self.admin_contact()
        if adm is not None:
            parts.append(f"<ansicyan>admin:{escape(adm['adv_name'])} ({escape(self.route(adm))})</ansicyan>")
        elif self.target is not None:
            kind, val = self.target
            if kind == "ch":
                parts.append(f"#{escape(self.channels.get(val, f'ch{val}').lstrip('#'))}")
            else:
                c = self.dm_contact(val)
                if c:
                    parts.append(f"@{escape(c['adv_name'])} ({escape(self.route(c))})")
        if self.bot_on:
            parts.append("<ansigreen>bot:on</ansigreen>")
        unread_total = sum(self.unread.values())
        if unread_total:
            parts.append(f"<ansiyellow>unread:{unread_total} (/back)</ansiyellow>")
        parts.append("split:on" if self.split_fd is not None else f"show adverts:{escape(self.adverts)}")
        return HTML("  |  ".join(parts))

    def held_as_command(self, line):
        """True (and says so) for what looks like a command missing its "/". The same line
        entered again straight away is meant as a message and goes out."""
        words = line.split()
        if line == self.held_line or len(words) > 4 or words[0].lower() not in COMMAND_WORDS:
            return False
        self.held_line = line
        info(f"{YELLOW}not sent: did you mean /{words[0].lower()}{line[len(words[0]):]} ? "
             "To send it as a message, enter it again (Up, Enter).")
        return True

    async def handle(self, line, typed=True):
        line = line.strip()
        if not line:
            if self.voice.state == "listening":
                self.voice.stop()
            return True
        if line.startswith("/"):
            self.held_line = None
            cmd, _, arg = line.partition(" ")
            arg = arg.strip()
            if cmd in ("/quit", "/q", "/exit"):
                return False
            elif cmd == "/to" and arg:
                c = self.find_contact(arg)
                if c:
                    self.set_target(("dm", c["public_key"]))
                    info(f"chatting with {c['adv_name']} ({CONTACT_TYPES.get(c['type'], '?')}, "
                         f"{self.route(c)})")
            elif cmd == "/ch" and arg:
                idx = self.find_channel(arg)
                if idx is not None:
                    self.set_target(("ch", idx))
                    info(f"chatting on channel {idx}: {self.channels[idx]}")
            elif cmd == "/back":
                self.cmd_back()
            elif cmd == "/contacts":
                self.show_contacts(arg)
            elif cmd == "/channels" and arg.strip():
                await self.cmd_channels(arg)
            elif cmd == "/channels":
                for idx, name in self.channels.items():
                    print(f"   {idx}: {name}")
            elif cmd == "/flood":
                c = self.current_dm_contact()
                if c:
                    await self._reset_contact_path(c)
                else:
                    info("/flood only applies to a contact chat")
            elif cmd == "/heard":
                await self.show_heard(arg)
            elif cmd == "/analyze":
                await self.cmd_analyze(arg)
            elif cmd == "/info" and arg:
                await self.cmd_info(arg)
            elif cmd == "/trace":
                await self.cmd_trace(arg)
            elif cmd == "/bestpath":
                await self.cmd_bestpath(arg)
            elif cmd == "/path":
                await self.cmd_path(arg)
            elif cmd in ("/refresh", "/r"):
                n = await self.fetch_stored()
                info(f"{n} stored message{'s' if n != 1 else ''} fetched" if n else "no stored messages")
            elif cmd == "/find":
                self.cmd_find(arg)
            elif cmd == "/history":
                self.cmd_history(arg)
            elif cmd in ("/showadverts", "/adverts"):    # /adverts: old name
                self.cmd_adverts(arg)
            elif cmd == "/add":
                await self.cmd_add(arg)
            elif cmd == "/observer":
                await self.cmd_observer(arg)
            elif cmd == "/trim":
                await self.cmd_trim(arg)
            elif cmd == "/remove" and arg:
                await self.cmd_remove(arg)
            elif cmd == "/bat" and arg:
                await self.cmd_bat(arg)
            elif cmd == "/health":
                await self.cmd_health(arg)
            elif cmd == "/admin" and arg:
                await self.cmd_admin(arg)
            elif cmd == "/retries":
                self.cmd_retries(arg)
            elif cmd == "/room" and arg:
                await self.cmd_room(arg)
            elif cmd == "/done":
                adm = self.admin_contact()
                if adm is not None:
                    info(f"left admin session on {adm['adv_name']}")
                    self.admin_key = None
                    self.invalidate_ui()
                else:
                    info("not in an admin session")
            elif cmd in ("/manage", "/contact"):
                await self.cmd_manage(arg)
            elif cmd == "/ping" and arg:
                c = self.find_contact(arg)
                if c:
                    await self.ping(c)
            elif cmd == "/telemetry":
                if arg:
                    c = self.find_contact(arg)
                    if c:
                        await self.telemetry(c)
                else:
                    await self.telemetry()
            elif cmd in ("/neighbors", "/neighbours"):
                await self.cmd_neighbors(arg)
            elif cmd == "/altitude":
                await self.cmd_altitude(arg)
            elif cmd == "/gps":
                await self.cmd_repeater_gps(arg)
            elif cmd == "/discover":
                await self.cmd_discover(arg)
            elif cmd == "/location":
                await self.cmd_location(arg)
            elif cmd in ("/companion", "/settings") and arg.lower() in ("key", "private key"):
                await self.cmd_private_key()
            elif cmd in ("/companion", "/settings") and arg.lower().split()[:1] == ["rxgain"]:
                await self.cmd_rxgain(arg.split()[1:])
            elif cmd in ("/companion", "/settings") and arg.lower().split()[:1] == ["gps"]:
                await self.cmd_gps(arg.split()[1:])
            elif cmd in ("/companion", "/settings") and arg.lower().split()[:1] == ["agc"]:
                await self.cmd_agc(arg.split()[1:])
            elif cmd == "/notify":
                self.cmd_notify(arg)
            elif cmd == "/spell":
                self.cmd_spell(arg)
            elif cmd == "/ack":
                self.cmd_ack(arg)
            elif cmd == "/bot":
                self.cmd_bot(arg)
            elif cmd == "/report":
                await self.cmd_report(arg)
            elif cmd == "/trend":
                await self.cmd_trend(arg)
            elif cmd == "/map":
                await self.cmd_map(arg)
            elif cmd == "/update":
                await self.cmd_update(arg)
            elif cmd == "/split":
                await self.cmd_split(arg)
            elif cmd == "/pubkey":
                await self.cmd_pubkey(arg)
            elif cmd == "/version":
                info(f"meshchat {VERSION} ({install_kind()} install); /update checks for a newer one")
            elif cmd == "/advert":
                await self.cmd_advert(arg)
            elif cmd in ("/companion", "/settings"):
                await self.cmd_companion()
            elif cmd in ("/voice", "/."):
                self.cmd_voice(arg)
            elif cmd in ("/help", "/h", "/?") and arg.strip():
                self.cmd_help_search(arg)
            elif cmd in ("/help", "/h", "/?"):
                print(f"{BOLD}meshchat {VERSION}{RESET}  {DIM}(/update for the newest; "
                      f"github.com/{UPDATE_REPO}){RESET}")
                print("\n".join(help_lines(__doc__.split("Usage:")[1].splitlines())))
            else:
                info("unknown command or missing argument; /help for help")
            return True

        byte_len = len(line.encode())
        if self.admin_key is not None:
            if byte_len > MAX_BYTES:
                info(f"{RED}command is {byte_len} bytes; max is {MAX_BYTES}. Not sent.")
                return True
            await self.send_admin(line)
            return True
        if typed and self.held_as_command(line):
            return True
        self.held_line = None
        if self.target is None:
            info("pick a chat first: /to <name> or /ch <n>")
            return True
        limit = self.effective_max_bytes()
        if byte_len > limit:
            info(f"{RED}message is {byte_len} bytes; max here is {limit}. Not sent.")
            return True
        kind, val = self.target
        if kind == "dm":
            c = self.dm_contact(val)
            if not c:
                info("current contact is no longer available")
                return True
            if c.get("type") == 2:
                info("note: repeaters don't take chat messages (use /admin for repeater commands)")
            elif c.get("type") == 3 and val not in self.sessions:
                info("note: log in first with /room so the room accepts your post")
            self.spawn(self.send_dm(c, line))
        else:
            self.spawn(self.send_channel(val, line))
        return True


async def scan_ble_devices(timeout=6):
    """Nearby BLE devices; [] (with a notice) if Bluetooth isn't usable."""
    from bleak import BleakScanner
    try:
        devices = await BleakScanner.discover(timeout=timeout)
    except Exception as e:
        info(f"{RED}Bluetooth scan failed: {e}")
        return []
    return [d for d in devices if d.name or d.address]


async def bt_adapter_state():
    """'ok', 'off', 'blocked', 'none' (no adapter), or 'unknown' (can't tell; just try)."""
    out = await bluetoothctl("show")
    if not out:
        return "unknown"
    if "No default controller" in out or "Controller" not in out:
        return "none"
    if "Powered: yes" in out:
        return "ok"
    try:
        proc = await asyncio.create_subprocess_exec(
            "rfkill", "list", "bluetooth", stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL)
        rf = (await asyncio.wait_for(proc.communicate(), 5))[0].decode(errors="replace")
    except (OSError, asyncio.TimeoutError):
        rf = ""
    return "blocked" if "blocked: yes" in rf else "off"


async def ensure_bluetooth():
    """Wait until the computer's Bluetooth is usable, switching it on if it is off.
    Returns False only if the user gives up (Ctrl+C)."""
    told = None
    while True:
        state = await bt_adapter_state()
        if state in ("ok", "unknown"):
            if told:
                info("Bluetooth is ready")
            return True
        if state in ("off", "blocked"):
            if state == "blocked":
                try:
                    proc = await asyncio.create_subprocess_exec(
                        "rfkill", "unblock", "bluetooth",
                        stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
                    await asyncio.wait_for(proc.wait(), 5)
                except (OSError, asyncio.TimeoutError):
                    pass
            await bluetoothctl("power", "on")
            await asyncio.sleep(1)
            if await bt_adapter_state() == "ok":
                info("Bluetooth was off; switched it on")
                return True
        if told != state:
            told = state
            why = {"none": "no Bluetooth adapter found (plug in a USB Bluetooth adapter, or "
                           "check that Bluetooth is enabled in the BIOS)",
                   "off": "Bluetooth is off and couldn't be switched on (turn it on in "
                          "Bluetooth settings)",
                   "blocked": "Bluetooth is disabled (airplane mode or the wireless switch); "
                              "turn it on in Bluetooth settings"}[state]
            info(f"{YELLOW}{why}. Waiting for Bluetooth... (Ctrl+C to quit)")
        try:
            await asyncio.sleep(3)
        except asyncio.CancelledError:
            return False


async def voice_test(wav_path):
    """--voice-test: check the microphone and speech recognition without a companion."""
    voice = Voice()
    if not await voice.load():
        return
    if wav_path:
        import wave
        import numpy as np
        with wave.open(wav_path) as w:
            rate, ch = w.getframerate(), w.getnchannels()
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).mean(1)
        x = np.interp(np.arange(0, len(x), rate / VOICE_RATE), np.arange(len(x)), x)
        audio = x.astype(np.int16).tobytes()
    else:
        info("say something, then pause...")
        audio = await voice.record(lambda: None)
        if not audio:
            info("didn't hear anything; check the microphone in Sound settings")
            return
    t0 = time.monotonic()
    text = await voice.transcribe(audio)
    info(f"heard: {text!r}  ({len(audio) / (VOICE_RATE * 2):.1f}s of audio, "
         f"recognized in {time.monotonic() - t0:.1f}s)")


async def find_companion():
    """Scan for MeshCore companions; return the address of the one to use, or None."""
    info("looking for a MeshCore companion over Bluetooth...")
    devs = [d for d in await scan_ble_devices(timeout=8)
            if (d.name or "").lower().startswith("meshcore")]
    if not devs:
        info(f"{RED}no MeshCore companion found. Is it switched on, nearby, and not "
             "connected to a phone?")
        return None
    if len(devs) == 1:
        return devs[0].address
    for i, d in enumerate(devs, 1):
        print(f"   {i}. {d.name}   {d.address}")
    try:
        pick = input("Which companion is yours? (number): ").strip()
        return devs[int(pick) - 1].address
    except (ValueError, IndexError, EOFError, KeyboardInterrupt):
        return None


async def bluetoothctl(*args, timeout=6):
    """Run bluetoothctl (BlueZ) and return its output, or "" if it isn't available."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "bluetoothctl", *args, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, stdin=asyncio.subprocess.DEVNULL)
    except OSError:
        return ""
    try:
        out, _ = await asyncio.wait_for(proc.communicate(), timeout)
        return out.decode(errors="replace")
    except asyncio.TimeoutError:
        proc.kill()
        return ""


async def bt_mac_for(address):
    """The Bluetooth MAC for an address or (part of) a device name, from BlueZ's device list."""
    import re
    if re.fullmatch(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", address or ""):
        return address.upper()
    for line in (await bluetoothctl("devices")).splitlines():
        m = re.search(r"Device ((?:[0-9A-F]{2}:){5}[0-9A-F]{2}) (.*)", line)
        if m and address and address.lower() in m.group(2).lower():
            return m.group(1)
    return None


async def bt_is_paired(mac):
    """True/False from BlueZ, or None if it can't tell (unknown device, no bluetoothctl)."""
    out = await bluetoothctl("info", mac) if mac else ""
    if "Paired: yes" in out:
        return True
    if "Paired: no" in out:
        return False
    return None


def bt_pair_blocking(mac, pin):
    """Pair with a companion using its PIN, by driving bluetoothctl as its pairing agent.
    Returns (ok, message). Runs in a thread (it blocks for up to ~45 s)."""
    import pty
    import re
    import select
    try:
        pid, fd = pty.fork()
    except OSError as e:
        return False, str(e)
    if pid == 0:
        try:
            os.execvp("bluetoothctl", ["bluetoothctl"])
        finally:
            os._exit(127)
    buf = ""

    def read(seconds):
        nonlocal buf
        end = time.time() + seconds
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.2)
            if r:
                try:
                    buf += os.read(fd, 4096).decode(errors="replace")
                except OSError:
                    return

    def send(line, wait=1.0):
        os.write(fd, (line + "\n").encode())
        read(wait)

    def clean():
        return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\r", "", buf)

    try:
        read(1)
        send("agent off")
        send("agent KeyboardDisplay")
        send("default-agent")
        send("scan le", 5)                 # the device must be seen before pairing
        buf = ""
        send(f"pair {mac}", 0.5)
        answered, result = False, None
        end = time.time() + 40
        while time.time() < end and result is None:
            read(0.5)
            text = clean()
            if not answered and re.search(r"Enter (passkey|PIN)", text):
                os.write(fd, (str(pin) + "\n").encode())
                answered = True
            elif not answered and re.search(r"Confirm passkey", text):
                os.write(fd, b"yes\n")
                answered = True
            if "Pairing successful" in text or "AlreadyExists" in text:
                result = (True, "paired")
            elif "Failed to pair" in text:
                why = re.search(r"Failed to pair: (\S+)", text)
                result = (False, why.group(1) if why else "failed")
        if result is None:
            result = (False, "timed out")
        if result[0]:
            send(f"trust {mac}")
        send("scan off")
        send("quit", 0.5)
        return result
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            os.waitpid(pid, 0)
        except ChildProcessError:
            pass


async def pair_companion(mac, pin=None):
    """Pair with the companion, asking for the PIN shown on its screen if none was given."""
    attempts = 1 if pin else 3
    for _ in range(attempts):
        if not pin:
            try:
                pin = (await asyncio.to_thread(
                    input, f"PIN shown on the companion's screen (Enter for 123456): ")).strip()
            except (EOFError, KeyboardInterrupt):
                return False
            pin = pin or "123456"
        if not pin.isdigit():
            info(f"{RED}the PIN is a number, e.g. 123456")
            pin = None
            continue
        info(f"pairing with {mac}...")
        ok, why = await asyncio.to_thread(bt_pair_blocking, mac, pin)
        if ok:
            info("paired")
            return True
        hint = " (wrong PIN?)" if "Authentication" in why else ""
        info(f"{RED}pairing failed: {why}{hint}")
        pin = None
    return False


async def scan_for_mac(address, timeout=10):
    """Scan for a device by address or (part of) its name; return its MAC or None."""
    from bleak import BleakScanner
    want = (address or "").lower()
    try:
        d = await BleakScanner.find_device_by_filter(
            lambda d, _: d.address.lower() == want or want in (d.name or "").lower(),
            timeout=timeout)
    except Exception:
        return None
    return d.address.upper() if d else None


_instance_lock = None


def take_instance_lock():
    """Windows has no /proc to look through: hold a lock on a file instead. False if another
    meshchat holds it; the system releases it when a program ends."""
    global _instance_lock
    if _instance_lock is None:
        import msvcrt
        os.makedirs(CONFIG_DIR, exist_ok=True)
        f = open(os.path.join(CONFIG_DIR, "lock"), "a")
        try:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            f.close()
            return False
        _instance_lock = f
    return True


def other_meshchat_running():
    """True if another meshchat process is running (it may be using the companion's link)."""
    if sys.platform == "win32":
        return not take_instance_lock()
    me = {os.getpid()}
    if FROZEN:                       # the packaged program runs as a child of its own launcher
        me.add(os.getppid())
    try:
        pids = [int(p) for p in os.listdir("/proc") if p.isdigit()]
    except OSError:
        return False
    for pid in pids:
        if pid in me:
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                args = f.read().split(b"\0")
        except OSError:
            continue
        # the packaged program, or python running a meshchat script (not an editor or pager)
        names = [os.path.basename(a.decode(errors="replace")) for a in args[:2]]
        if names and names[0] == "meshchat":
            return True
        if len(names) > 1 and names[0].startswith("python") and names[1] in ("meshchat", "meshchat.py", "meshchat_gui.py"):
            return True
    return False


async def bt_release(mac):
    """If BlueZ still holds a link to the companion that no program is using (e.g. after
    meshchat was killed), drop it so the next connection works. True if it dropped one.
    Never drops it while another meshchat is running: that one may be using it."""
    if not mac or other_meshchat_running():
        return False
    if "Connected: yes" not in await bluetoothctl("info", mac):
        return False
    await bluetoothctl("disconnect", mac)
    await asyncio.sleep(1)
    return True


async def connect(address):
    """Connect directly; if that fails, clear a leftover Bluetooth link or scan for the
    device (by address or name), then retry."""
    if other_meshchat_running():
        info(f"{YELLOW}another meshchat is already running; it may be connected to this companion "
             "(a companion accepts one connection). Quit it first.")
        return None
    if await bt_release(await bt_mac_for(address)):   # leftover link from a killed run
        info("cleared a leftover Bluetooth connection to the companion")
    try:
        return await MeshCore.create_ble(address, only_error=True, auto_reconnect=True)
    except Exception:
        pass
    if await bt_release(await bt_mac_for(address)):
        info("cleared a leftover Bluetooth connection to the companion; retrying...")
        try:
            return await MeshCore.create_ble(address, only_error=True, auto_reconnect=True)
        except Exception:
            pass
    from bleak import BleakScanner
    want = address.lower()
    try:
        device = await BleakScanner.find_device_by_filter(
            lambda d, _: d.address.lower() == want or want in (d.name or "").lower(), timeout=10)
    except Exception as e:
        info(f"{RED}Bluetooth scan failed: {e}")
        return None
    if device is None:
        return None
    try:
        return await MeshCore.create_ble(device=device, only_error=True, auto_reconnect=True)
    except Exception:
        return None


def parse_args(argv):
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("address", nargs="?")
    p.add_argument("--scan", action="store_true")
    p.add_argument("--log", dest="log_file")
    p.add_argument("--no-log", action="store_true")
    p.add_argument("--voice-test", nargs="?", const="", metavar="WAV")
    p.add_argument("--pin", help="PIN for pairing with the companion")
    p.add_argument("-h", "--help", action="store_true")
    p.add_argument("--version", action="store_true")
    return p.parse_args(argv)


# ---------- USB ----------
def is_usb_address(address):
    """True for "usb" (find the port) or a serial port path such as /dev/ttyACM0."""
    return (address or "").lower() == "usb" or (address or "").startswith("/dev/")


def usb_ports():
    """Serial ports of USB devices, by their stable names where the system has them."""
    import glob
    return sorted(glob.glob("/dev/serial/by-id/*")) or sorted(
        glob.glob("/dev/ttyACM*") + glob.glob("/dev/ttyUSB*"))


async def wait_for_usb(address):
    """The serial port to use, waiting until the companion is plugged in and may be opened.
    None if it can't be chosen (several devices) or the user gives up (Ctrl+C)."""
    told = None
    while True:
        ports = usb_ports() if address.lower() == "usb" else \
            [address] if os.path.exists(address) else []
        if len(ports) > 1:
            info(f"{RED}several USB serial devices; start meshchat with the companion's port:")
            for port in ports:
                print(f"   meshchat {port}")
            return None
        if ports and os.access(ports[0], os.R_OK | os.W_OK):
            return ports[0]
        why = "no permission to use " + ports[0] + " (run: sudo usermod -aG dialout $USER, then " \
              "log out and in)" if ports else "no companion found on USB; plug it in"
        if why != told:
            told = why
            info(f"{YELLOW}{why}. Waiting... (Ctrl+C to quit)")
        try:
            await asyncio.sleep(3)
        except asyncio.CancelledError:
            return None


async def connect_usb(port):
    """Connect over USB. If the link drops, the library retries every second, for good."""
    try:
        return await MeshCore.create_serial(port, only_error=True, auto_reconnect=True,
                                            max_reconnect_attempts=10**9)
    except Exception as e:
        info(f"{RED}could not open {port}: {e}")
        return None


def report_usb_loss(mc, chat):
    """Tell the chat as soon as the USB link drops; while it is retrying, the library
    itself reports only the reconnection."""
    manager = mc.connection_manager

    async def lost(reason="unknown"):
        was_up = manager.is_connected
        await manager.handle_disconnect(reason)
        if was_up and not manager.is_connected:
            await chat.on_disconnected(None)

    manager.connection.set_disconnect_callback(lost)


async def main():
    args = parse_args(sys.argv[1:])
    if args.help:
        print("\n".join(help_lines(__doc__.splitlines())))
        return
    if args.version:
        print(f"meshchat {VERSION}")
        return
    if args.scan:
        if not await ensure_bluetooth():
            return
        info("scanning for Bluetooth devices...")
        devs = await scan_ble_devices()
        if not devs:
            info("no Bluetooth devices found")
            return
        for d in sorted(devs, key=lambda x: (x.name or "~").lower()):
            print(f"   {d.address}   {d.name or '(unnamed)'}")
        return

    if args.voice_test is not None:
        await voice_test(args.voice_test)
        return

    settings = load_settings()
    address = args.address or settings.get("address") or DEFAULT_ADDRESS
    usb = is_usb_address(address)
    if not usb and not await ensure_bluetooth():
        return
    if not address:
        address = await find_companion()
        if not address:
            return
    log_file = None if args.no_log else (args.log_file or settings.get("log_file") or DEFAULT_LOG_FILE)

    mac = None
    if usb:
        if other_meshchat_running():
            info(f"{RED}another meshchat is already running; quit it first")
            return
        port = await wait_for_usb(address)
        if not port:
            return
        info(f"connecting to {port} over USB...")
        mc = await connect_usb(port)
        if mc is None:
            info(f"{RED}no answer. Does the companion have the USB companion firmware?")
            return
    else:
        mac = await bt_mac_for(address)
        if mac is None:                            # never seen by this computer: look for it
            mac = await scan_for_mac(address)
        if mac and await bt_is_paired(mac) is False:
            info(f"{address} isn't paired with this computer yet")
            if not await pair_companion(mac, args.pin):
                info(f"{RED}not paired; can't connect. Run meshchat again to retry.")
                return
        info(f"connecting to {address} over Bluetooth...")
        mc = await connect(address)
        if mc is None:
            info(f"{RED}could not connect. Is your phone still connected to the companion? "
                 "(Try --scan to list nearby BLE devices.)")
            return
    chat = None
    try:
        mac = mac or (None if usb else await bt_mac_for(address))
        if not args.address and not settings.get("address"):
            settings["address"] = address          # remember the companion for next time
            save_settings(settings)
        chat = Chat(mc, log_file=log_file)
        if usb:
            chat.link = "USB"
            report_usb_loss(mc, chat)
        await chat.load()
        chat.log_session("started")
        await chat.sync_clock()
        chat.spawn(chat.check_update())             # once a day: is a newer version published?
        chat.spawn(chat.companion_battery_logger())  # companion battery every 15 min, for /trend
        chat.spawn(chat.auto_health_loop())          # repeaters after dark and before dawn
        chat.spawn(chat.voice.load(quiet=True))     # get the voice model ready in the background
        info(f"meshchat {VERSION}, connected to {mc.self_info.get('name', '?')}: {len(mc.contacts)} contacts, "
             f"{len(chat.channels)} channels. /help for commands, Tab to complete.")
        if not chat.restore_target() and 0 in chat.channels:
            chat.set_target(("ch", 0))

        from prompt_toolkit.key_binding import KeyBindings
        kb = KeyBindings()

        @kb.add("c-space")
        @kb.add("f2")
        def _(event):
            chat.voice_toggle()

        @kb.add("c-f")
        def _(event):
            chat.find_key(event.current_buffer)

        session = PromptSession(
            key_bindings=kb,
            completer=ChatCompleter(chat),
            complete_while_typing=False,
            history=SafeFileHistory(HISTORY_FILE, chat),
            lexer=spell_lexer(chat),
            rprompt=chat.rprompt_text,
            bottom_toolbar=chat.toolbar_text,
        )
        @kb.add("f7")
        def _(event):
            chat.spell_names()
            chat.spell_fix(event.current_buffer)

        chat.prompt_session = session
        chat.spell_names()
        with patch_stdout(raw=True):
            while True:
                try:
                    draft, chat.find_draft = chat.find_draft, ""        # typed before Ctrl+F
                    line = await session.prompt_async(chat.prompt_text, default=draft)
                except (EOFError, KeyboardInterrupt):
                    break
                try:
                    if not await chat.handle(line):
                        break
                except Exception as e:
                    info(f"{RED}error: {type(e).__name__}: {e}")
    finally:
        # Each step gets a few seconds; a stuck Bluetooth call must not block exiting.
        if chat:
            chat.log_session("stopped")
        steps = ([chat.shutdown()] if chat else []) + [mc.stop_auto_message_fetching(), mc.disconnect()]
        for step in steps:
            await bounded(step, 3)
        await bounded(bt_release(mac), 8)     # make sure the link is really gone
        print("disconnected.")
        err = sys.exc_info()[1]
        if err is not None and not isinstance(err, (KeyboardInterrupt, asyncio.CancelledError)):
            import traceback
            traceback.print_exc()
            quit_now(1)
        quit_now()


async def bounded(coro, seconds):
    """Run coro for at most `seconds`; give up on it (without waiting) after that."""
    task = asyncio.ensure_future(coro)
    try:
        done, _ = await asyncio.wait({task}, timeout=seconds)
    except BaseException:
        task.cancel()
        raise
    if not done:
        task.cancel()
    elif not task.cancelled():
        task.exception()            # mark any error as seen; we're exiting anyway


def quit_now(code=0):
    """Exit immediately. Normal interpreter shutdown can wait forever on Bluetooth or
    speech-recognition threads; everything meshchat saves is already on disk."""
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    finally:
        os._exit(code)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
    quit_now()
