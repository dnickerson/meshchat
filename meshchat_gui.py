#!/usr/bin/env python3
"""meshchat_gui - a window for meshchat, on Linux and Windows.

Usage:  meshchat_gui.py [serial port, e.g. COM5 or /dev/ttyACM0 | Bluetooth address or name]

Keep it in the same folder as meshchat.py: all messaging, the bot, the chat log and the
settings are meshchat's. Without an argument it asks where the companion is.
"""
import asyncio
import os
import re
import sys
import tkinter as tk
from tkinter import ttk

import meshchat
from meshchat import Chat, MeshCore, CONTACT_TYPES

ANSI = re.compile(r"\x1b\[([0-9;]*)m")
COLORS = {"31": "#c62828", "32": "#2e7d32", "33": "#a66300", "34": "#1565c0",
          "35": "#8e24aa", "36": "#00838f"}
MAX_LINES = 2000
NOT_HERE = {"/spell": "spell check works only in the terminal version",
            "/split": "the window has its own chat list, so there is no split pane",
            "/update": "update the window version by replacing meshchat.py and meshchat_gui.py"}


def serial_ports():
    """(port, description) of the USB serial devices, on any system."""
    from serial.tools import list_ports
    return [(p.device, p.description) for p in sorted(list_ports.comports()) if p.vid is not None]


def is_port(address):
    return address.startswith("/dev/") or re.fullmatch(r"(?i)COM\d+", address) is not None


