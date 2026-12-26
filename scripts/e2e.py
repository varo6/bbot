#!/usr/bin/env python3
"""Installs a built bbot with install.sh and talks to it through a fake Bot API: python3 scripts/e2e.py BBOT [DIR]

DIR has what scripts/pack-plugins.sh made, to install each plugin by name. Without it, a stand-in plays remind.
Another plays Claude Code. On macOS launchd runs the daemon, as it does for a user. Everything
is in a temporary folder, and nothing leaves the machine.
"""
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OWNER, TOKEN = 42, "1:TEST"
MAC = sys.platform == "darwin"
MACHINE = os.uname().machine
HOST = "macos-arm64" if MAC else "linux-" + ("arm64" if MACHINE == "aarch64" else MACHINE)
ASSET = f"bbot-{HOST}"
PLUGINS = f"plugins-{HOST}.tar.gz"
SERVICE = f"gui/{os.getuid()}/bbot"
ALLOWED_COLORS = {7322096, 16766590, 13338331, 9367192, 16749490, 16478047}
ICON_STICKERS = [
    {"emoji": "💬", "custom_emoji_id": "53201"},
    {"emoji": "📆", "custom_emoji_id": "53202"},
    {"emoji": "📝", "custom_emoji_id": "53203"},
    {"emoji": "💻", "custom_emoji_id": "53204"},
    {"emoji": "🤖", "custom_emoji_id": "53205"},
    {"emoji": "⚡️", "custom_emoji_id": "53206"},
]

CLAUDE = r"""#!/usr/bin/env python3
import json, os, shlex, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[2]
prompt = sys.stdin.read()
with open(root / "seen", "a") as f: f.write(json.dumps([sys.argv, prompt]) + "\n")
def emit(o): print(json.dumps(o), flush=True)
def text(t): emit({"type": "stream_event", "event": {"type": "content_block_delta", "delta": {"type": "text_delta", "text": t}}, "parent_tool_use_id": None})
# Keep a distinct session id per new conversation, or echo the resumed session id.
if "--resume" in sys.argv:
    sid = sys.argv[sys.argv.index("--resume") + 1]
else:
    counter = root / "sid_counter"
    n = int(counter.read_text()) + 1 if counter.exists() else 1
    counter.write_text(str(n))
    sid = f"s{n}"
emit({"type": "system", "subtype": "init", "session_id": sid})
if "WORK" in prompt:
    child = subprocess.Popen(["sh", "-c", 'sleep 300 & echo $! > "$1"; wait', "sh", str(root / "grandchild")])
    while not (root / "grandchild").exists() or not (root / "grandchild").read_text().strip(): time.sleep(0.05)
    (root / "tree").write_text(f"{os.getpid()} {child.pid} {(root / 'grandchild').read_text()}")
    text("working")
    time.sleep(300)
elif "SLOW" in prompt:
    time.sleep(2)
    text("slow answer")
elif "INSTALL" in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    for args in (["plugin", "install", str(root / "echo")], ["call", "echo", "shout", '{"text":"hi"}']):
        done = subprocess.run([bbot, *args], capture_output=True, text=True)
        text(done.stdout + done.stderr)
elif "SECRET " in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    done = subprocess.run([bbot, "plugin", "config", *shlex.split(prompt.split("SECRET ")[1])], capture_output=True, text=True)
    text(done.stdout + done.stderr)
elif "CHAT " in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    done = subprocess.run([bbot, "chat", *shlex.split(prompt.split("CHAT ")[1])], capture_output=True, text=True)
    text(done.stdout + done.stderr)
elif "CHANNELS_MULTI:" in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    out = []
    for line in prompt.split("CHANNELS_MULTI:", 1)[1].strip().splitlines():
        if not line.strip(): continue
        done = subprocess.run([bbot, "channel", *shlex.split(line)], capture_output=True, text=True)
        out.append((done.stdout + done.stderr).strip())
    text("\n".join(out))
elif "CHANNEL " in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    done = subprocess.run([bbot, "channel", *shlex.split(prompt.split("CHANNEL ")[1])], capture_output=True, text=True)
    text(done.stdout + done.stderr)
else:
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "default"
    text(f"you said {prompt.strip().split()[-1]}, {model}, {sid}")
emit({"type": "result", "subtype": "success", "is_error": False})
"""

