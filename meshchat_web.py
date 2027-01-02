"""meshchat in a web browser: the chats and the map on one page (/map web on).

Served only on this computer's Tailscale address, and only to devices signed in to Tailscale
with the same account as this computer, because the page can send messages."""
import asyncio
import hashlib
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
            st = os.stat(path)
            if st.st_ino != self.inode or st.st_size < self.at:
                with meshchat.open_log(path) as f:       # first time, or rotated: the old files too
                    text = f.read()
                self.rows, self.inode, self.at = [], st.st_ino, st.st_size
            else:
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


class Replies:
    """Which message each one answers. The mesh doesn't say: a reply just starts with "@[name]", so
    it goes to that person's latest message before it. For replies written on the page it is known."""
    KEEP, MAX_AGE = 500, 86400

    def __init__(self, chat):
        self.chat, self.sent = chat, None                # sent: [[chat, text, time, message id], ...]
        self.path = os.path.join(os.path.dirname(chat.kept_file()), "web_replies.json")

    def load(self):
        if self.sent is None:
            try:
                with open(self.path, encoding="utf-8") as f:
                    self.sent = json.load(f)
            except (OSError, ValueError):
                self.sent = []
        return self.sent

    def remember(self, label, text, parent):
        self.sent = (self.load() + [[label, text, int(time.time()), parent]])[-self.KEEP:]
        try:
            with os.fdopen(os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
                json.dump(self.sent, f)
        except OSError as e:
            meshchat.info(f"web page: couldn't save which message that answers: {e}")

    def threaded(self, rows):
        """The rows of one chat with "id", "name" (to answer) and, for an answer, "to" (an id)."""
        me = (self.chat.mc.self_info or {}).get("name", "")
        out, ids, latest, mine = [], set(), {}, None
        for r in rows:
            r = dict(r, id=hashlib.sha1(f"{r['time']}|{r['who']}|{r['text']}".encode()).hexdigest()[:12])
            when = time.mktime(time.strptime(r["time"], "%Y-%m-%d %H:%M:%S"))
            if r["kind"] == "note":                      # "(delivered)" belongs to what was sent
                if mine:
                    r["to"] = mine
                out.append(r)
                continue
            r["name"] = me if r["kind"] == "out" else re.sub(r" (?:direct|\d+ hops?)$", "", r["who"])
            known = next((p for label, text, at, p in reversed(self.load()) if r["kind"] == "out" and p in ids
                          and text == r["text"] and label == r["chat"] and abs(at - when) < 120), None)
            if known:
                r["to"] = known
            elif "@[" in r["text"]:
                named = [(r["text"].find(f"@[{n}]"), i, at) for n, (i, at) in latest.items() if f"@[{n}]" in r["text"]]
                if named:
                    _, i, at = min(named)
                    if when - at < self.MAX_AGE:
                        r["to"] = i
            latest[r["name"]] = (r["id"], when)
            ids.add(r["id"])
            if r["kind"] == "out":
                mine = r["id"]
            out.append(r)
        return out


class WebPage:
    def __init__(self, chat):
        self.replies = Replies(chat)
        self.chat, self.messages = chat, Messages(chat)
        self.owner, self.hosts, self.known = None, set(), {}
        self.busy = False                                # one repeater command at a time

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
            if d is not None:                            # no answer isn't a no: ask again next time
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
            return self.reply(self.send(data.get("chat", ""), data.get("text", ""), data.get("reply", "")))
        if path == "/api/repeater":
            return self.reply(await self.repeater(data))
        if path == "/api/path":
            return self.reply(await self.reset_path(data.get("chat", "")))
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
        if path == "/api/help":
            return self.reply(self.chat.gui_help(web=True))
        if path == "/api/repeaters":
            chat = self.chat
            return self.reply({"nodes": [{"id": c["public_key"], "name": c["adv_name"], "kind": CONTACT_TYPES[c["type"]],
                                          "saved": not chat.panel_needs_password(c)} for c in chat.panel_nodes()],
                               "checks": chat.PANEL_CHECKS, "lines": chat.PANEL_LINES, "settings": chat.PANEL_SETTINGS})
        if path == "/api/messages":
            _, _, label = self.target(query.removeprefix("chat="))
            return self.reply(self.replies.threaded([r for r in self.messages.update() if r["chat"] == label][-300:]))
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
                             "kind": CONTACT_TYPES[c["type"]], "recent": c["adv_name"] in last, "route": chat.route(c),
                             "last": last.get(c["adv_name"], "")})
        return {"me": (chat.mc.self_info or {}).get("name", "?"), "connected": bool(chat.connected),
                "link": chat.link, "bot": bool(chat.bot_on), "chats": rows}

    def limit(self, kind):
        me = (self.chat.mc.self_info or {}).get("name", "")
        return meshchat.MAX_BYTES - (len(f"{me}: ".encode()) if kind == "ch" else 0)

    def send(self, chat_id, text, answers=""):
        kind, to, label = self.target(chat_id)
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
        if re.fullmatch(r"[0-9a-f]{12}", answers):
            self.replies.remember(label, text, answers)
        if kind == "ch":
            self.chat.show_sent(("ch", to), text, "me (web)")
            self.chat.spawn(self.chat.send_channel(to, text))
        else:
            self.chat.show_sent(("dm", to["public_key"]), text, f"me (web) -> {to['adv_name']}")
            self.chat.spawn(self.chat.send_dm(to, text))
        return {"ok": True}

    async def reset_path(self, chat_id):
        kind, c, _ = self.target(chat_id)
        if kind != "dm":
            raise Refused("400 Bad Request", "a channel has no path")
        if not self.chat.connected:
            raise Refused("503 Service Unavailable", "the radio is disconnected")
        out = []
        await self.chat.panel_run(c, out.append, check="reset")
        text = re.sub(r"\x1b\[[0-9;]*m", "", " ".join(out))
        return {"text": re.sub(r"^\d\d:\d\d \* ", "", text)}

    async def repeater(self, data):
        """Run {"node", "check"} or {"node", "line", "sure"}; {"ask": question} first if it needs a yes."""
        chat, c = self.chat, self.chat.mc.contacts.get(data.get("node", ""))
        if not c or c.get("type") not in (2, 3):
            raise Refused("404 Not Found", "no such repeater")
        check, line = data.get("check"), " ".join(data.get("line", "").split())
        if check is not None and check not in dict(map(reversed, chat.PANEL_CHECKS)) or check is None and not line:
            raise Refused("400 Bad Request", "no such check, or nothing to send")
        if not chat.connected:
            raise Refused("503 Service Unavailable", "the radio is disconnected; not sent")
        if check is None:
            if chat.panel_needs_password(c):             # passwords are never typed into the page
                raise Refused("400 Bad Request", f"no saved password: use /admin {c['adv_name']} in meshchat once")
        question = chat.panel_question(c, line) if check is None else chat.check_question(c, check)
        if question and data.get("sure") != question:
            return {"ask": question}
        if self.busy:
            raise Refused("409 Conflict", "still waiting for the last command; not sent")
        self.busy, out = True, []
        try:
            await chat.panel_run(c, out.append, check=check, line=line)
        finally:
            self.busy = False
        return {"text": re.sub(r"\x1b\[[0-9;]*m", "", "\n".join(out))}

    async def draw(self, route):
        """Draw the map of all contacts (route None) or the route of a message."""
        def drawn():
            try:
                return os.stat(self.chat.MAP_FILE).st_mtime_ns
            except OSError:
                return 0
        before = drawn()
        await self.chat.cmd_map("" if route is None else f"route {route}".strip(), show=False)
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
button,input,textarea{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:6px 10px;min-width:0}
button{cursor:pointer}button:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
#tabs{display:flex;gap:6px}#tabs button[aria-pressed=true]{background:var(--on)}nav{border-right:1px solid var(--line);background:var(--side);display:flex;flex-direction:column;min-height:0;padding:8px}
#list{overflow:auto;flex:1;margin-top:8px}
#list button{display:block;width:100%;text-align:left;border:0;background:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#list button.on{background:var(--on)}#list button.new{font-weight:700}#list button.new::before{content:"\25cf ";color:var(--accent)}
#list small{color:var(--dim)}
#chat{display:flex;flex-direction:column;min-height:0;min-width:0}#log{flex:1;overflow:auto;padding:10px 14px}
.m{margin:0 0 7px;overflow-wrap:anywhere}.m time{color:var(--dim);font-size:12px;margin-right:6px}.m b{color:var(--name)}.m.out b{color:var(--accent)}
.m.note{color:var(--dim);font-size:13px}.m a{color:var(--accent)}.m button{padding:0 6px;font-size:12px;color:var(--dim);margin-left:6px}
.day{color:var(--dim);font-size:12px;text-align:center;margin:10px 0}
.replies{margin:0 0 7px 8px;padding-left:12px;border-left:3px solid var(--line)}.thread{margin-bottom:12px}.more{color:var(--dim);font-size:12px;margin-bottom:6px}
#order{display:flex;gap:6px;padding:6px 12px;border-bottom:1px solid var(--line)}#order button{padding:3px 10px;font-size:13px}#order button[aria-pressed=true]{background:var(--on)}
#order [hidden],#answer[hidden]{display:none}#route{flex:1;color:var(--dim);font-size:13px;align-self:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#answer{display:flex;gap:8px;align-items:center;padding:6px 12px 0;color:var(--dim);font-size:13px}#answer span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
form{display:flex;gap:8px;padding:8px 12px;border-top:1px solid var(--line);align-items:end}form input,form textarea{flex:1}#text{resize:none;max-height:40vh;overflow-y:auto}
#count{color:var(--dim);font-size:12px;white-space:nowrap;align-self:center}#count.over{color:var(--bad);font-weight:700}#error{color:var(--bad);padding:0 14px 6px}#error:empty{display:none}
#map,#reps{display:flex;flex-direction:column;border-left:1px solid var(--line);min-height:0;min-width:0}#map div{display:flex;gap:8px;padding:8px}iframe{flex:1;border:0;background:#fff}
#reps>div,#reps form{display:flex;flex-wrap:wrap;gap:8px;padding:8px;border:0}#reps select{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:6px;min-width:0}
#node{flex:1}#reps h2{font-size:13px;margin:4px 8px 0;color:var(--dim)}#reps button:disabled{opacity:.5;cursor:default}#key{max-width:45%}#value{flex:1 1 140px}
#out{flex:1;overflow:auto;margin:0;padding:10px;border-top:1px solid var(--line);font:13px/1.4 ui-monospace,monospace;white-space:pre;min-height:120px}
#help{width:min(760px,94vw);max-height:88vh;padding:0;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink)}#help::backdrop{background:#0008}
#help[open]{display:flex;flex-direction:column}#help>div:first-child{display:flex;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line)}#help h1{font-size:18px;margin:0;flex:1}
#help nav{display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;padding:10px 16px;border:0;border-bottom:1px solid var(--line);flex:none}#help nav button{font-size:13px;padding:4px 10px}
#helptext{overflow:auto;padding:0 16px 16px}#helptext h2{font-size:16px;margin:18px 0 6px}#helptext dl{display:grid;grid-template-columns:minmax(110px,170px) 1fr;gap:6px 14px;margin:0}#helptext dt{font-weight:600;overflow-wrap:anywhere}#helptext dd{margin:0}
@media(max-width:600px){#helptext dl{display:block}#helptext dd{margin:0 0 9px}}
@media(min-width:901px){#tabs [data-tab=list],#tabs [data-tab=chat]{display:none}body[data-right=map] #reps,body[data-right=reps] #map{display:none}}
@media(max-width:900px){body{grid-template:auto 1fr/1fr}header{flex-wrap:wrap}#tabs{order:9}nav,#chat,#map,#reps{display:none;border:0}#status{font-size:12px}
body[data-tab=list] nav,body[data-tab=chat] #chat,body[data-tab=map] #map,body[data-tab=reps] #reps{display:flex}}
</style></head><body data-tab="list" data-right="map">
<header><strong id="me">meshchat</strong><span id="status">connecting...</span>
<span id="tabs"><button data-tab="list">Chats</button><button data-tab="chat">Messages</button><button data-tab="map">Map</button><button data-tab="reps">Repeaters</button></span><button id="helpopen">Help</button></header>
<nav><input id="search" type="search" placeholder="Search contacts" aria-label="Search contacts"><div id="list"></div></nav>
<section id="chat"><div id="order"><button id="threads">Threads</button><button id="bytime">By time</button><span id="route"></span><button id="reset">Reset path</button></div>
<div id="log" aria-live="polite"></div><div id="error" role="alert"></div>
<div id="answer" hidden><span></span><button id="noanswer">Cancel</button></div>
<form id="form"><textarea id="text" rows="1" autocomplete="off" enterkeyhint="send" aria-label="Message"></textarea><span id="count"></span><button>Send</button></form></section>
<section id="map"><div><button id="latest">Latest route</button><button id="everyone">All contacts</button></div>
<iframe title="Map" src="/map"></iframe></section>
<section id="reps"><div><select id="node" aria-label="Repeater"></select></div>
<h2>Checks</h2><div id="checks"></div>
<h2>Control (admin)</h2><div id="lines"></div>
<form id="setting"><select id="key" aria-label="Setting"></select><input id="value" autocomplete="off" aria-label="New value"><button type="button" id="read">Read</button><button>Change</button></form>
<form id="other"><input id="line" autocomplete="off" placeholder="Other repeater command" aria-label="Other repeater command"><button>Send</button></form>
<pre id="out" aria-live="polite"></pre></section>
<dialog id="help" aria-labelledby="helptitle"><div><h1 id="helptitle">Help</h1><button id="helpclose">Close</button></div><nav id="helplinks"></nav><div id="helptext"></div></dialog>
<script nonce="__NONCE__">
const $ = i => document.getElementById(i), body = document.body;
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
let state = null, open = localStorage.open || "", drawn = "", seen = JSON.parse(localStorage.seen || "{}"), drafts = {};
const api = async (path, data) => {
  const r = await fetch(path, data ? {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)} : {});
  const j = await r.json(); if (!r.ok) throw new Error(j.error || r.status); return j; };
const wide = matchMedia("(min-width:901px)");
const pressed = () => document.querySelectorAll("#tabs button").forEach(b => b.setAttribute("aria-pressed", b.dataset.tab === (wide.matches ? body.dataset.right : body.dataset.tab)));
const tab = t => { body.dataset.tab = t; if (t === "map" || t === "reps") body.dataset.right = t; pressed(); if (t === "reps") repeaters(); if (t === "chat") grow(); };
wide.onchange = pressed;
document.querySelectorAll("#tabs button").forEach(b => b.onclick = () => tab(b.dataset.tab)); tab("list");
const current = () => state && state.chats.find(c => c.id === open);
function list() {
  const q = $("search").value.trim().toLowerCase(), out = [];
  for (const c of state.chats) {
    if (!(c.id === open || (q ? c.kind === "channel" || c.name.toLowerCase().includes(q) : c.recent))) continue;
    if (!(c.id in seen)) seen[c.id] = c.last;                       // everything before the first visit counts as read
    const b = el("button", (c.id === open ? "on " : "") + (c.last > seen[c.id] && c.id !== open ? "new" : ""), c.name);
    if (c.kind === "room") b.append(el("small", "", " room"));
    b.onclick = () => { drafts[open] = $("text").value; open = localStorage.open = c.id; $("text").value = drafts[open] || ""; drawn = ""; answer();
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
let threads = localStorage.order !== "time", answering = {}, unfolded = new Set(), last = [];
const grouped = () => current() && current().kind !== "person";          // private chats need no threads
function line(r, day) {
  const m = el("p", "m " + r.kind), [d, t] = r.time.split(" "); m.append(el("time", "", (day && d !== day ? d.slice(5) + " " : "") + t.slice(0, 5)));
  if (r.kind !== "note") m.append(el("b", "", r.who + ": "));
  m.append(withLinks(r.text));
  if (r.kind === "in" && / \d+ hops?/.test(r.who)) { const b = el("button", "", "route"); b.title = "Latest route of this sender on the map";
    b.onclick = () => map({route: r.name}); m.append(b); }
  if (r.kind === "in" && grouped()) { const b = el("button", "", "reply"); b.title = "Reply to " + r.name; b.onclick = () => { answering[open] = r; answer(); $("text").focus(); }; m.append(b); }
  return m;
}
function inThreads(rows) {
  const byId = new Map(), list = [];
  for (const r of rows) {                                               // rows are oldest first, so an answer finds its thread
    let t = r.to && byId.get(r.to);
    if (t) t.rest.push(r); else list.push(t = {first: r, rest: []});
    t.last = r.time; byId.set(r.id, t);
  }
  return list.sort((a, b) => a.last < b.last ? -1 : a.last > b.last ? 1 : 0);      // like email: latest activity last
}
function show(rows) {
  const key = open + threads + unfolded.size + rows.length + (rows.length ? rows[rows.length - 1].time + rows[rows.length - 1].text : ""); if (key === drawn) return;
  const log = $("log"), end = !drawn || log.scrollHeight - log.scrollTop - log.clientHeight < 60; drawn = key; last = rows;
  const out = [], use = threads && grouped(); let day = "";
  $("threads").hidden = $("bytime").hidden = !grouped(); $("threads").setAttribute("aria-pressed", threads); $("bytime").setAttribute("aria-pressed", !threads);
  for (const t of use ? inThreads(rows) : rows.map(r => ({first: r, rest: [], last: r.time}))) {
    const d = t.last.split(" ")[0]; if (d !== day) { day = d; out.push(el("div", "day", d)); }
    if (!t.rest.length) { out.push(line(t.first, d)); continue; }
    const box = el("div", "thread"), sub = el("div", "replies"), hide = unfolded.has(t.first.id) ? 0 : Math.max(0, t.rest.length - 4);
    if (hide) { const b = el("button", "more", `show ${hide} earlier ${hide === 1 ? "reply" : "replies"}`); b.onclick = () => { unfolded.add(t.first.id); const y = log.scrollTop; show(last); log.scrollTop = y; }; sub.append(b); }
    sub.append(...t.rest.slice(hide).map(r => line(r, d))); box.append(line(t.first, d), sub); out.push(box);
  }
  log.replaceChildren(...out); if (end) log.scrollTop = log.scrollHeight;
}
function route() { const c = current(), dm = Boolean(c && c.kind !== "channel"); $("reset").hidden = !dm; $("route").textContent = dm ? "Path: " + (c.route === "flood" ? "none saved (floods)" : c.route) : ""; }
$("reset").onclick = async () => { const c = current(), b = $("reset"); if (!c) return; b.disabled = true; $("error").textContent = "";
  try { const r = await api("/api/path", {chat: c.id}); await refresh(); if (c.id === open) $("route").textContent = r.text; $("route").title = r.text; }
  catch (e) { $("error").textContent = e.message; } b.disabled = false; };
const order = t => { threads = t; localStorage.order = t ? "threads" : "time"; drawn = ""; show(last); };
$("threads").onclick = () => order(true); $("bytime").onclick = () => order(false);
function answer() { const r = answering[open]; $("answer").hidden = !r; if (r) $("answer").firstElementChild.textContent = `Replying to ${r.name}: ${r.text}`; count(); }
$("noanswer").onclick = () => { delete answering[open]; answer(); $("text").focus(); };
$("text").onkeydown = e => { if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); $("form").requestSubmit(); } else if (e.key === "Escape" && answering[open]) { delete answering[open]; answer(); } };
const whole = () => { const t = $("text").value.trim(), r = answering[open]; return t && r ? `@[${r.name}] ${t}` : t; };
function grow() { const t = $("text"), log = $("log"), end = log.scrollHeight - log.scrollTop - log.clientHeight < 60;    // as tall as its text
  t.style.height = "auto"; if (t.scrollHeight) t.style.height = t.scrollHeight + t.offsetHeight - t.clientHeight + "px"; if (end) log.scrollTop = log.scrollHeight; }
window.onresize = grow;
function count() { const c = current(), n = new TextEncoder().encode(whole()).length;
  $("count").textContent = c && n ? `${n}/${c.max} B` : ""; $("count").className = c && n > c.max ? "over" : ""; grow(); }
async function refresh() {
  try {
    state = await api("/api/state");
    if (!current()) open = state.chats.length ? state.chats[0].id : "";
    $("me").textContent = state.me; $("status").className = state.connected ? "" : "off";
    $("status").textContent = state.connected ? state.link + " connected" + (state.bot ? " | bot on" : "") : "radio disconnected";
    route(); const c = current(), at = open; $("text").placeholder = c ? "Message " + c.name : "";
    if (c) { const rows = await api("/api/messages?chat=" + at); if (at === open) show(rows);
      if (!document.hidden) seen[at] = c.last; }
    list(); localStorage.seen = JSON.stringify(seen);
  } catch (e) { $("status").className = "off"; $("status").textContent = e instanceof TypeError ? "can't reach meshchat" : e.message; }
}
$("form").onsubmit = async e => { e.preventDefault(); const text = $("text").value, at = open, full = whole(), r = answering[at]; if (!text.trim()) return;
  $("error").textContent = ""; $("text").value = ""; delete answering[at]; answer();
  try { await api("/api/send", {chat: at, text: full, ...(r ? {reply: r.id} : {})}); } catch (err) { $("error").textContent = err.message; if (r) answering[at] = r; if (at === open && !$("text").value) $("text").value = text; else drafts[at] = text; }
  answer(); setTimeout(refresh, 300); };
async function map(data) { $("error").textContent = ""; try { await api("/api/map", data); document.querySelector("iframe").src = "/map?" + Date.now(); tab("map"); }
  catch (e) { $("error").textContent = e.message; tab("chat"); } }
async function repeaters() {
  let d; try { d = await api("/api/repeaters"); } catch (e) { $("out").textContent = e.message; return; }
  const keep = $("node").value || localStorage.node, groups = [["Saved password", true], ["No saved password (checks only)", false]];
  $("node").replaceChildren(...groups.map(([label, saved]) => { const g = el("optgroup"); g.label = label;
    g.append(...d.nodes.filter(n => n.saved === saved).map(n => { const o = el("option", "", n.name + (n.kind === "room" ? " (room)" : "")); o.value = n.id; return o; })); return g; }).filter(g => g.children.length));
  if (d.nodes.some(n => n.id === keep)) $("node").value = keep;
  if ($("checks").children.length) return;
  const make = (key, [label, v]) => { const b = el("button", "", label); b.onclick = () => control({[key]: v}); return b; };
  $("checks").append(...d.checks.map(a => make("check", a))); $("lines").append(...d.lines.map(a => make("line", a)));
  $("key").append(...d.settings.map(([k, hint]) => { const o = el("option", "", k); o.value = k; o.dataset.hint = hint; return o; }));
  ($("key").onchange = () => { $("value").value = ""; $("value").placeholder = $("key").selectedOptions[0].dataset.hint; })();
}
async function control(what) {
  const node = $("node").value, buttons = document.querySelectorAll("#reps button, #node"), name = $("node").selectedOptions[0]?.textContent;
  if (!node) return false;
  const say = t => { $("out").textContent += t + "\n"; $("out").scrollTop = $("out").scrollHeight; };
  localStorage.node = node; buttons.forEach(b => b.disabled = true);
  try {
    say(`--- ${name}: ${what.check || what.line}`);
    let r = await api("/api/repeater", {node, ...what});
    if (r.ask) { if (!confirm(r.ask)) { say("cancelled; not sent"); return false; } r = await api("/api/repeater", {node, ...what, sure: r.ask}); }
    say(r.text); return true;
  } catch (e) { say(e instanceof TypeError ? "can't reach meshchat" : e.message); return false; }
  finally { buttons.forEach(b => b.disabled = false); }
}
$("read").onclick = () => control({line: "get " + $("key").value});
$("setting").onsubmit = async e => { e.preventDefault(); const v = $("value").value.trim(); if (v && await control({line: `set ${$("key").value} ${v}`})) $("value").value = ""; };
$("other").onsubmit = async e => { e.preventDefault(); const v = $("line").value.trim(); if (v && await control({line: v})) $("line").value = ""; };
$("helpopen").onclick = async () => {
  $("help").showModal(); if ($("helptext").children.length) return;
  try {
    for (const [title, rows] of await api("/api/help")) {
      const h = el("h2", "", title), dl = el("dl"), b = el("button", "", title); b.onclick = () => h.scrollIntoView({block: "start"});
      for (const [name, text] of rows) dl.append(el("dt", "", name), el("dd", "", text));
      $("helplinks").append(b); $("helptext").append(h, dl);
    }
  } catch (e) { $("helptext").textContent = e.message; setTimeout(() => $("helptext").replaceChildren(), 3000); }
};
$("helpclose").onclick = () => $("help").close(); $("help").onclick = e => { if (e.target === $("help")) $("help").close(); };
$("latest").onclick = () => map({route: ""}); $("everyone").onclick = () => map({});
$("text").oninput = count; $("search").oninput = () => state && list();
refresh(); setInterval(() => { if (!document.hidden) refresh(); }, 3000); document.onvisibilitychange = () => { if (!document.hidden) refresh(); };
</script></body></html>
"""
