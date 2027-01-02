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


class MessageBox(tk.Text):
    """A message entry that grows with its text, up to MOST lines. Enter sends."""
    MOST = 8

    def __init__(self, parent, changed, submit, recall):
        super().__init__(parent, height=1, width=20, wrap="word", font="TkTextFont", padx=4, pady=3, undo=True)
        self.changed = changed
        self.bind("<<Modified>>", self.modified)
        self.bind("<Configure>", lambda _: self.grow())
        for key in ("<Return>", "<KP_Enter>"):
            self.bind(key, lambda _: submit() or "break")
        self.bind("<Tab>", lambda e: e.widget.tk_focusNext().focus_set() or "break")
        # Up and Down recall sent lines, but inside a long text they first move through it
        self.bind("<Up>", lambda _: recall(-1) if self.lines("1.0", "insert") == 0 else None)
        self.bind("<Down>", lambda _: recall(1) if self.lines("insert", "end-1c") == 0 else None)

    def lines(self, start, end):
        """Line breaks on the screen between two places, wrapped lines included."""
        n = self.count(start, end, "displaylines")
        return (n[0] if isinstance(n, tuple) else n) or 0

    def modified(self, _event):
        if self.edit_modified():
            self.edit_modified(False)
            self.grow()
            self.changed()

    def grow(self):
        want = min(self.MOST, self.lines("1.0", "end-1c") + 1)
        if want != int(self.cget("height")):
            self.configure(height=want)
            self.see("insert")

    def text(self):
        return self.get("1.0", "end-1c")

    def set(self, text):
        self.delete("1.0", "end")
        self.insert("1.0", text)
        self.mark_set("insert", "end-1c")
        self.see("insert")


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("meshchat")
        self.root.geometry("960x620")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.chat = None
        self.panel = self.help = None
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
                               ("My public key", "/pubkey")):
            ttk.Button(bar, text=label, command=lambda c=command: self.run(c)).pack(side="left", padx=2)
        ttk.Button(bar, text="Repeaters", command=self.open_repeaters).pack(side="left", padx=2)
        ttk.Button(bar, text="Reset path", command=self.reset_path).pack(side="left", padx=2)
        ttk.Button(bar, text="Help", command=self.open_help).pack(side="left", padx=2)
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
        self.list.bind("<Button-3>", self.right_click)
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
        self.entry = MessageBox(bottom, self.count_bytes, self.submit, self.recall)
        self.entry.pack(side="left", fill="x", expand=True, padx=4)
        self.view = tk.Text(right, wrap="word", state="disabled", padx=6, pady=4)
        self.view.pack(side="left", fill="both", expand=True)
        vscroll = ttk.Scrollbar(right, command=self.view.yview)
        vscroll.pack(side="left", fill="y")
        self.view.configure(yscrollcommand=vscroll.set)
        self.color_tags(self.view)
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

    @staticmethod
    def color_tags(view):
        for code, color in COLORS.items():
            view.tag_configure(code, foreground=color)
        view.tag_configure("2", foreground="#777777")
        view.tag_configure("1", font="TkHeadingFont")

    # ---------- repeaters ----------
    def open_repeaters(self, contact=None):
        if not self.chat:
            return
        if self.panel is None:
            self.panel = RepeaterPanel(self)
        self.panel.open(contact or self.chat.current_dm_contact())

    def open_help(self):
        if not self.chat:
            meshchat.info("help opens once the companion is connected")
            return
        if self.help and self.help.winfo_exists():
            self.help.lift()
            return
        self.help = win = tk.Toplevel(self.root)
        win.title("meshchat help")
        win.geometry("720x600")
        win.bind("<Escape>", lambda _: win.destroy())
        view = tk.Text(win, wrap="word", padx=14, pady=8)
        scroll = ttk.Scrollbar(win, command=view.yview)
        scroll.pack(side="right", fill="y")
        view.pack(side="left", fill="both", expand=True)
        view.configure(yscrollcommand=scroll.set)
        view.tag_configure("heading", font="TkHeadingFont", spacing1=14, spacing3=4, foreground="#1565c0")
        view.tag_configure("name", font="TkHeadingFont", spacing1=4)
        view.tag_configure("text", lmargin1=24, lmargin2=24)
        for title, rows in self.chat.gui_help(web=False):
            view.insert("end", self.safe(title) + "\n", "heading")
            for name, text in rows:
                view.insert("end", self.safe(name) + "\n", "name", self.safe(text) + "\n", "text")
        view.insert("end", "All commands\n", "heading", "Type /help in the message box.\n", "text")
        view.configure(state="disabled")
        win.focus_set()

    def reset_path(self):
        """Forget the route to the person or room whose chat is open."""
        if not self.chat:
            return
        c = self.chat.current_dm_contact()
        if c:
            self.chat.spawn(self.chat.reset_route(c))
        else:
            meshchat.info("open the chat of a person or room first; for a repeater use Repeaters, Reset path")

    def right_click(self, event):
        """Right-click on a repeater or room in the list opens its controls."""
        i = self.list.nearest(event.y)
        target = self.rows[i] if 0 <= i < len(self.rows) else None
        c = self.chat.dm_contact(target[1]) if self.chat and target and target[0] == "dm" else None
        if c and c.get("type") in (2, 3):
            self.open_repeaters(c)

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
        if meshchat.PANEL.get():                        # started from the repeater window
            meshchat.PANEL.get()(text)
            return
        current = self.chat.target if self.chat else None
        self.add(current, text)
        if current is not None:
            self.add(None, text)

    def insert(self, text, view=None):
        view = view or self.view
        at_end = view.yview()[1] > 0.99
        view.configure(state="normal")
        tags = []
        for i, part in enumerate(ANSI.split(self.safe(meshchat.clean_screen(text)))):
            if i % 2:
                for code in part.split(";"):
                    tags = [] if code in ("", "0") else tags + [code]
            elif part:
                view.insert("end", part, tuple(tags))
        view.insert("end", "\n")
        extra = int(view.index("end-1c").split(".")[0]) - MAX_LINES
        if extra > 0:
            view.delete("1.0", f"{extra + 1}.0")
        view.configure(state="disabled")
        if at_end:
            view.see("end")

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
        text, chat = self.entry.text(), self.chat
        if not chat or not text or text.startswith("/") or chat.admin_key or chat.target is None:
            self.count.configure(text="")
            return
        used, limit = len(text.encode()), chat.effective_max_bytes()
        self.count.configure(text=f"{used}/{limit} B", foreground="#c62828" if used > limit else "#777777")

    # ---------- input ----------
    def submit(self):
        line = " ".join(self.entry.text().split("\n")).strip()      # pasted line breaks
        if line and self.chat:
            self.entry.set("")
            if not line.startswith(("/admin ", "/room ")):      # may hold a password
                self.sent.append(line)
            self.sent_at = len(self.sent)
            self.run(line)

    def recall(self, step):
        self.sent_at = max(0, min(len(self.sent), self.sent_at + step))
        self.entry.set(self.sent[self.sent_at] if self.sent_at < len(self.sent) else "")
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
    async def dialog(self, question, secret=False, yes_no=False, parent=None):
        """The text typed ("y" for Yes), or None if cancelled."""
        done = asyncio.get_running_loop().create_future()
        win = tk.Toplevel(self.root)
        win.title("meshchat")
        win.transient(parent or self.root)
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