MANIFEST = {
    "api": 1, "name": "echo", "version": "1.0", "description": "says it louder", "run": ["./run.py"],
    # Leaves a process that bbot has to find by the folder it works in.
    "build": ["perl", "-MPOSIX", "-e", "if (!fork) { setsid; open(F, '>', '../../../stray'); print F $$; close F; exec 'sleep', '300' } sleep 1"],
    "commands": [{"name": "echo", "description": "echo"}],
    "tools": [{"name": "shout", "description": "shout", "input": {"text": "words"}}],
    "config": [{"key": "password", "secret": True}],
}
PLUGIN = """#!/usr/bin/env python3
import json, sys
r = json.load(sys.stdin)
print(json.dumps({"text": "" if r["kind"] == "check" else "LOUD " + (r["text"] or r["input"].get("text", "")).upper()}))
"""


class World:
    """What the fake servers know: Telegram's messages, topics, pictures, and one release."""

    def __init__(self, refuse_topics=False):
        self.seen = threading.Condition()
        self.refuse_topics = refuse_topics
        self.settings = {"has_topics_enabled": False, "has_topic_sidebar": False, "allows_users_to_create_topics": False}
        self.next_topic = 100
        self.topics = {}  # thread_id -> {name, icon_color, icon_custom_emoji_id}
        self.msg_threads = {}  # message_id -> thread_id (or None)
        self.updates, self.said, self.said_items, self.deleted, self.files = [], [], [], [], {}
        self.photos, self.pinned, self.unpinned = [], [], []
        self.calls = []
        # Is asked before every call to Telegram, with its method and how many of them there were. It can
        # return (code, description, seconds to wait) to refuse it, or do harm of its own.
        self.trouble = lambda method, count: None

    def texts(self, thread=None):
        with self.seen:
            return [i["text"] for i in self.said_items if i["thread_id"] == thread]

    def named(self, name):
        with self.seen:
            return [t for t, info in self.topics.items() if name in info["name"]]


def parse_multipart_fields(raw, content_type):
    m = re.search(r"boundary=([^\s;]+)", content_type)
    if not m:
        return {}
    boundary = ("--" + m.group(1)).encode()
    fields = {}
    for part in raw.split(boundary)[1:]:
        if part.startswith(b"--") or b"\r\n\r\n" not in part:
            continue
        head, body = part.split(b"\r\n\r\n", 1)
        body = body.rstrip(b"\r\n")
        nm = re.search(rb'name="([^"]+)"', head)
        if not nm:
            continue
        key = nm.group(1).decode()
        fn = re.search(rb'filename="([^"]+)"', head)
        fields[key] = {"filename": fn.group(1).decode(), "bytes": body} if fn else body.decode("utf-8", "replace")
    return fields