class GuiChat(Chat):
    """meshchat's Chat with its terminal output and prompts sent to the window."""

    def __init__(self, mc, app, log_file):
        self.app = app
        super().__init__(mc, log_file=log_file)

    def invalidate_ui(self):
        self.app.dirty = True

    def set_target(self, new_target):
        super().set_target(new_target)
        self.app.show_view()

    def show_message(self, target, text):
        self.app.add(target, text)

    def side(self, text):
        """Adverts, paths and battery readings go to the Activity view."""
        self.app.add(None, text)
        return True

    async def send_dm(self, contact, text):
        self.app.add(("dm", contact["public_key"]), self.mine(text))
        return await super().send_dm(contact, text)

    def show_sent(self, target, text, who):
        pass                                            # send_dm and send_channel show every message

    async def send_channel(self, idx, text):
        self.app.add(("ch", idx), self.mine(text))
        await super().send_channel(idx, text)

    @staticmethod
    def mine(text):
        return f"{meshchat.DIM}{meshchat.stamp()}{meshchat.RESET} {meshchat.BOLD}me{meshchat.RESET}: {text}"

    async def ask(self, question, is_password=False):
        answer = await self.app.dialog(question, secret=is_password)
        if answer is None:
            raise EOFError
        return answer

    async def _confirm(self, question):
        return await self.app.dialog(re.sub(r"(?i)[(\[]y/n[)\]]", "", question).strip(), yes_no=True) == "y"

    async def _prompt_password(self, label):
        return await self.app.dialog(label, secret=True)

    async def copy_text(self, text):
        self.app.root.clipboard_clear()
        self.app.root.clipboard_append(text)
        return True

    async def _notify(self, title, body):
        if sys.platform == "win32":
            if self.notify_sound:
                self.app.root.bell()
            return
        await super()._notify(title, body)


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("meshchat")
        self.root.geometry("960x620")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.chat = None
        self.closing = False
        self.dirty = False
        self.buffers = {}          # target (None = Activity) -> lines with ANSI colours
        self.rows = []             # targets of the chat list, in order
        self.shown_rows = None
        self.sent, self.sent_at = [], 0
        # Tk 8.6 on Linux can crash on colour emoji
        self.plain = sys.platform.startswith("linux") and tk.TkVersion < 8.7
        self.build()

    def safe(self, text):
        return re.sub(r"[^\x00-\uffff]", "\u25a1", text) if self.plain else text

    # ---------- layout ----------
    def build(self):
        bar = ttk.Frame(self.root, padding=(6, 4))
        bar.pack(fill="x")
        for label, command in (("Advert", "/advert"), ("Advert (flood)", "/advert flood"),
                               ("My public key", "/pubkey"), ("Help", "/help")):
            ttk.Button(bar, text=label, command=lambda c=command: self.run(c)).pack(side="left", padx=2)
        self.status = ttk.Label(bar, text="not connected")
        self.status.pack(side="right")

        panes = ttk.PanedWindow(self.root, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        left = ttk.Frame(panes)
        ttk.Label(left, text="Search contacts").pack(anchor="w")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: setattr(self, "dirty", True))
        ttk.Entry(left, textvariable=self.search).pack(fill="x", pady=(0, 4))
        self.list = tk.Listbox(left, width=30, activestyle="none", exportselection=False)
        self.list.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(left, command=self.list.yview)
        scroll.pack(side="left", fill="y")
        self.list.configure(yscrollcommand=scroll.set)
        self.list.bind("<<ListboxSelect>>", self.pick)
        panes.add(left, weight=0)

        right = ttk.Frame(panes)
        bottom = ttk.Frame(right)
        bottom.pack(side="bottom", fill="x", pady=(4, 0))
        self.prompt = ttk.Label(bottom, text=">")
        self.prompt.pack(side="left")
        self.count = ttk.Label(bottom, text="", width=9, anchor="e")
        send = ttk.Button(bottom, text="Send", command=self.submit)
        send.pack(side="right")
        self.count.pack(side="right", padx=4)
        self.line = tk.StringVar()
        self.line.trace_add("write", lambda *_: self.count_bytes())
        self.entry = ttk.Entry(bottom, textvariable=self.line)
        self.entry.pack(side="left", fill="x", expand=True, padx=4)
        self.entry.bind("<Return>", lambda _: self.submit())
        self.entry.bind("<Up>", lambda _: self.recall(-1))
        self.entry.bind("<Down>", lambda _: self.recall(1))
        self.view = tk.Text(right, wrap="word", state="disabled", padx=6, pady=4)
        self.view.pack(side="left", fill="both", expand=True)
        vscroll = ttk.Scrollbar(right, command=self.view.yview)
        vscroll.pack(side="left", fill="y")
        self.view.configure(yscrollcommand=vscroll.set)
        for code, color in COLORS.items():
            self.view.tag_configure(code, foreground=color)
        self.view.tag_configure("2", foreground="#777777")
        self.view.tag_configure("1", font="TkHeadingFont")
        panes.add(right, weight=1)

        self.find_bar = ttk.Frame(right)
        self.find_text = tk.StringVar()
        self.find_text.trace_add("write", lambda *_: self.find())
        ttk.Label(self.find_bar, text="Find").pack(side="left")
        self.find_entry = ttk.Entry(self.find_bar, textvariable=self.find_text)
        self.find_entry.pack(side="left", fill="x", expand=True, padx=4)
        self.find_count = ttk.Label(self.find_bar, text="", width=12)
        self.find_count.pack(side="left")
        for label, step in (("Older", -1), ("Newer", 1)):
            ttk.Button(self.find_bar, text=label, width=6, command=lambda s=step: self.find(s)).pack(side="left")
        ttk.Button(self.find_bar, text="Close", width=6, command=self.find_close).pack(side="left")
        self.find_entry.bind("<Return>", lambda _: self.find(-1))
        self.find_entry.bind("<Shift-Return>", lambda _: self.find(1))
        self.find_entry.bind("<Escape>", lambda _: self.find_close())
        self.root.bind_all("<Control-f>", self.find_open)
        self.root.bind_all("<Control-F>", self.find_open)          # with Caps Lock on
        self.view.tag_configure("found", background="#fff176")
        self.view.tag_configure("found_here", background="#ff9800")

    # ---------- find (Ctrl+F) ----------
    def find_open(self, _event=None):
        self.find_bar.pack(side="top", fill="x", pady=(0, 4), before=self.view)
        self.find_entry.focus_set()
        self.find_entry.selection_range(0, "end")
        self.find()
        return "break"

    def find_close(self):
        self.find_bar.pack_forget()
        for tag in ("found", "found_here"):
            self.view.tag_remove(tag, "1.0", "end")
        self.entry.focus_set()

    def find(self, step=0):
        """Mark every match in the open chat; step -1/1 goes to the next older/newer one."""
        here = self.view.tag_ranges("found_here")
        for tag in ("found", "found_here"):
            self.view.tag_remove(tag, "1.0", "end")
        text, hits, at = self.find_text.get(), [], "1.0"
        size = tk.IntVar()
        while text:
            at = self.view.search(text, at, stopindex="end", nocase=True, count=size)
            if not at or not size.get():
                break
            end = f"{at}+{size.get()}c"
            self.view.tag_add("found", at, end)
            hits.append((at, end))
            at = self.view.index(end)
        if not hits:
            self.find_count.configure(text="no match" if text else "")
            return
        i = len(hits) - 1                                # start at the newest
        if step and here:
            old = [n for n, (a, _) in enumerate(hits) if self.view.compare(a, "==", here[0])]
            i = (old[0] + step) % len(hits) if old else i
        self.view.tag_add("found_here", *hits[i])
        self.view.see(hits[i][0])
        self.find_count.configure(text=f"{i + 1} of {len(hits)}")

    # ---------- message views ----------
    def buffer(self, target):
        if target not in self.buffers:
            old = []
            if target is not None and self.chat:       # start with what the chat log has
                old = [f"{meshchat.DIM}{ln}{meshchat.RESET}" for ln in
                       self.chat.recent_log_lines(target, 50)]
            self.buffers[target] = old
        return self.buffers[target]

    def add(self, target, text):
        lines = self.buffer(target)
        lines.append(text)
        del lines[:-MAX_LINES]
        if self.chat is None or target == self.chat.target:
            self.insert(text)

    def output(self, text):
        """meshchat's print(): shown in the open view, and kept in Activity."""
        current = self.chat.target if self.chat else None
        self.add(current, text)
        if current is not None:
            self.add(None, text)

    def insert(self, text):
        at_end = self.view.yview()[1] > 0.99
        self.view.configure(state="normal")
        tags = []
        for i, part in enumerate(ANSI.split(self.safe(meshchat.clean_screen(text)))):
            if i % 2:
                for code in part.split(";"):
                    tags = [] if code in ("", "0") else tags + [code]
            elif part:
                self.view.insert("end", part, tuple(tags))
        self.view.insert("end", "\n")
        extra = int(self.view.index("end-1c").split(".")[0]) - MAX_LINES
        if extra > 0:
            self.view.delete("1.0", f"{extra + 1}.0")
        self.view.configure(state="disabled")
        if at_end:
            self.view.see("end")

    def show_view(self):
        self.view.configure(state="normal")
        self.view.delete("1.0", "end")
        self.view.configure(state="disabled")
        for text in self.buffer(self.chat.target):
            self.insert(text)
        self.view.see("end")
        self.dirty = True

    # ---------- chat list and status ----------
    def chat_rows(self):
        """(target, label): Activity, channels, then contacts with something going on; a
        search lists every contact that matches."""
        chat = self.chat
        rows = [(None, "Activity (adverts, notices)")]
        rows += [(("ch", i), name if name.startswith("#") else f"# {name}")
                 for i, name in sorted(chat.channels.items())]
        query = self.search.get().strip().lower()
        recent = {t[1] for t in list(self.buffers) + list(chat.unread) + [chat.target]
                  if t and t[0] == "dm"}
        contacts = [c for c in chat.mc.contacts.values()
                    if (query in c["adv_name"].lower() if query else c["public_key"] in recent)]
        for c in sorted(contacts, key=lambda c: c["adv_name"].lower()):
            kind = CONTACT_TYPES.get(c.get("type"), "?")
            rows.append((("dm", c["public_key"]),
                         c["adv_name"] + ("" if kind == "chat" else f"  ({kind})")))
        out = []
        for target, label in rows:
            unread = chat.unread.get(target, 0) if target else 0
            out.append((target, self.safe(label) + (f"  [{unread}]" if unread else "")))
        return out

    def refresh(self):
        self.dirty = False
        chat = self.chat
        if chat is None:
            return
        rows = self.chat_rows()
        if rows != self.shown_rows:
            top = self.list.yview()[0]
            self.shown_rows, self.rows = rows, [t for t, _ in rows]
            self.list.delete(0, "end")
            for _, label in rows:
                self.list.insert("end", label)
            self.list.yview_moveto(top)
        self.list.selection_clear(0, "end")
        if chat.target in self.rows:
            self.list.selection_set(self.rows.index(chat.target))
        name = (chat.mc.self_info or {}).get("name", "?")
        state = "connected" if chat.connected else "DISCONNECTED"
        self.status.configure(text=self.safe(f"{name}: {chat.link} {state}" + ("  |  bot on" if chat.bot_on else "")))
        self.prompt.configure(text=self.safe(chat.prompt_text()) if chat.target or chat.admin_key
                              else "commands >")
        self.count_bytes()

    def pick(self, _event):
        chosen = self.list.curselection()
        if not chosen or not self.chat or self.rows[chosen[0]] == self.chat.target:
            return
        target = self.rows[chosen[0]]
        self.chat.set_target(target)
        c = self.chat.current_dm_contact()
        if c and c.get("type") == 3 and c["public_key"] not in self.chat.sessions:
            self.chat.spawn(self.chat.rejoin_room(c))
        self.entry.focus_set()

    def count_bytes(self):
        text, chat = self.line.get(), self.chat
        if not chat or not text or text.startswith("/") or chat.admin_key or chat.target is None:
            self.count.configure(text="")
            return
        used, limit = len(text.encode()), chat.effective_max_bytes()
        self.count.configure(text=f"{used}/{limit} B", foreground="#c62828" if used > limit else "#777777")

    # ---------- input ----------
    def submit(self):
        line = self.line.get().strip()
        if line and self.chat:
            self.line.set("")
            if not line.startswith(("/admin ", "/room ")):      # may hold a password
                self.sent.append(line)
            self.sent_at = len(self.sent)
            self.run(line)

    def recall(self, step):
        self.sent_at = max(0, min(len(self.sent), self.sent_at + step))
        self.line.set(self.sent[self.sent_at] if self.sent_at < len(self.sent) else "")
        self.entry.icursor("end")
        return "break"

    def run(self, line):
        if self.chat:
            self.chat.spawn(self.handle(line))

    async def handle(self, line):
        command = line.split()[0].lower()
        if command in NOT_HERE:
            meshchat.info(NOT_HERE[command])
            return
        try:
            if not await self.chat.handle(line):
                self.close()
        except Exception as e:
            meshchat.info(f"{meshchat.RED}error: {type(e).__name__}: {e}")

    # ---------- dialogs (they don't stop the radio link while open) ----------
    async def dialog(self, question, secret=False, yes_no=False):
        """The text typed ("y" for Yes), or None if cancelled."""
        done = asyncio.get_running_loop().create_future()
        win = tk.Toplevel(self.root)
        win.title("meshchat")
        win.transient(self.root)
        ttk.Label(win, text=self.safe(ANSI.sub("", question)), wraplength=420, padding=10).pack()
        value = tk.StringVar()

        def finish(result):
            if not done.done():
                done.set_result(result)
            win.destroy()

        buttons = ttk.Frame(win, padding=10)
        if yes_no:
            ttk.Button(buttons, text="Yes", command=lambda: finish("y")).pack(side="left", padx=4)
            ttk.Button(buttons, text="No", command=lambda: finish(None)).pack(side="left", padx=4)
        else:
            entry = ttk.Entry(win, textvariable=value, show="*" if secret else "", width=40)
            entry.pack(padx=10)
            entry.focus_set()
            entry.bind("<Return>", lambda _: finish(value.get()))
            ttk.Button(buttons, text="OK", command=lambda: finish(value.get())).pack(side="left", padx=4)
            ttk.Button(buttons, text="Cancel", command=lambda: finish(None)).pack(side="left", padx=4)
        buttons.pack()
        win.protocol("WM_DELETE_WINDOW", lambda: finish(None))
        win.bind("<Escape>", lambda _: finish(None))
        return await done

    async def choose_device(self, last):
        """The serial port or Bluetooth address to connect to, or None to quit."""
        done = asyncio.get_running_loop().create_future()
        win = tk.Toplevel(self.root)
        win.title("Connect to your companion")
        win.transient(self.root)
        ttk.Label(win, text="USB serial port, or Bluetooth address / name:", padding=10).pack()
        ports = serial_ports()
        value = tk.StringVar(value=last or (ports[0][0] if ports else ""))
        box = ttk.Combobox(win, textvariable=value, values=[p for p, _ in ports], width=44)
        box.pack(padx=10)
        ttk.Label(win, text=self.safe("\n".join(f"{p}: {d}" for p, d in ports)) or "no USB serial device found",
                  padding=10).pack()

        def finish(result):
            if not done.done():
                done.set_result(result)
            win.destroy()

        buttons = ttk.Frame(win, padding=10)
        ttk.Button(buttons, text="Connect", command=lambda: finish(value.get().strip())).pack(side="left", padx=4)
        ttk.Button(buttons, text="Quit", command=lambda: finish(None)).pack(side="left", padx=4)
        buttons.pack()
        box.bind("<Return>", lambda _: finish(value.get().strip()))
        win.protocol("WM_DELETE_WINDOW", lambda: finish(None))
        return await done

    # ---------- connection ----------
    async def connect(self, address):
        """A connected MeshCore, or None after saying why not."""
        if meshchat.other_meshchat_running():
            meshchat.info("meshchat is already running on this computer; quit it first "
                          "(the radio takes one program at a time)")
            return None
        meshchat.info(f"connecting to {address}...")
        if is_port(address):
            return await meshchat.connect_usb(address)
        try:
            if sys.platform.startswith("linux"):
                return await meshchat.connect(address)       # pair it with meshchat the first time
            from bleak import BleakScanner
            want = address.lower()
            device = await BleakScanner.find_device_by_filter(
                lambda d, _: d.address.lower() == want or want in (d.name or "").lower(), timeout=10)
            if device is None:
                meshchat.info("no Bluetooth device by that address or name")
                return None
            return await MeshCore.create_ble(device=device, only_error=True, auto_reconnect=True)
        except Exception as e:
            meshchat.info(f"Bluetooth: {e}")
            return None

    async def start(self, address):
        settings = meshchat.load_settings()
        mc = None
        while mc is None:
            address = address or await self.choose_device(settings.get("gui_address"))
            if not address:
                self.close()
                return
            mc = await self.connect(address)
            if mc is None:
                meshchat.info(f"could not connect to {address}")
                address = None
        settings["gui_address"] = self.address = address
        meshchat.save_settings(settings)
        log_file = settings.get("log_file") or meshchat.DEFAULT_LOG_FILE
        self.mc = mc
        chat = GuiChat(mc, self, log_file)
        if is_port(address):
            chat.link = "USB"
            meshchat.report_usb_loss(mc, chat)
        self.buffers.clear()
        self.chat = chat
        await chat.load()
        chat.log_session("started")
        await chat.sync_clock()
        chat.spawn(chat.companion_battery_logger())
        chat.spawn(chat.auto_health_loop())
        meshchat.info(f"meshchat {meshchat.VERSION}, connected to {mc.self_info.get('name', '?')}: "
                      f"{len(mc.contacts)} contacts, {len(chat.channels)} channels")
        if not chat.restore_target() and 0 in chat.channels:
            chat.set_target(("ch", 0))
        self.show_view()
        self.entry.focus_set()

    # ---------- running ----------
    def close(self):
        self.closing = True

    async def main(self, address):
        meshchat.print = lambda *a, **k: self.output(k.get("sep", " ").join(str(x) for x in a))
        self.mc = None
        starting = asyncio.create_task(self.start(address))
        ticks = 0
        while not self.closing:
            ticks += 1
            if self.dirty or ticks % 30 == 0:
                self.refresh()
            self.root.update()
            if starting.done() and starting.exception():
                raise starting.exception()
            await asyncio.sleep(0.03)
        starting.cancel()
        self.root.withdraw()
        if self.chat:
            self.chat.log_session("stopped")
        steps = [self.chat.shutdown()] if self.chat else []
        if self.mc:
            steps += [self.mc.stop_auto_message_fetching(), self.mc.disconnect()]
        for step in steps:
            await meshchat.bounded(step, 3)
        address = getattr(self, "address", None)
        if self.mc and address and not is_port(address) and sys.platform.startswith("linux"):
            mac = await meshchat.bt_mac_for(address)
            await meshchat.bounded(meshchat.bt_release(mac), 8)     # make sure the link is gone


def main():
    app = App()
    try:
        asyncio.run(app.main(sys.argv[1] if len(sys.argv) > 1 else None))
    except KeyboardInterrupt:
        pass
    except Exception:
        import traceback
        traceback.print_exc()
        os._exit(1)
    os._exit(0)          # a stuck Bluetooth thread must not keep the window's process alive


if __name__ == "__main__":
    main()
