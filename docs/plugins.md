# Writing bbot plugins

A plugin is a folder containing a `plugin.json` manifest and a program in any language.
bbot runs one process per event, writes one JSON object to stdin, reads one JSON object from stdout, and waits for it to exit.

## Runtime contract

- **Working directory:** the plugin's immutable version folder (`$BBOT_HOME/plugins/<name>/versions/<n>`).
- **Environment variables:**
  - `BBOT_PLUGIN` — the name of the plugin. `bbot send` finds the channel of the plugin by it.
  - `BBOT_PLUGIN_CONFIG` — path to `$BBOT_HOME/plugins/<name>/config.json` (mode `0600`, JSON object of string values; may not exist until a key is set).
  - `BBOT_PLUGIN_DATA` — path to `$BBOT_HOME/plugins/<name>/data/` (persists across upgrades and rollbacks).
  - `BBOT_BIN` — path to the `bbot` binary.
- **Channel picture:** a plugin that suggests a channel may have a `channel.webp` beside `plugin.json`. The channel opens with it, pinned, and with the first line of the purpose under it.
- **Note for the agents:** what a plugin writes to `prompt.md` in its data folder is added to the instructions of every conversation, up to 1,200 bytes. It costs tokens in all of them, so keep it for what must always count, and never put text from outside in it.
- **Limits:** 60 seconds per invocation, 1 MiB maximum stdout reply. On timeout, oversized reply, or exit, bbot kills the entire process group. The reply counts when the program exits, so a child left in the background does not delay it, but does not survive either.
- **Systems:** bbot runs on Linux and macOS. A plugin that cannot work on one of them, or lacks a program it needs, says so in its answer to `check`, and is then not installed.
- **Secrets:** never print or log secret config values. bbot masks keys marked `"secret": true` whenever config is listed. Mark every password, token and API key so: an agent can then have the owner give it with `bbot plugin config NAME ask KEY --why TEXT`, and [never sees the value](architecture.md#asking-for-a-secret). The owner reads the `description` of the key there, so say what it is and where to get it. If there can be several, such as a password for each account, declare `password` and keep the others as `password.NAME`: they can be asked for too.

## Manifest (`plugin.json`)

```json
{
  "api": 1,
  "name": "weather",
  "version": "0.1.0",
  "description": "Weather by city",
  "run": ["./weather"],
  "build": ["sh", "-c", "(test -f package.lock || blood pkg lock) && blood pkg fetch && blood build -o weather"],
  "test": ["blood", "test"],
  "commands": [
    { "name": "weather", "description": "Forecast for a city" }
  ],
  "tools": [
    {
      "name": "forecast",
      "description": "Forecast for a city",
      "input": { "city": "city name" }
    }
  ],
  "every": 0,
  "config": [
    { "key": "units", "description": "metric or imperial", "secret": false, "required": false },
    { "key": "api_key", "description": "API token", "secret": true, "required": true }
  ]
}
```

Validation rules:

- `api`: required, must be `1`.
- `name`: required, matches `[a-z][a-z0-9-]{0,31}`.
- `version`: required, non-empty string without control characters.
- `run`: required, non-empty array of strings (`run[0]` is the executable).
- `build`, `test`: optional string arrays, run in the staging folder during install.
- `commands`: optional array of `{ "name", "description" }`. Names match `[a-z][a-z0-9_]{0,31}`, cannot collide with another plugin or with core commands (`start`, `new`, `stop`, `engine`, `model`, `effort`, `cd`, `channels`, `plugins`, `secret`, `update`, `status`, `help`).
- `tools`: optional array of `{ "name", "description", "input" }`. Names match `[a-z][a-z0-9_]{0,31}`. `input` maps argument names to plain-text descriptions; agents call tools via `bbot call <plugin> <tool> '<json>'`.
- `every`: optional integer seconds for periodic `tick` events. `0` disables ticks; any nonzero value must be `>= 15`.
- `config`: optional array of `{ "key", "description", "secret", "required" }`. Keys match `[a-zA-Z_][a-zA-Z0-9_.-]{0,63}`.
- `channel`: optional `{ "name", "icon", "purpose" }`, a channel that the plugin would like to speak in. bbot offers it to the owner, and the plugin speaks in BBOT until they accept. `name` is required and cannot be `BBOT` or `UPDATES`. `icon` is one of the emoji that Telegram has for topics; any other is left out. `purpose` tells the agent of that channel what to do there. A bbot from before 0.1.16 refuses a manifest with this field.
- Unknown fields and duplicate keys are rejected.

## Wire protocol

**Request on stdin** (one JSON object):

```json
{"api":1,"kind":"command","name":"weather","text":"Madrid","chat":42,"input":{}}
```

| `kind` | When bbot sends it | Fields used |
|---|---|---|
| `check` | During `bbot plugin install` before activation | None; reply with empty `error` to pass |
| `command` | Owner sent `/<name> <text>` in Telegram | `name`, `text`, `chat` |
| `tool` | Agent ran `bbot call <plugin> <name> '<json>'` | `name`, `input`, `chat` |
| `tick` | Every `every` seconds in the daemon | None |

**Reply on stdout** (one JSON object; omitted fields default to `""`):

```json
{"text":"18 degrees and sunny","ask":"","error":""}
```

- `text`: Markdown sent to the owner (for `command`/`tick`) or returned to the agent (for `tool`). Empty means nothing to send.
- `ask`: starts an agent turn with this prompt. Ignored for `tool`, where an agent is already asking.
- `error`: reports a failure. A non-empty `error` during `check` aborts installation.
- Exit status must be `0`. Any non-zero exit, signal, timeout, oversized stdout, or invalid JSON is treated as an error.

## Example 1: Blood plugin (using `sdk`)

Create a starter with `bbot plugin new hello` (writes to `$BBOT_HOME/workspace/src/hello`).
The `sdk` package is pure (`caps: []`), so no extra capability grants are required on the dependency.

`package.blood`:

```blood
Package {
    name: "hello"
    entry: "hello.main"
    deps: [
        Dep { name: "sdk", source: .Git { url: "https://github.com/varo6/bbot.git", tag: "v0.1.0", path: "sdk" } }
    ]
    caps: [.Env, .Fs, .Stdio]
}
```

`plugin.json`:

```json
{
  "api": 1,
  "name": "hello",
  "version": "0.1.0",
  "description": "hello plugin for bbot",
  "run": ["./hello"],
  "build": ["sh", "-c", "(test -f package.lock || blood pkg lock) && blood pkg fetch && blood build -o hello"],
  "test": ["blood", "test"],
  "commands": [
    { "name": "hello", "description": "Greet a person" }
  ],
  "tools": [
    { "name": "greet", "description": "Greet a person by name", "input": { "name": "person to greet" } }
  ],
  "every": 0,
  "config": [
    { "key": "greeting", "description": "Greeting prefix", "secret": false, "required": false }
  ]
}
```

`main.blood`:

```blood
namespace hello

@derive(std.Json)
priv struct Config {
    pub greeting: str = "Hello"
}

@derive(std.Json)
priv struct GreetInput {
    pub name: str = "world"
}

/// The host is out of reach in here until the layer names it: `layer Handler: sdk.Plugin needs { std.sys.Fs }`,
/// and the same for `std.sys.Clock`, `Random`, `Process` and others. List it in `caps` in package.blood too,
/// and let the tests `provide { std.sys.Host, Handler }`.
priv layer Handler: sdk.Plugin {
    fn check(_ctx: sdk.Context) -> sdk.Reply {
        sdk.Reply.ok()
    }

    fn command(ctx: sdk.Context, _name: str, text: str) -> sdk.Reply {
        let cfg = ctx.config<Config>() catch { e => return sdk.Reply.err(e.message) }
        let who = text.trim()
        let target = if who.is_empty() { "world" } else { who }
        sdk.Reply.text("${cfg.greeting}, ${target}!")
    }

    fn tool(ctx: sdk.Context, name: str, input: sdk.Input) -> sdk.Reply {
        if name != "greet" {
            return sdk.Reply.err("unknown tool: ${name}")
        }
        let cfg = ctx.config<Config>() catch { e => return sdk.Reply.err(e.message) }
        let args = input.decode<GreetInput>() catch { e => return sdk.Reply.err(e.message) }
        sdk.Reply.text("${cfg.greeting}, ${args.name}!")
    }
}

pub fn main() -> u8 {
    provide { std.sys.Host, Handler } {
        let cfg_path = std.sys.Env.var("BBOT_PLUGIN_CONFIG") ?? ""
        let cfg_json = if cfg_path.is_empty() {
            "{}"
        } else {
            (try std.sys.Fs.read_text(cfg_path)).ok() ?? "{}"
        }
        let data_dir = std.sys.Env.var("BBOT_PLUGIN_DATA") ?? ""
        let bbot_bin = std.sys.Env.var("BBOT_BIN") ?? "bbot"
        let ctx = sdk.Context { config_path: cfg_path, config_json: cfg_json, data_dir, bbot_bin }
        let raw = (try std.sys.Stdio.read_all_bytes(sdk.MAX_REQUEST_BYTES)).ok() ?? std.bytes.Bytes.new()
        let out = sdk.serve_bytes(ctx, raw.view_of())
        try { std.sys.Stdio.write_out(out)?; 0 } catch { _ => 1 }
    }
}
```

`main_tests.blood`:

```blood
namespace hello

test "hello handles check, command and tool" {
    provide { Handler } {
        let ctx = sdk.Context.for_test(r#"{"greeting":"Hi"}"#)
        assert sdk.dispatch(ctx, sdk.Request.check()) == sdk.Reply.ok()
        assert sdk.dispatch(ctx, sdk.Request.command("hello", "bbot")) == sdk.Reply.text("Hi, bbot!")
        let inp = sdk.Input.from_json(r#"{"name":"Ada"}"#)?
        assert sdk.dispatch(ctx, sdk.Request.tool("greet", move inp)) == sdk.Reply.text("Hi, Ada!")
    }
}
```

To read or write files in `BBOT_PLUGIN_DATA`, resolve paths with `ctx.data_path("notes.json")?` (which rejects `..` escapes) and use `std.sys.Fs` together with `sdk.decode_data<T>` / `sdk.encode_data`.

### Where the `sdk` package comes from

Starters take it from `https://github.com/varo6/bbot.git`, folder `sdk`, at the tag of the bbot that wrote them: bbot 0.2.0 writes `tag: "v0.2.0"`.
To try a starter before that tag is published, set `BBOT_SDK_GIT_URL` to a repository that already has it, for example `file:///path/to/bbot`.

### Working on a Blood plugin

Edit in `$BBOT_HOME/workspace/src/<name>`, run `blood test` there, and install when it passes.
Blood keeps a build store for each folder by itself, so there is no variable to set.
Never set `BLOOD_DB`: a store builds the folder it was made for, so sharing one between plugins gives a plugin the program of another. bbot removes the variable from the builds it runs. On Linux arm64 it sets `BLOOD_CPU=generic` for them, unless you set another value, because what Blood builds by default does not run on a Raspberry Pi 4.

## Example 2: Python plugin

No build step is needed; `run` invokes `python3` directly.

`plugin.json`:

```json
{
  "api": 1,
  "name": "notes",
  "version": "0.1.0",
  "description": "Save and list short notes",
  "run": ["python3", "notes.py"],
  "test": ["python3", "test_notes.py"],
  "commands": [
    { "name": "note", "description": "Save a note or list saved notes" }
  ],
  "tools": [
    { "name": "add_note", "description": "Append a note", "input": { "body": "note text" } },
    { "name": "list_notes", "description": "Return all saved notes", "input": {} }
  ],
  "every": 0,
  "config": []
}
```

`notes.py`:

```python
import json
import os
import sys
from pathlib import Path


def notes_file() -> Path:
    data_dir = Path(os.environ["BBOT_PLUGIN_DATA"])
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "notes.json"


def load_notes() -> list[str]:
    path = notes_file()
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_notes(items: list[str]) -> None:
    path = notes_file()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(items), encoding="utf-8")
    tmp.replace(path)


def handle(req: dict) -> dict:
    kind = req.get("kind")
    if kind == "check":
        return {"text": "", "ask": "", "error": ""}
    if kind == "command":
        body = req.get("text", "").strip()
        items = load_notes()
        if not body:
            text = "\n".join(f"- {n}" for n in items) if items else "No notes yet."
            return {"text": text, "ask": "", "error": ""}
        items.append(body)
        save_notes(items)
        return {"text": f"Saved note #{len(items)}.", "ask": "", "error": ""}
    if kind == "tool":
        name = req.get("name")
        inp = req.get("input") or {}
        if name == "add_note":
            body = str(inp.get("body", "")).strip()
            if not body:
                return {"text": "", "ask": "", "error": "body is required"}
            items = load_notes()
            items.append(body)
            save_notes(items)
            return {"text": f"Saved note #{len(items)}.", "ask": "", "error": ""}
        if name == "list_notes":
            items = load_notes()
            return {"text": "\n".join(items), "ask": "", "error": ""}
        return {"text": "", "ask": "", "error": f"unknown tool: {name}"}
    return {"text": "", "ask": "", "error": ""}


if __name__ == "__main__":
    reply = handle(json.load(sys.stdin))
    print(json.dumps(reply))
```

`test_notes.py`:

```python
import json
import os
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as tmp:
    env = {**os.environ, "BBOT_PLUGIN_DATA": tmp, "BBOT_PLUGIN_CONFIG": os.path.join(tmp, "config.json")}
    for req, expect in [
        ({"api": 1, "kind": "check"}, ""),
        ({"api": 1, "kind": "tool", "name": "add_note", "input": {"body": "buy milk"}}, "Saved note #1."),
        ({"api": 1, "kind": "tool", "name": "list_notes", "input": {}}, "buy milk"),
    ]:
        out = subprocess.check_output(["python3", "notes.py"], input=json.dumps(req), text=True, env=env)
        reply = json.loads(out)
        assert reply["error"] == "", reply
        assert reply["text"] == expect, reply
```

## Install, rollback and lifecycle

```sh
bbot plugin new hello
bbot plugin install ~/.bbot/workspace/src/hello
bbot plugin install remind
bbot plugin list
echo "Hola" | bbot plugin config hello set greeting
bbot call hello greet '{"name":"Ada"}'
bbot plugin rollback hello
bbot plugin remove hello
```

`install` takes the folder of a plugin, or the name of a ready one. The ready ones are those in [`plugins/`](../plugins), which every release of bbot carries built and tested, so they need neither Blood nor clang. `bbot plugin list` shows them.

What `install` does with a folder:

1. Waits for any other build. Undo, settings, removal and calls do not wait for a build, only for the moment in which another command changes the installed plugins.
2. Kills what an interrupted build left running in the build folder and empties it.
3. Copies the source folder there, without `.git` and `.blood`. It refuses links that leave the source folder, anything that is not a file, folder or link, names that are not UTF-8, and sources over 512 MiB or 50 000 entries.
4. Runs `build` (5 minutes at most), runs `test` (2 minutes), and sends a `check` event. Processes that `build` or `test` leave behind are killed. Any failure ends here, with the active version untouched.
5. Moves the result to `versions/<n>` with a number that was never used, then switches `previous` and `current`, each with a rename. A crash leaves the old version or the new one active.
6. Removes old versions, except the newest 3, `current` and `previous`.

All plugins are built in the same folder, `$BBOT_HOME/plugins/.build`, one at a time. Blood ties its store to a folder, so this is what makes a second install quick. The folder is replaced after 25 builds to keep that store small. Do not work in it.

With a name, it downloads the plugin from the release of the bbot that runs, compares it with its checksum, unpacks it and goes on from the `check` event. If the current folder holds one with that name, it installs that folder.

### Updates of ready plugins

After an update of bbot, a button installs the later versions of the ready plugins you have. `/plugins` has it too, and in a terminal `bbot plugin install NAME` does it for one. Settings and data stay, and Undo goes back.

Only a version that came from a release and is still as it came is updated like this. One that you or the agent installed from a folder or changed is yours. To go from yours to the ready one, install it by name.

To change a ready plugin, copy its folder from this repository, at the tag of your bbot, to `$BBOT_HOME/workspace/src/<name>`, change it and install that folder.

### Undo

The Undo button goes back to the previous version. A plugin without one is turned off: it does nothing, and its versions, settings and data stay. `/plugins` and `bbot plugin rollback NAME` turn it on again. Only `bbot plugin remove NAME` deletes data.

### Damaged plugins

A plugin whose files no longer load (no `current`, an unreadable `plugin.json`, a manifest for another name) does not affect the others. Calling it says what is wrong with it. To repair it:

- `bbot plugin install DIR`, or `NAME` for a ready one, puts a new version in place, and keeps the last version that still loads as the one to go back to.
- `bbot plugin rollback NAME` returns to the previous version. It refuses if that one is damaged too.
- `bbot plugin remove NAME` deletes it, with its settings and data.