def serve(world):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def answer(self, body, status=200):
            try:
                self.send_response(status)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except BrokenPipeError:
                pass

        def fail(self, code, description, wait=0):
            extra = {"parameters": {"retry_after": wait}} if wait else {}
            self.answer(json.dumps({"ok": False, "error_code": code, "description": description, **extra}).encode(), code)

        def do_GET(self):
            method = self.path.rsplit("/", 1)[1]
            if self.path.startswith(f"/bot{TOKEN}/"):
                with world.seen:
                    if method == "getMe":
                        res = {"id": 9, "username": "test_bot", "first_name": "T", **world.settings}
                        return self.answer(json.dumps({"ok": True, "result": res}).encode())
                    if method == "getForumTopicIconStickers":
                        return self.answer(json.dumps({"ok": True, "result": ICON_STICKERS}).encode())
            body = world.files.get(self.path.strip("/"))
            self.answer(body or b"", 200 if body else 404)

        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            ctype = self.headers.get("Content-Type", "")
            is_mp = "multipart/form-data" in ctype
            data = parse_multipart_fields(raw, ctype) if is_mp else json.loads(raw or b"{}")
            method = self.path.rsplit("/", 1)[1]
            result = True
            with world.seen:
                world.calls.append(method)
                count = world.calls.count(method)
            # Not under the lock, so that one call can hang while others go on.
            if trouble := world.trouble(method, count):
                return self.fail(*trouble)
            with world.seen:
                match method:
                    case "getMe":
                        result = {"id": 9, "username": "test_bot", "first_name": "T", **world.settings}
                    case "setMySettings":
                        if world.refuse_topics:
                            return self.fail(404, "Not Found")
                        for k in ("has_topics_enabled", "has_topic_sidebar", "allows_users_to_create_topics"):
                            if k in data:
                                world.settings[k] = bool(data[k])
                    case "getForumTopicIconStickers":
                        result = ICON_STICKERS
                    case "createForumTopic":
                        if world.refuse_topics:
                            return self.fail(400, "Bad Request: FORUM_NOT_SUPPORTED")
                        if not world.settings["has_topics_enabled"]:
                            return self.fail(400, "Bad Request: the chat is not a forum")
                        name = data.get("name", "")
                        if not name or len(name) > 128:
                            return self.fail(400, "Bad Request: TOPIC_NAME_INVALID")
                        color = data.get("icon_color")
                        if color is not None and color not in ALLOWED_COLORS:
                            return self.fail(400, "Bad Request: ICON_COLOR_INVALID")
                        eid = data.get("icon_custom_emoji_id", "")
                        if eid and not any(s["custom_emoji_id"] == eid for s in ICON_STICKERS):
                            return self.fail(400, "Bad Request: PREMIUM_ACCOUNT_REQUIRED")
                        tid = world.next_topic
                        world.next_topic += 1
                        world.topics[tid] = {"name": name, "icon_color": color, "icon_custom_emoji_id": eid}
                        world.seen.notify_all()
                        result = {"message_thread_id": tid, "name": name}
                        # As if the answer got lost: the topic is there.
                        if trouble := world.trouble("after createForumTopic", tid):
                            return self.fail(*trouble)
                    case "editForumTopic":
                        tid = int(data.get("message_thread_id", 0))
                        if tid not in world.topics:
                            return self.fail(400, "Bad Request: TOPIC_ID_INVALID")
                        if "name" in data:
                            world.topics[tid]["name"] = data["name"]
                        if "icon_custom_emoji_id" in data:
                            world.topics[tid]["icon_custom_emoji_id"] = data["icon_custom_emoji_id"]
                        world.seen.notify_all()
                    case "deleteForumTopic":
                        tid = int(data.get("message_thread_id", 0))
                        if tid not in world.topics:
                            return self.fail(400, "Bad Request: TOPIC_ID_INVALID")
                        del world.topics[tid]
                        world.seen.notify_all()
                    case "getUpdates":
                        fresh = lambda: [u for u in world.updates if u["update_id"] >= data.get("offset", 0)]
                        world.seen.wait_for(fresh, timeout=min(data.get("timeout", 0), 5))
                        result = fresh()
                    case "sendMessage":
                        tid = data.get("message_thread_id")
                        tid_int = int(tid) if tid is not None else None
                        if tid_int is not None and tid_int not in world.topics:
                            return self.fail(400, "Bad Request: message thread not found")
                        world.said.append(data["text"])
                        mid = len(world.said)
                        world.msg_threads[mid] = tid_int
                        world.said_items.append({
                            "chat_id": data.get("chat_id"),
                            "thread_id": tid_int,
                            "text": data["text"],
                            "reply_markup": data.get("reply_markup"),
                        })
                        world.seen.notify_all()
                        result = {"message_id": mid}
                    case "editMessageText":
                        mid = int(data.get("message_id", 0))
                        tid_int = world.msg_threads.get(mid)
                        if tid_int is not None and tid_int not in world.topics:
                            return self.fail(400, "Bad Request: message thread not found")
                        world.said.append(data["text"])
                        world.said_items.append({
                            "chat_id": data.get("chat_id"),
                            "thread_id": tid_int,
                            "text": data["text"],
                            "reply_markup": data.get("reply_markup"),
                        })
                        world.seen.notify_all()
                        result = {"message_id": mid}
                    case "sendPhoto":
                        tid = data.get("message_thread_id")
                        tid_int = int(tid) if tid is not None else None
                        if tid_int is not None and tid_int not in world.topics:
                            return self.fail(400, "Bad Request: message thread not found")
                        mid = len(world.said) + len(world.photos) + 1000
                        world.photos.append({
                            "message_id": mid,
                            "thread_id": tid_int,
                            "photo": data.get("photo"),
                            "caption": data.get("caption", ""),
                        })
                        world.seen.notify_all()
                        result = {"message_id": mid}
                    case "pinChatMessage":
                        world.pinned.append(int(data["message_id"]))
                        world.seen.notify_all()
                    case "unpinChatMessage":
                        world.unpinned.append(int(data["message_id"]))
                        world.seen.notify_all()
                    case "deleteMessage":
                        world.deleted.append(data["message_id"])
            self.answer(json.dumps({"ok": True, "result": result}).encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


def ask(world, text, expected, timeout=30, button=False, thread_id=None, expect_thread="any"):
    """Sends `text` as the owner, or presses the button that carries it, and waits for a message with `expected`."""
    with world.seen:
        before = len(world.said_items)
        n = len(world.updates) + 1
        message = {"message_id": n, "chat": {"id": OWNER, "type": "private"}, "from": {"id": OWNER}}
        if thread_id is not None:
            message["message_thread_id"] = thread_id
            message["is_topic_message"] = True
        if button:
            world.updates.append({"update_id": n, "callback_query": {"id": str(n), "from": {"id": OWNER}, "data": text, "message": message}})
        else:
            world.updates.append({"update_id": n, "message": {**message, "text": text}})
        world.seen.notify_all()

        def matched():
            for item in world.said_items[before:]:
                if expected in item["text"]:
                    if expect_thread == "any" or item["thread_id"] == expect_thread:
                        return True
            return False

        found = world.seen.wait_for(matched, timeout)
        assert found, f"{text!r} (thread={thread_id}) was not answered with {expected!r} (expect_thread={expect_thread}) but with {world.said_items[before:]}"
    print(f"ok: {text} -> {expected}")


def until(what, check, timeout=15):
    end = time.monotonic() + timeout
    while not (value := check()):
        assert time.monotonic() < end, f"not in {timeout} s: {what}"
        time.sleep(0.1)
    print(f"ok: {what}")
    return value


def is_gone(pid):
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return True
    # In a container nobody may have collected it.
    state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout
    return state.startswith("Z")


def start_tree(world, root, thread_id=None):
    (root / "grandchild").unlink(missing_ok=True)
    (root / "tree").unlink(missing_ok=True)
    ask(world, "WORK", "working", thread_id=thread_id)
    return (root / "tree").read_text().split()


def stand_in():
    """An archive that says it is remind (with channel.webp), for when the real ones were not built."""
    manifest = json.loads(Path("plugins/remind/plugin.json").read_text())
    webp = Path("plugins/remind/channel.webp").read_bytes()
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:gz") as tar:
        for name, raw, mode in (
            ("remind/plugin.json", json.dumps(manifest).encode(), 0o644),
            ("remind/remind", PLUGIN.encode(), 0o755),
            ("remind/channel.webp", webp, 0o644),
        ):
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(raw), mode
            tar.addfile(info, io.BytesIO(raw))
    return out.getvalue()


def install_by_name(bbot, env, name):
    """A plugin may miss a program on this machine, and then says so. What it may not do is fail to run."""
    done = subprocess.run([bbot, "plugin", "install", name], env=env, capture_output=True, text=True)
    said = (done.stdout + done.stderr).strip()
    refused = said.startswith("plugin check failed: ") and "crashed" not in said and "timed out" not in said
    assert done.returncode == 0 or refused, said
    print(f"ok: plugin install {name} -> {said}")


def give_secret(world, root, thread_id=None):
    """The agent asks, the owner answers (even in another topic), and the value is in the settings of the plugin and nowhere else."""
    secret = "/s3cret_*x*"
    ask(world, "SECRET echo ask password --why 'to shout louder'", "<code>to shout louder</code>", thread_id=thread_id)
    ask(world, "secret:write:1", "Your next message", button=True, thread_id=thread_id)
    # Type the secret off-topic (no thread_id) to prove secrets are captured across any topic in private chat.
    ask(world, secret, "is saved. I deleted your message.", thread_id=None)
    assert world.deleted == [len(world.updates)], world.deleted
    until("a new turn goes on", lambda: "it is saved. You do not get to see it" in (root / "seen").read_text())
    ask(world, "SECRET echo", "password = ***", thread_id=thread_id)
    holds = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and secret.encode() in p.read_bytes()]
    assert holds == [".bbot/plugins/echo/config.json"], holds
    assert not any(secret in said for said in world.said)


