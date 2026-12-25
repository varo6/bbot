#!/usr/bin/env python3
"""Installs a built bbot with install.sh and talks to it through a fake Bot API: python3 scripts/e2e.py BBOT

A stand-in plays Claude Code. On macOS launchd runs the daemon, as it does for a user. Everything
is in a temporary folder, and nothing leaves the machine.
"""
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

OWNER, TOKEN = 42, "1:TEST"
MAC = sys.platform == "darwin"
MACHINE = os.uname().machine
ASSET = "bbot-macos-arm64" if MAC else "bbot-linux-" + ("arm64" if MACHINE == "aarch64" else MACHINE)
SERVICE = f"gui/{os.getuid()}/bbot"

CLAUDE = r"""#!/usr/bin/env python3
import json, os, shlex, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[2]
prompt = sys.stdin.read()
def emit(o): print(json.dumps(o), flush=True)
def text(t): emit({"type": "stream_event", "event": {"type": "content_block_delta", "delta": {"type": "text_delta", "text": t}}, "parent_tool_use_id": None})
emit({"type": "system", "subtype": "init", "session_id": "s1"})
if "WORK" in prompt:
    child = subprocess.Popen(["sh", "-c", 'sleep 300 & echo $! > "$1"; wait', "sh", str(root / "grandchild")])
    while not (root / "grandchild").exists() or not (root / "grandchild").read_text().strip(): time.sleep(0.05)
    (root / "tree").write_text(f"{os.getpid()} {child.pid} {(root / 'grandchild').read_text()}")
    text("working")
    time.sleep(300)
elif "INSTALL" in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    for args in (["plugin", "install", str(root / "echo")], ["call", "echo", "shout", '{"text":"hi"}']):
        done = subprocess.run([bbot, *args], capture_output=True, text=True)
        text(done.stdout + done.stderr)
elif "CHAT " in prompt:
    bbot = str(root / ".bbot/bin/bbot")
    done = subprocess.run([bbot, "chat", *shlex.split(prompt.split("CHAT ")[1])], capture_output=True, text=True)
    text(done.stdout + done.stderr)
else:
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "default"
    text("you said " + prompt.strip().split()[-1] + ", " + model)
emit({"type": "result", "subtype": "success", "is_error": False})
"""

MANIFEST = {
    "api": 1, "name": "echo", "version": "1.0", "description": "says it louder", "run": ["./run.py"],
    # Leaves a process that bbot has to find by the folder it works in.
    "build": ["perl", "-MPOSIX", "-e", "if (!fork) { setsid; open(F, '>', '../../../stray'); print F $$; close F; exec 'sleep', '300' } sleep 1"],
    "commands": [{"name": "echo", "description": "echo"}],
    "tools": [{"name": "shout", "description": "shout", "input": {"text": "words"}}],
}
PLUGIN = """#!/usr/bin/env python3
import json, sys
r = json.load(sys.stdin)
print(json.dumps({"text": "" if r["kind"] == "check" else "LOUD " + (r["text"] or r["input"].get("text", "")).upper()}))
"""


class World:
    """What the fake servers know: Telegram's messages, and one release."""

    def __init__(self):
        self.seen = threading.Condition()
        self.updates, self.said, self.files = [], [], {}