class RepeaterPanel:
    """Checks and admin commands for one repeater or room server at a time."""

    def __init__(self, app):
        self.app, self.busy, self.by_label = app, False, {}
        self.win = win = tk.Toplevel(app.root)
        win.title("Repeaters")
        win.geometry("940x600")
        win.protocol("WM_DELETE_WINDOW", win.withdraw)   # keeps its text for the next time
        self.buttons = []

        top = ttk.Frame(win, padding=6)
        top.pack(fill="x")
        ttk.Label(top, text="Repeater or room").pack(side="left")
        self.node = tk.StringVar()
        self.box = ttk.Combobox(top, textvariable=self.node, postcommand=self.fill)
        self.box.pack(side="left", fill="x", expand=True, padx=4)
        self.button(top, "Log in...", self.login)

        checks = ttk.LabelFrame(win, text="Checks", padding=4)
        checks.pack(fill="x", padx=6)
        for label, check in Chat.PANEL_CHECKS:
            self.button(checks, label, lambda c=check: self.start(check=c))
        admin = ttk.LabelFrame(win, text="Control (needs the admin password)", padding=4)
        admin.pack(fill="x", padx=6, pady=4)
        row = ttk.Frame(admin)
        row.pack(fill="x")
        for label, line in Chat.PANEL_LINES:
            self.button(row, label, lambda ln=line: self.start(line=ln))
        row = ttk.Frame(admin)
        row.pack(fill="x", pady=4)
        ttk.Label(row, text="Setting").pack(side="left")
        self.hints = dict(Chat.PANEL_SETTINGS)
        self.key = tk.StringVar(value=next(iter(self.hints)))
        keys = ttk.Combobox(row, textvariable=self.key, values=list(self.hints), state="readonly", width=20)
        keys.pack(side="left", padx=4)
        self.value = tk.StringVar()
        value = ttk.Entry(row, textvariable=self.value, width=24)
        value.pack(side="left", padx=4)
        value.bind("<Return>", lambda _: self.change())
        self.button(row, "Read", lambda: self.start(line=f"get {self.key.get()}"))
        self.button(row, "Change", self.change)
        hint = ttk.Label(row, text=self.hints[self.key.get()], foreground="#777777")
        hint.pack(side="left", padx=4)

        def picked(_):
            hint.configure(text=self.hints[self.key.get()])
            self.value.set("")
        keys.bind("<<ComboboxSelected>>", picked)
        row = ttk.Frame(admin)
        row.pack(fill="x")
        ttk.Label(row, text="Other command").pack(side="left")
        self.line = tk.StringVar()
        other = ttk.Entry(row, textvariable=self.line)
        other.pack(side="left", fill="x", expand=True, padx=4)
        other.bind("<Return>", lambda _: self.send_line())
        self.button(row, "Send", self.send_line)

        self.state = ttk.Label(win, text="", padding=(8, 0))
        self.state.pack(anchor="w")
        out = ttk.Frame(win, padding=6)
        out.pack(fill="both", expand=True)
        self.view = tk.Text(out, wrap="none", state="disabled", font="TkFixedFont", padx=6, pady=4, height=8)
        scroll = ttk.Scrollbar(out, command=self.view.yview)
        across = ttk.Scrollbar(out, orient="horizontal", command=self.view.xview)
        scroll.pack(side="right", fill="y")
        across.pack(side="bottom", fill="x")
        self.view.pack(side="left", fill="both", expand=True)
        self.view.configure(yscrollcommand=scroll.set, xscrollcommand=across.set)
        app.color_tags(self.view)
        self.view.tag_configure("1", font="TkFixedFont")

    def button(self, frame, text, command):
        b = ttk.Button(frame, text=text, command=command)
        b.pack(side="left", padx=2)
        self.buttons.append(b)

    def open(self, contact=None):
        self.node_labels()
        if contact and contact.get("type") in (2, 3) and not self.busy:
            self.node.set(next(k for k, v in self.by_label.items() if v == contact["public_key"]))
        elif not self.node.get() and self.by_label:
            self.node.set(next(iter(self.by_label)))
        self.win.deiconify()
        self.win.lift()

    def node_labels(self):
        self.by_label = {}
        for c in self.app.chat.panel_nodes():
            label = self.app.safe(c["adv_name"])
            if label in self.by_label:                   # two nodes with the same name
                label += f" [{c['public_key'][:6]}]"
            self.by_label[label] = c["public_key"]
        return list(self.by_label)

    def fill(self):
        """The list to choose from: what matches the typed text, or all of them."""
        names, typed = self.node_labels(), self.node.get().strip().lower()
        some = [n for n in names if typed in n.lower()]
        self.box.configure(values=names if self.node.get() in self.by_label or not some else some)

    def contact(self):
        names, typed = self.node_labels(), self.node.get().strip()
        hits = [n for n in names if n == typed] or [n for n in names if typed and typed.lower() in n.lower()]
        if len(hits) != 1:
            self.show(f"{meshchat.YELLOW}" + ("several match; pick one from the list" if hits else "pick a repeater from the list"))
            return None
        self.node.set(hits[0])
        return self.app.chat.mc.contacts.get(self.by_label[hits[0]])

    def show(self, text):
        self.app.insert(text, self.view)

    def change(self):
        if self.value.get().strip():
            self.start(line=f"set {self.key.get()} {self.value.get().strip()}")
        else:
            self.show("type the new value first")

    def send_line(self):
        line = " ".join(self.line.get().split())
        if line:
            self.line.set("")
            self.start(line=line)

    def login(self):
        self.start(line="ver", ask_password=True)        # the answer shows that it worked

    def start(self, **what):
        c = None if self.busy else self.contact()
        if c:
            self.app.chat.spawn(self.work(c, **what))

    async def work(self, c, check=None, line=None, ask_password=False):
        if self.busy:
            return
        self.busy = True
        chat, name = self.app.chat, c["adv_name"]
        for b in self.buttons:
            b.state(["disabled"])
        try:
            password = None
            question = chat.check_question(c, check) if line is None else chat.panel_question(c, line)
            if question and await self.app.dialog(question, yes_no=True, parent=self.win) != "y":
                self.show("cancelled; not sent")
                return
            if line is not None:
                if ask_password or chat.panel_needs_password(c):
                    password = await self.app.dialog(f"Admin password for {name} (saved once it works):",
                                                     secret=True, parent=self.win)
                    if not password:
                        self.show("cancelled; not sent")
                        return
            self.state.configure(text=self.app.safe(f"waiting for {name}..."))
            self.show(f"{meshchat.DIM}--- {name}: {check or line}{meshchat.RESET}")
            await chat.panel_run(c, self.show, check=check, line=line, password=password)
        finally:
            self.busy = False
            self.state.configure(text="")
            for b in self.buttons:
                b.state(["!disabled"])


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