def service_pid():
    shown = subprocess.run(["launchctl", "print", SERVICE], capture_output=True, text=True).stdout
    found = re.search(r"^\tpid = (\d+)", shown, re.M)
    return int(found[1]) if found else 0


class Small:
    """A daemon of its own with a fake Telegram, for one thing that can go wrong."""

    def __init__(self, built, state=None, refuse=False):
        self.root = Path(tempfile.mkdtemp(prefix="bbot-small-")).resolve()
        self.home, self.world, self.built, self.daemon = self.root / ".bbot", World(refuse), built, None
        claude = self.root / ".local/bin/claude"
        claude.parent.mkdir(parents=True)
        claude.write_text(CLAUDE)
        claude.chmod(0o755)
        (self.home / "bin").mkdir(parents=True)
        (self.home / "bin/bbot").symlink_to(built)
        (self.home / "config.json").write_text(json.dumps({"token": TOKEN, "owner": OWNER}))
        if state:
            (self.home / "state.json").write_text(json.dumps(state))
        self.env = {**os.environ, "HOME": str(self.root), "BBOT_HOME": str(self.home), "BBOT_TELEGRAM_API": serve(self.world), "PATH": f"{self.root}/.local/bin:{os.environ['PATH']}"}

    def start(self):
        self.daemon = subprocess.Popen([str(self.built), "run"], env=self.env, stderr=open(self.home / "bbot.log", "a"))

    def stop(self):
        if self.daemon:
            self.daemon.kill()
            self.daemon.wait()

    def topic(self, name):
        return until(f"there is a topic {name}", lambda: self.world.named(name))[-1]

    def __enter__(self):
        return self

    def __exit__(self, failed, *_):
        self.stop()
        if failed:
            print("--- log\n" + (self.home / "bbot.log").read_text())
        shutil.rmtree(self.root)