def serve(world):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def answer(self, body):
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.answer(world.files[self.path.strip("/")])

        def do_POST(self):
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            result = True
            with world.seen:
                match self.path.rsplit("/", 1)[1]:
                    case "getMe":
                        result = {"id": 9, "username": "test_bot", "first_name": "T"}
                    case "getUpdates":
                        fresh = lambda: [u for u in world.updates if u["update_id"] >= data.get("offset", 0)]
                        world.seen.wait_for(fresh, timeout=min(data.get("timeout", 0), 5))
                        result = fresh()
                    case "sendMessage" | "editMessageText":
                        world.said.append(data["text"])
                        world.seen.notify_all()
                        result = {"message_id": len(world.said)}
            self.answer(json.dumps({"ok": True, "result": result}).encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


def ask(world, text, expected, timeout=30):
    """Sends `text` as the owner and waits for a message with `expected`."""
    with world.seen:
        before = len(world.said)
        n = len(world.updates) + 1
        world.updates.append({"update_id": n, "message": {"message_id": n, "chat": {"id": OWNER, "type": "private"}, "from": {"id": OWNER}, "text": text}})
        world.seen.notify_all()
        found = world.seen.wait_for(lambda: any(expected in s for s in world.said[before:]), timeout)
        assert found, f"{text!r} was not answered with {expected!r} but with {world.said[before:]}"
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


def start_tree(world, root):
    (root / "grandchild").unlink(missing_ok=True)
    (root / "tree").unlink(missing_ok=True)
    ask(world, "WORK", "working")
    return (root / "tree").read_text().split()


def service_pid():
    shown = subprocess.run(["launchctl", "print", SERVICE], capture_output=True, text=True).stdout
    found = re.search(r"^\tpid = (\d+)", shown, re.M)
    return int(found[1]) if found else 0


def main():
    built = Path(sys.argv[1]).read_bytes()
    version = subprocess.check_output([str(Path(sys.argv[1]).resolve()), "version"], text=True).split()[1]
    assert not MAC or not service_pid(), "a bbot is already running on this Mac"

    # A name that needs care in a shell, in XML and in the output of lsof.
    root = Path(tempfile.mkdtemp(prefix="bbot é & ")).resolve()
    home = root / ".bbot"
    world, daemon = World(), None
    url = serve(world)
    release = [{"name": n, "browser_download_url": f"{url}/{n}"} for n in (ASSET, "SHA256SUMS")]
    world.files = {
        "latest": json.dumps({"tag_name": f"v{version}", "assets": release}).encode(),
        ASSET: built,
        "SHA256SUMS": f"{hashlib.sha256(built).hexdigest()}  {ASSET}\n".encode(),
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
            daemon = subprocess.Popen([str(home / "bin/bbot"), "run"], env=env)
        ask(world, "hello", "you said hello")
        ask(world, "INSTALL", "LOUD HI")
        ask(world, "/echo again", "LOUD AGAIN")
        until("what the build left behind is gone", lambda: is_gone((root / "stray").read_text()))
        tree = start_tree(world, root)
        ask(world, "/stop", "Stopped")
        until("/stop ended the agent and what it started", lambda: all(map(is_gone, tree)))
        ask(world, "CHAT engine gemini", "There is no agent")
        ask(world, "CHAT model opus --then 'how are you'", "you said you, opus")
        tree = start_tree(world, root)
        ask(world, "Para!", "Stopped")
        until("a word stopped the agent too", lambda: all(map(is_gone, tree)))
        ask(world, "para mañana", "you said mañana, opus")
        pid = service_pid() if MAC else daemon.pid
        print("idle memory, KiB:", subprocess.check_output(["ps", "-o", "rss=", "-p", str(pid)], text=True).strip())

        if MAC:
            os.kill(pid, signal.SIGKILL)
            until("launchd started it again", lambda: service_pid() not in (0, pid))
            ask(world, "back", "you said back")
            log = home / "bbot.log"
            assert log.stat().st_mode & 0o777 == 0o600
            assert re.search(r"^\d{4}-\d\d-\d\dT\S+ bbot \S+ is running$", log.read_text(), re.M), log.read_text()
            tree = start_tree(world, root)
            subprocess.run(["launchctl", "bootout", SERVICE], check=True)
            until("the agent ended with the service", lambda: all(map(is_gone, tree)))
    finally:
        if MAC:
            subprocess.run(["launchctl", "bootout", SERVICE], capture_output=True)
            subprocess.run(["launchctl", "unsetenv", "BBOT_TELEGRAM_API"])
            if (home / "bbot.log").exists():
                print("--- bbot.log\n" + (home / "bbot.log").read_text())
        if daemon:
            daemon.kill()
            daemon.wait()
        shutil.rmtree(root)


main()
