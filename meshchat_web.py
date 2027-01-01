"""meshchat in a web browser: the chats and the map on one page (/map web on).

Served only on this computer's Tailscale address, and only to devices signed in to Tailscale
with the same account as this computer, because the page can send messages."""
import asyncio
import json
import os
import re
import secrets
import time

import meshchat

CONTACT_TYPES = {1: "person", 2: "repeater", 3: "room", 4: "sensor"}


async def tailscale(*args):
    """Output of a tailscale command as JSON, or None."""
    try:
        p = await asyncio.create_subprocess_exec("tailscale", *args, stdout=asyncio.subprocess.PIPE,
                                                 stderr=asyncio.subprocess.DEVNULL)
        out = (await asyncio.wait_for(p.communicate(), 10))[0]
        return json.loads(out) if p.returncode == 0 else None
    except (OSError, ValueError, asyncio.TimeoutError):
        return None


class Refused(Exception):
    def __init__(self, status, text):
        super().__init__(text)
        self.status = status


class Messages:
    """The messages in the chat log, read once and then followed as it grows."""
    KEEP = 5000

    def __init__(self, chat):
        self.chat, self.rows, self.at, self.inode = chat, [], 0, None

    def parse(self, line):
        """{chat: "#name" or a contact's name, time, kind, who, text}, or None."""
        kind, where, stamp = line[21:25].strip(), line[26:], line[:19]
        if kind not in ("IN", "OUT", "--"):
            return None
        if where.startswith("#"):
            names = [n.lstrip("#") for n in self.chat.channels.values()]
            name = max((n for n in names if where.startswith(f"#{n} ")), key=len, default=None)
            if name is None:
                return None
            chat, rest = f"#{name}", where[len(name) + 1:].strip()
        elif where.startswith("DM "):
            rest = where[3:].strip()
            who = rest.partition(": ")[0]
            chat = who[6:] if who.startswith("me -> ") else \
                re.sub(r"(?: direct| \d+ hops?)?(?: SNR \S+)?$", "", who)
        elif where.startswith("room "):
            rooms = [c["adv_name"] for c in self.chat.mc.contacts.values() if c.get("type") == 3]
            chat = max((n for n in rooms if where.startswith(f"room {n} ")), key=len, default=None)
            if chat is None:
                return None
            rest = where[5 + len(chat):].strip()
        else:
            return None                                  # repeater administration
        who, _, text = rest.partition(": ")
        return {"chat": chat, "time": stamp, "kind": {"IN": "in", "OUT": "out", "--": "note"}[kind],
                "who": "me" if who.startswith("me") and kind != "IN" else who, "text": text}

    def update(self):
        path = self.chat.log_file
        if not path:
            return self.rows
        try:
            if self.inode is None:                       # first time: the rotated files too
                with meshchat.open_log(path) as f:
                    text = f.read()
                st = os.stat(path)
                self.inode, self.at = st.st_ino, st.st_size
            else:
                st = os.stat(path)
                if st.st_ino != self.inode or st.st_size < self.at:      # rotated
                    self.inode, self.at = st.st_ino, 0
                with open(path, "rb") as f:
                    f.seek(self.at)
                    data = f.read()
                data = data[:data.rfind(b"\n") + 1]      # whole lines only
                self.at += len(data)
                text = data.decode("utf-8", "ignore")
        except OSError:
            return self.rows
        self.rows += [r for r in map(self.parse, text.split("\n")) if r]
        del self.rows[:-self.KEEP]
        return self.rows