def check_old_state(built, version):
    """What a version without channels left goes on, also after going back to it and forward again."""
    old = {"offset": 0, "version": "0.1.1", "chats": [{"chat": OWNER, "thread": 0, "session": "legacy-s99", "model": "sonnet"}]}
    with Small(built, old) as b:
        b.start()
        bbot = b.topic("BBOT")
        ask(b.world, "migrated", "you said migrated, sonnet, legacy-s99", thread_id=bbot, expect_thread=bbot)
        updates = b.topic("UPDATES")
        until("the update is told in UPDATES", lambda: any(f"now version {version}" in t for t in b.world.texts(updates)))
        b.stop()
        # As the old version writes it, which knows nothing of channels.
        state = json.loads((b.home / "state.json").read_text())
        (b.home / "state.json").write_text(json.dumps({k: state[k] for k in ("offset", "chats", "announced", "secrets")} | {"version": "0.1.1"}))
        b.start()
        until("the news come once more", lambda: sum("now version" in t for t in b.world.texts(updates)) == 2)
        ask(b.world, "back", "you said back, sonnet, legacy-s99", thread_id=bbot, expect_thread=bbot)
        assert len(b.world.topics) == 2, b.world.topics


def check_refused(built, version):
    """Telegram does not know of topics, and bbot works as it did before them."""
    with Small(built, refuse=True) as b:
        b.start()
        until("a bot without topics says hello", lambda: any("recommend a few" in t for t in b.world.texts()))
        ask(b.world, "plain", "you said plain", expect_thread=None)
        ask(b.world, "/channels", "does not let me have channels", expect_thread=None)
        assert b.world.topics == {} and b.world.calls.count("createForumTopic") == 0, b.world.calls


def check_interrupted(built, version):
    """bbot dies when Telegram has made a topic and bbot does not know it yet."""
    with Small(built) as b:
        b.world.trouble = lambda method, _: b.daemon.kill() if method == "after createForumTopic" else None
        for _ in range(4):
            b.start()
            b.daemon.wait(timeout=10) if len(b.world.topics) < 2 else time.sleep(1)
            b.stop()
        assert len(b.world.topics) == 2, b.world.topics
        b.world.trouble = lambda *_: None
        b.start()
        until("it says hello without a topic", lambda: any("recommend a few" in t for t in b.world.texts()))
        ask(b.world, "/channels", "no place in the sidebar", expect_thread=None)
        ask(b.world, "ch:on", "Channels are on", button=True)
        assert len(b.world.topics) == 3
        copy = min(b.world.topics)
        ask(b.world, "hello", "is no channel of mine", thread_id=copy, expect_thread=copy)
        ask(b.world, f"ch:drop:{copy}", "removed the topic", button=True, thread_id=copy, expect_thread=max(b.world.topics))
        until("the copy is gone", lambda: copy not in b.world.topics)


def check_gone(built, version):
    """A topic goes away while its agent works and notices arrive."""
    with Small(built) as b:
        b.start()
        bbot = b.topic("BBOT")
        ask(b.world, "CHANNELS_MULTI:\nnew Mail --plugins\nnew Mail\nask Mail 'say hi'", "is ready", thread_id=bbot, expect_thread=bbot)
        mail = b.topic("Mail")
        until("the agent of the other channel answers there", lambda: any("you said hi" in t for t in b.world.texts(mail)))
        with b.world.seen:
            b.world.updates.append({"update_id": len(b.world.updates) + 1, "message": {"message_id": 1, "message_thread_id": mail, "is_topic_message": True, "chat": {"id": OWNER, "type": "private"}, "from": {"id": OWNER}, "text": "SLOW"}})
            b.world.seen.notify_all()
        until("the agent works", lambda: "SLOW" in (b.root / "seen").read_text())
        with b.world.seen:
            del b.world.topics[mail]
        ask(b.world, "CHANNELS_MULTI:\nsend Mail n1\nsend Mail n2\nsend Mail n3", "Noted", thread_id=bbot)
        again = until("the channel has another topic", lambda: b.world.named("Mail"))
        until("notices and answer arrive in it", lambda: [t for t in b.world.texts(again[0]) if t in ("n1", "n2", "n3")] == ["n1", "n2", "n3"] and "slow answer" in b.world.texts(again[0]))
        assert len(b.world.named("Mail")) == 1, b.world.topics
        ask(b.world, "still", "you said still, default, s2", thread_id=again[0], expect_thread=again[0])


def check_slow_telegram(built, version):
    """Telegram asks bbot to wait at the first call of each kind, and everything arrives once."""
    with Small(built) as b:
        b.world.trouble = lambda method, count: (429, "Too Many Requests: retry after 1", 1) if count == 1 and method not in ("getUpdates", "after createForumTopic") else None
        b.start()
        bbot = b.topic("BBOT")
        until("a picture, in the end", lambda: b.world.photos)
        ask(b.world, "CHANNELS_MULTI:\nnew Mail --icon 💬\nsend Mail precious", "is ready", thread_id=bbot, expect_thread=bbot)
        mail = b.topic("Mail")
        until("the message arrives", lambda: b.world.texts(mail).count("precious") == 1)
        assert len(b.world.topics) == 2, b.world.topics


def check_off_and_delete(built, version):
    """The owner turns channels off and on, and deletes one."""
    with Small(built) as b:
        b.start()
        bbot = b.topic("BBOT")
        ask(b.world, "CHANNEL new Work", "is ready", thread_id=bbot)
        work = b.topic("Work")
        ask(b.world, "/channels off", "everything is in this one chat", thread_id=bbot, expect_thread=None)
        until("Telegram hides topics", lambda: not b.world.settings["has_topics_enabled"])
        ask(b.world, "single", "you said single, default, s1", expect_thread=None)
        ask(b.world, "CHANNELS_MULTI:\non\nnew Ideas", "is ready")
        assert b.world.settings["has_topics_enabled"] and len(b.world.topics) == 3, b.world.topics
        ask(b.world, "CHANNEL delete Work", "Delete <b>Work</b>?", thread_id=bbot, expect_thread=bbot)
        assert work in b.world.topics
        ask(b.world, "ch:del:2", "is deleted", button=True, thread_id=bbot, expect_thread=bbot)
        until("the topic is gone", lambda: work not in b.world.topics)
        assert not (b.home / "channels/2.json").exists()


def check_small(built, version):
    """All at once: each has a Telegram of its own, and most of the time is spent waiting."""
    checks = [check_old_state, check_refused, check_interrupted, check_gone, check_slow_telegram, check_off_and_delete]
    failed = []

    def run(check):
        try:
            check(built, version)
        except BaseException:
            failed.append(f"{check.__name__}:\n{traceback.format_exc()}")

    threads = [threading.Thread(target=run, args=(c,)) for c in checks]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert not failed, "\n".join(failed)