class WebPage:
    def __init__(self, chat):
        self.chat, self.messages = chat, Messages(chat)
        self.owner, self.hosts, self.known = None, set(), {}

    # ---------- who may use it ----------
    async def identify(self, ip, port):
        """Learn this computer's Tailscale account and the names its page can be opened by."""
        d = await tailscale("status", "--json")
        me = (d or {}).get("Self") or {}
        self.owner = ((d or {}).get("User") or {}).get(str(me.get("UserID")), {}).get("LoginName")
        dns = (me.get("DNSName") or "").rstrip(".").lower()
        self.hosts = {f"{h}:{port}" for h in (ip, dns, dns.partition(".")[0]) if h}
        return bool(self.owner)

    async def allowed(self, ip):
        """True if the device at this Tailscale address belongs to this computer's owner."""
        ok, when = self.known.get(ip, (False, 0))
        if time.time() - when > 300:
            d = await tailscale("whois", "--json", f"{ip}:1")
            ok = bool(self.owner) and ((d or {}).get("UserProfile") or {}).get("LoginName") == self.owner \
                and not ((d or {}).get("Node") or {}).get("Tags")
            self.known[ip] = (ok, time.time())
        return ok

    # ---------- requests ----------
    async def request(self, reader, writer):
        try:
            status, kind, body, extra = await self.answer(reader, writer.get_extra_info("peername")[0])
        except Refused as e:
            status, kind, body, extra = e.status, "application/json", json.dumps({"error": str(e)}), {}
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError, OSError, TypeError):
            writer.close()
            return
        except Exception as e:
            meshchat.info(f"web page: {type(e).__name__}: {e}")
            status, kind, body, extra = "500 Internal Server Error", "application/json", '{"error": "meshchat had a problem"}', {}
        data = body.encode() if isinstance(body, str) else body
        head = {"Content-Type": f"{kind}; charset=utf-8", "Content-Length": len(data), "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Connection": "close", **extra}
        try:
            writer.write((f"HTTP/1.1 {status}\r\n" + "".join(f"{k}: {v}\r\n" for k, v in head.items()) + "\r\n").encode() + data)
            await asyncio.wait_for(writer.drain(), 20)
        except (OSError, asyncio.TimeoutError):
            pass
        finally:
            writer.close()

    async def answer(self, reader, ip):
        raw = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), 10)
        first, *lines = raw.decode("latin-1").split("\r\n")
        method, path, *_ = first.split(" ") + ["", ""]
        head = {k.strip().lower(): v.strip() for k, _, v in (ln.partition(":") for ln in lines if ln)}
        host = head.get("host", "").lower()
        # a page elsewhere must not reach this one through a name of its own
        if host not in self.hosts:
            raise Refused("403 Forbidden", "wrong address")
        if not await self.allowed(ip):
            raise Refused("403 Forbidden", "this page is only for its owner's own Tailscale devices")
        path, _, query = path.partition("?")
        if method == "GET":
            return self.get(path, query)
        if method != "POST" or head.get("origin", "").lower() != f"http://{host}" \
                or head.get("content-type", "").partition(";")[0] != "application/json":
            raise Refused("403 Forbidden", "not allowed")
        size = head.get("content-length", "")
        if not size.isdigit() or int(size) > 4096:
            raise Refused("400 Bad Request", "bad request")
        try:
            data = json.loads(await asyncio.wait_for(reader.readexactly(int(size)), 10))
        except ValueError:
            raise Refused("400 Bad Request", "bad request") from None
        if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
            raise Refused("400 Bad Request", "bad request")
        if path == "/api/send":
            return self.reply(self.send(data.get("chat", ""), data.get("text", "")))
        if path == "/api/map":
            return self.reply(await self.draw(data.get("route")))
        raise Refused("404 Not Found", "not found")

    @staticmethod
    def reply(data):
        return "200 OK", "application/json", json.dumps(data), {}

    def get(self, path, query):
        if path == "/":
            nonce = secrets.token_urlsafe(12)
            return "200 OK", "text/html", PAGE.replace("__NONCE__", nonce), {"Content-Security-Policy":
                f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; connect-src 'self'; "
                "frame-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"}
        if path == "/map":                               # loads Leaflet from the web: kept away from this page
            box = {"Content-Security-Policy": "sandbox allow-scripts allow-popups; frame-ancestors 'self'"}
            try:
                with open(self.chat.MAP_FILE, "rb") as f:
                    return "200 OK", "text/html", f.read(), box
            except OSError:
                return "200 OK", "text/html", "<p>No map yet: use the map buttons.</p>", box
        if path == "/api/state":
            return self.reply(self.state())
        if path == "/api/messages":
            _, _, label = self.target(query.removeprefix("chat="))
            return self.reply([r for r in self.messages.update() if r["chat"] == label][-300:])
        raise Refused("404 Not Found", "not found")

    def target(self, chat_id):
        """(kind, channel number or contact, name in the log) for "ch-1" or "dm-<key>"."""
        kind, _, val = chat_id.partition("-")
        if kind == "ch" and val.isdigit() and int(val) in self.chat.channels:
            return kind, int(val), "#" + self.chat.channels[int(val)].lstrip("#")
        c = self.chat.mc.contacts.get(val) if kind == "dm" else None
        if c:
            return kind, c, c["adv_name"]
        raise Refused("404 Not Found", "no such chat")

    def state(self):
        chat, last = self.chat, {}
        for r in self.messages.update():
            if r["kind"] == "in":
                last[r["chat"]] = r["time"]
            else:
                last.setdefault(r["chat"], "")
        rows = [{"id": f"ch-{i}", "name": n if n.startswith("#") else f"# {n}", "kind": "channel", "recent": True,
                 "last": last.get("#" + n.lstrip("#"), ""), "max": self.limit("ch")}
                for i, n in sorted(chat.channels.items())]
        for c in sorted(chat.mc.contacts.values(), key=lambda c: c["adv_name"].lower()):
            if c.get("type") in (1, 3):                  # the ones that take messages
                rows.append({"id": f"dm-{c['public_key']}", "name": c["adv_name"], "max": self.limit("dm"),
                             "kind": CONTACT_TYPES[c["type"]], "recent": c["adv_name"] in last,
                             "last": last.get(c["adv_name"], "")})
        return {"me": (chat.mc.self_info or {}).get("name", "?"), "connected": bool(chat.connected),
                "link": chat.link, "bot": bool(chat.bot_on), "chats": rows}

    def limit(self, kind):
        me = (self.chat.mc.self_info or {}).get("name", "")
        return meshchat.MAX_BYTES - (len(f"{me}: ".encode()) if kind == "ch" else 0)

    def send(self, chat_id, text):
        kind, to, _ = self.target(chat_id)
        text = " ".join(text.split())
        if not text:
            raise Refused("400 Bad Request", "nothing to send")
        if text.startswith("/"):
            raise Refused("400 Bad Request", "commands only work in meshchat itself; not sent")
        if len(text.encode()) > self.limit(kind):
            raise Refused("400 Bad Request", "too long; not sent")
        if not self.chat.connected:
            raise Refused("503 Service Unavailable", "the radio is disconnected; not sent")
        if kind == "dm" and to.get("type") == 3 and to["public_key"] not in self.chat.sessions:
            raise Refused("400 Bad Request", "log in to this room in meshchat first (/room); not sent")
        if kind == "ch":
            self.chat.show_sent(("ch", to), text, "me (web)")
            self.chat.spawn(self.chat.send_channel(to, text))
        else:
            self.chat.show_sent(("dm", to["public_key"]), text, f"me (web) -> {to['adv_name']}")
            self.chat.spawn(self.chat.send_dm(to, text))
        return {"ok": True}

    async def draw(self, route):
        """Draw the map of all contacts (route None) or the route of a message."""
        def drawn():
            try:
                return os.stat(self.chat.MAP_FILE).st_mtime_ns
            except OSError:
                return 0
        before = drawn()
        await self.chat.cmd_map("" if route is None else f"route {route}".strip())
        if drawn() == before:
            raise Refused("404 Not Found", "no route to draw: no known path, or too few shared positions")
        return {"ok": True}


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>meshchat</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style nonce="__NONCE__">
:root{color-scheme:light dark;--bg:#fff;--side:#f3f4f6;--line:#d4d7dd;--ink:#16181d;--dim:#666c78;--on:#dbe7ff;--accent:#2457c5;--name:#00707d;--bad:#b42318}
@media(prefers-color-scheme:dark){:root{--bg:#15171c;--side:#1d2027;--line:#343944;--ink:#e7e9ee;--dim:#9aa1af;--on:#26385f;--accent:#8fb4ff;--name:#5fd0dc;--bad:#ff8a7a}}
*{box-sizing:border-box}html,body{height:100%;margin:0}
body{display:grid;grid-template:auto 1fr/240px minmax(300px,1fr) minmax(300px,1.1fr);font:15px/1.45 system-ui,sans-serif;background:var(--bg);color:var(--ink)}
header{grid-column:1/-1;display:flex;gap:10px;align-items:center;padding:8px 12px;border-bottom:1px solid var(--line);background:var(--side)}
#status{color:var(--dim);flex:1}#status.off{color:var(--bad);font-weight:600}
button,input{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:6px 10px;min-width:0}
button{cursor:pointer}button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
#tabs{display:none}nav{border-right:1px solid var(--line);background:var(--side);display:flex;flex-direction:column;min-height:0;padding:8px}
#list{overflow:auto;flex:1;margin-top:8px}
#list button{display:block;width:100%;text-align:left;border:0;background:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#list button.on{background:var(--on)}#list button.new{font-weight:700}#list button.new::before{content:"\25cf ";color:var(--accent)}
#list small{color:var(--dim)}
#chat{display:flex;flex-direction:column;min-height:0;min-width:0}#log{flex:1;overflow:auto;padding:10px 14px}
.m{margin:0 0 7px;overflow-wrap:anywhere}.m time{color:var(--dim);font-size:12px;margin-right:6px}.m b{color:var(--name)}.m.out b{color:var(--accent)}
.m.note{color:var(--dim);font-size:13px}.m a{color:var(--accent)}.m button{padding:0 6px;font-size:12px;color:var(--dim);margin-left:6px}
.day{color:var(--dim);font-size:12px;text-align:center;margin:10px 0}
form{display:flex;gap:8px;padding:8px 12px;border-top:1px solid var(--line);align-items:center}form input{flex:1}
#count{color:var(--dim);font-size:12px;white-space:nowrap}#count.over{color:var(--bad);font-weight:700}#error{color:var(--bad);padding:0 14px 6px}#error:empty{display:none}
#map{display:flex;flex-direction:column;border-left:1px solid var(--line);min-height:0}#map div{display:flex;gap:8px;padding:8px}iframe{flex:1;border:0;background:#fff}
@media(max-width:900px){body{grid-template:auto 1fr/1fr}nav,#chat,#map{display:none;border:0}#tabs{display:flex;gap:6px}#status{font-size:12px}
body[data-tab=list] nav,body[data-tab=chat] #chat,body[data-tab=map] #map{display:flex}#tabs button[aria-pressed=true]{background:var(--on)}}
</style></head><body data-tab="list">
<header><strong id="me">meshchat</strong><span id="status">connecting...</span>
<span id="tabs"><button data-tab="list">Chats</button><button data-tab="chat">Messages</button><button data-tab="map">Map</button></span></header>
<nav><input id="search" type="search" placeholder="Search contacts" aria-label="Search contacts"><div id="list"></div></nav>
<section id="chat"><div id="log" aria-live="polite"></div><div id="error" role="alert"></div>
<form id="form"><input id="text" autocomplete="off" aria-label="Message"><span id="count"></span><button>Send</button></form></section>
<section id="map"><div><button id="latest">Latest route</button><button id="everyone">All contacts</button></div>
<iframe title="Map" src="/map"></iframe></section>
<script nonce="__NONCE__">
const $ = i => document.getElementById(i), body = document.body;
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
let state = null, open = localStorage.open || "", drawn = "", seen = JSON.parse(localStorage.seen || "{}"), drafts = {};
const api = async (path, data) => {
  const r = await fetch(path, data ? {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)} : {});
  const j = await r.json(); if (!r.ok) throw new Error(j.error || r.status); return j; };
const tab = t => { body.dataset.tab = t; document.querySelectorAll("#tabs button").forEach(b => b.setAttribute("aria-pressed", b.dataset.tab === t)); };
document.querySelectorAll("#tabs button").forEach(b => b.onclick = () => tab(b.dataset.tab)); tab("list");
const current = () => state && state.chats.find(c => c.id === open);
function list() {
  const q = $("search").value.trim().toLowerCase(), out = [];
  for (const c of state.chats) {
    if (!(c.id === open || (q ? c.kind === "channel" || c.name.toLowerCase().includes(q) : c.recent))) continue;
    if (!(c.id in seen)) seen[c.id] = c.last;                       // everything before the first visit counts as read
    const b = el("button", (c.id === open ? "on " : "") + (c.last > seen[c.id] && c.id !== open ? "new" : ""), c.name);
    if (c.kind === "room") b.append(el("small", "", " room"));
    b.onclick = () => { drafts[open] = $("text").value; open = localStorage.open = c.id; $("text").value = drafts[open] || ""; drawn = "";
      $("log").replaceChildren(); $("error").textContent = ""; tab("chat"); refresh(); $("text").focus(); };
    out.push(b);
  }
  $("list").replaceChildren(...out);
}
function withLinks(text) {
  const p = document.createDocumentFragment();
  text.split(/(https?:\/\/[^\s<>"]+)/).forEach((s, i) => { if (i % 2) { const a = el("a", "", s); a.href = s; a.target = "_blank"; a.rel = "noopener noreferrer"; p.append(a); } else p.append(s); });
  return p;
}
function show(rows) {
  const key = open + rows.length + (rows.length ? rows[rows.length - 1].time + rows[rows.length - 1].text : ""); if (key === drawn) return; 
  const log = $("log"), end = !drawn || log.scrollHeight - log.scrollTop - log.clientHeight < 60; drawn = key;
  const out = []; let day = "";
  for (const r of rows) {
    const [d, t] = r.time.split(" "); if (d !== day) { day = d; out.push(el("div", "day", d)); }
    const m = el("p", "m " + r.kind); m.append(el("time", "", t.slice(0, 5)));
    if (r.kind !== "note") m.append(el("b", "", r.who + ": "));
    m.append(withLinks(r.text));
    if (r.kind === "in" && / \d+ hops?/.test(r.who)) { const b = el("button", "", "route"); b.title = "Latest route of this sender on the map";
      b.onclick = () => map({route: r.who.replace(/ \d+ hops?.*$/, "")}); m.append(b); }
    out.push(m);
  }
  log.replaceChildren(...out); if (end) log.scrollTop = log.scrollHeight;
}
function count() { const c = current(), n = new TextEncoder().encode($("text").value.trim()).length;
  $("count").textContent = c && n ? `${n}/${c.max} B` : ""; $("count").className = c && n > c.max ? "over" : ""; }
async function refresh() {
  try {
    state = await api("/api/state");
    if (!current()) open = state.chats.length ? state.chats[0].id : "";
    $("me").textContent = state.me; $("status").className = state.connected ? "" : "off";
    $("status").textContent = state.connected ? state.link + " connected" + (state.bot ? " | bot on" : "") : "radio disconnected";
    const c = current(), at = open; $("text").placeholder = c ? "Message " + c.name : "";
    if (c) { const rows = await api("/api/messages?chat=" + at); if (at === open) show(rows);
      if (!document.hidden) seen[at] = c.last; }
    list(); localStorage.seen = JSON.stringify(seen);
  } catch (e) { $("status").className = "off"; $("status").textContent = e instanceof TypeError ? "can't reach meshchat" : e.message; }
}
$("form").onsubmit = async e => { e.preventDefault(); const text = $("text").value, at = open; if (!text.trim()) return;
  $("error").textContent = ""; $("text").value = ""; count();
  try { await api("/api/send", {chat: at, text}); } catch (err) { $("error").textContent = err.message; if (at === open && !$("text").value) $("text").value = text; else drafts[at] = text; }
  count(); setTimeout(refresh, 300); };
async function map(data) { $("error").textContent = ""; try { await api("/api/map", data); document.querySelector("iframe").src = "/map?" + Date.now(); tab("map"); }
  catch (e) { $("error").textContent = e.message; tab("chat"); } }
$("latest").onclick = () => map({route: ""}); $("everyone").onclick = () => map({});
$("text").oninput = count; $("search").oninput = () => state && list();
refresh(); setInterval(() => { if (!document.hidden) refresh(); }, 3000); document.onvisibilitychange = () => { if (!document.hidden) refresh(); };
</script></body></html>
"""