def main():
    built_path = Path(sys.argv[1]).resolve()
    built = built_path.read_bytes()
    version = subprocess.check_output([str(built_path), "version"], text=True).split()[1]
    assert not MAC or not service_pid(), "a bbot is already running on this Mac"

    check_small(built_path, version)

    # A name that needs care in a shell, in XML and in the output of lsof.
    root = Path(tempfile.mkdtemp(prefix="bbot é & ")).resolve()
    home = root / ".bbot"
    world, daemon = World(), None
    packed = Path(sys.argv[2], PLUGINS).read_bytes() if len(sys.argv) > 2 else stand_in()
    sums = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in {ASSET: built, PLUGINS: packed}.items()).encode()
    url = serve(world)
    release = [{"name": n, "browser_download_url": f"{url}/{n}"} for n in (ASSET, "SHA256SUMS")]
    world.files = {
        "latest": json.dumps({"tag_name": f"v{version}", "assets": release}).encode(),
        ASSET: built,
        "SHA256SUMS": sums,
        f"releases/v{version}/SHA256SUMS": sums,
        f"releases/v{version}/{PLUGINS}": packed,
    }
    env = {**os.environ, "HOME": str(root), "BBOT_HOME": str(home), "BBOT_API_URL": f"{url}/latest", "BBOT_TELEGRAM_API": url}
    env["PATH"] = f"{root}/.local/bin:{env['PATH']}"
    try:
        for path, content in ((root / ".local/bin/claude", CLAUDE), (root / "echo/run.py", PLUGIN)):
            path.parent.mkdir(parents=True)
            path.write_text(content)
            path.chmod(0o755)
        (root / "echo/plugin.json").write_text(json.dumps(MANIFEST))
        print(subprocess.check_output(["sh", "install.sh"], env=env, text=True))
        (home / "config.json").write_text(json.dumps({"token": TOKEN, "owner": OWNER}))

        if MAC:
            subprocess.run(["launchctl", "setenv", "BBOT_TELEGRAM_API", url], check=True)
            subprocess.run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(root / "Library/LaunchAgents/bbot.plist")], check=True)
        else:
            daemon = subprocess.Popen([str(home / "bin/bbot"), "run"], env=env, stderr=open(home / "bbot.log", "w"))

        # 1. First start enables topics and creates 🩸 BBOT with red icon color and pinned picture.
        bbot_tid = until("first start creates BBOT topic", lambda: (world.named("BBOT") or [0])[0])
        assert world.settings == {"has_topics_enabled": True, "has_topic_sidebar": True, "allows_users_to_create_topics": False}, world.settings
        assert world.topics[bbot_tid]["name"] == "🩸 BBOT"
        assert world.topics[bbot_tid]["icon_color"] == 16478047
        until("its picture is pinned", lambda: any(p["thread_id"] == bbot_tid and p["message_id"] in world.pinned for p in world.photos))

        until("a new bbot offers to recommend plugins in BBOT", lambda: any(i["thread_id"] == bbot_tid and "recommend a few" in i["text"] for i in world.said_items))
        ask(world, "recommend", "Good ones to start with", button=True, thread_id=bbot_tid, expect_thread=bbot_tid)

        # 2. Off-topic message and BBOT topic share one context (same session s1) and each answers where written.
        ask(world, "hello", "you said hello, default, s1", thread_id=None, expect_thread=None)
        ask(world, "again", "you said again, default, s1", thread_id=bbot_tid, expect_thread=bbot_tid)

        # 3. Create a second channel Mail with stock picture + send in the SAME turn; verify independent context (s2).
        ask(world, "CHANNELS_MULTI:\nnew Mail --icon 💬 --purpose 'Handle email' --picture work\nsend Mail 'Mail is ready'", "is ready", thread_id=bbot_tid)
        mail_tid = until("Mail topic created", lambda: (world.named("Mail") or [0])[0])
        assert world.topics[mail_tid]["icon_custom_emoji_id"] == "53201"
        until("Mail received stock picture URL and pinned it", lambda: any(p["thread_id"] == mail_tid and p["photo"] == "https://bbot.ptylabs.dev/channels/work.webp" and p["message_id"] in world.pinned for p in world.photos))
        until("Mail received same-turn send", lambda: any(i["thread_id"] == mail_tid and "Mail is ready" in i["text"] for i in world.said_items))
        ask(world, "inbox", "you said inbox, default, s2", thread_id=mail_tid, expect_thread=mail_tid)

        # Update Mail picture to a local WebP file -> old pinned message is unpinned and new one is pinned.
        local_pic = root / "custom.webp"
        local_pic.write_bytes(Path("core/assets/general.webp").read_bytes())
        old_mail_pin = [p["message_id"] for p in world.photos if p["thread_id"] == mail_tid][0]
        ask(world, f"CHANNEL picture Mail {shlex.quote(str(local_pic))}", "has its new picture", thread_id=bbot_tid)
        until("old picture unpinned and new pinned", lambda: old_mail_pin in world.unpinned and any(p["thread_id"] == mail_tid and p["message_id"] != old_mail_pin and p["message_id"] in world.pinned for p in world.photos))

        # Read Mail history from BBOT.
        ask(world, "CHANNEL read Mail --last 5", "Mail is ready", thread_id=bbot_tid)

        # 4. Deleted topic recovery: delete Mail on Telegram, send to it, verify ONE replacement topic is created.
        with world.seen:
            del world.topics[mail_tid]
        ask(world, "CHANNEL send Mail 'after delete'", "after delete", thread_id=bbot_tid)
        mail_tid_new = until("deleted Mail topic recreated once", lambda: [t for t in world.named("Mail") if t != mail_tid])
        until("the message is in it", lambda: any(i["thread_id"] == mail_tid_new[0] and "after delete" in i["text"] for i in world.said_items))

        # 5. Plugin install + channel offer buttons + plugin routing via BBOT_PLUGIN!
        ask(world, "INSTALL", "LOUD HI", thread_id=bbot_tid)
        ask(world, "/echo again", "LOUD AGAIN", thread_id=bbot_tid, expect_thread=bbot_tid)
        give_secret(world, root, thread_id=bbot_tid)
        until("what the build left behind is gone", lambda: is_gone((root / "stray").read_text()))
        ask(world, "/plugins", "Ready to install", thread_id=bbot_tid)
        ask(world, "add:remind", "New plugin", button=True, thread_id=bbot_tid)
        until("remind channel offer shown", lambda: any("ch:own:remind" in json.dumps(i["reply_markup"] or {}) for i in world.said_items))
        ask(world, "ch:own:remind", "is ready", button=True, thread_id=bbot_tid)
        rem_tid = until("Reminders channel created with plugin channel.webp", lambda: (world.named("Reminders") or [0])[0])
        until("Reminders picture pinned", lambda: any(p["thread_id"] == rem_tid and isinstance(p["photo"], dict) and p["message_id"] in world.pinned for p in world.photos))
        # A plugin running `bbot send` (with BBOT_PLUGIN=remind) is routed to Reminders without any change in the plugin!
        subprocess.run([str(home / "bin/bbot"), "send", "Drink water"], env={**env, "BBOT_PLUGIN": "remind"}, check=True)
        until("plugin notice routed to Reminders channel", lambda: any(i["thread_id"] == rem_tid and "Drink water" in i["text"] for i in world.said_items))
        # A slash command is still answered where it was written (BBOT).
        if len(sys.argv) > 2:
            ask(world, "/reminders", "remind", thread_id=bbot_tid, expect_thread=bbot_tid)
            for plugin in sorted(Path("plugins").iterdir()):
                install_by_name(str(home / "bin/bbot"), env, plugin.name)
        else:
            ask(world, "/reminders again", "LOUD AGAIN", thread_id=bbot_tid, expect_thread=bbot_tid)

        # 6. Restart in between keeps channels and sessions; UPDATES channel appears on newer release with buttons.
        if not MAC:
            daemon.terminate()
            daemon.wait(timeout=10)
            # Publish a newer release for the restarted daemon to find on its initial update check.
            world.files["latest"] = json.dumps({"tag_name": "v9.9.9", "body": "Shiny update.", "assets": release}).encode()
            daemon = subprocess.Popen([str(home / "bin/bbot"), "run"], env=env, stderr=open(home / "bbot.log", "a"))
            upd_tid = until("UPDATES channel created lazily on new release", lambda: (world.named("UPDATES") or [0])[0])
            until("UPDATES picture pinned", lambda: any(p["thread_id"] == upd_tid and p["message_id"] in world.pinned for p in world.photos))
            until("UPDATES notice has Update, Later and Skip buttons", lambda: any(
                i["thread_id"] == upd_tid and "v9.9.9" in i["text"] and "later" in json.dumps(i["reply_markup"] or {}) and "skip" in json.dumps(i["reply_markup"] or {})
                for i in world.said_items
            ))
            ask(world, "skip", "about the next version", button=True, thread_id=upd_tid)
            # BBOT kept its session across the restart.
            ask(world, "restarted", "you said restarted, default, s1", thread_id=bbot_tid, expect_thread=bbot_tid)

        # 7. Existing stop / chat / stop-word checks still work inside BBOT.
        tree = start_tree(world, root, thread_id=bbot_tid)
        ask(world, "/stop", "Stopped", thread_id=bbot_tid)
        until("/stop ended the agent and what it started", lambda: all(map(is_gone, tree)))
        ask(world, "CHAT engine gemini", "There is no agent", thread_id=bbot_tid)
        ask(world, "CHAT model opus --then 'how are you'", "you said you, opus", thread_id=bbot_tid)
        tree = start_tree(world, root, thread_id=bbot_tid)
        ask(world, "Para!", "Stopped", thread_id=bbot_tid)
        until("a word stopped the agent too", lambda: all(map(is_gone, tree)))
        ask(world, "para mañana", "you said mañana, opus", thread_id=bbot_tid)

        pid = service_pid() if MAC else daemon.pid
        print("idle memory, KiB:", subprocess.check_output(["ps", "-o", "rss=", "-p", str(pid)], text=True).strip())

        if MAC:
            os.kill(pid, signal.SIGKILL)
            until("launchd started it again", lambda: service_pid() not in (0, pid))
            ask(world, "back", "you said back", thread_id=bbot_tid)
            log = home / "bbot.log"
            assert log.stat().st_mode & 0o777 == 0o600
            assert re.search(r"^\d{4}-\d\d-\d\dT\S+ bbot \S+ is running$", log.read_text(), re.M), log.read_text()
            tree = start_tree(world, root, thread_id=bbot_tid)
            subprocess.run(["launchctl", "bootout", SERVICE], check=True)
            until("the agent ended with the service", lambda: all(map(is_gone, tree)))
    finally:
        if MAC:
            subprocess.run(["launchctl", "bootout", SERVICE], capture_output=True)
            subprocess.run(["launchctl", "unsetenv", "BBOT_TELEGRAM_API"])
        if daemon:
            daemon.kill()
            daemon.wait()
        if (home / "bbot.log").exists():
            print("--- bbot.log\n" + (home / "bbot.log").read_text())
        shutil.rmtree(root)


main()
