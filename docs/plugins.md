# Writing bbot plugins

A plugin is a folder containing a `plugin.json` manifest and a program in any language.
bbot runs one process per event, writes one JSON object to stdin, reads one JSON object from stdout, and waits for it to exit.

## Runtime contract

- **Working directory:** the plugin's immutable version folder (`$BBOT_HOME/plugins/<name>/versions/<n>`).
- **Environment variables:**
  - `BBOT_PLUGIN_CONFIG` — path to `$BBOT_HOME/plugins/<name>/config.json` (mode `0600`, JSON object of string values; may not exist until a key is set).
  - `BBOT_PLUGIN_DATA` — path to `$BBOT_HOME/plugins/<name>/data/` (persists across upgrades and rollbacks).
  - `BBOT_BIN` — path to the `bbot` binary.
- **Limits:** 60 seconds per invocation, 1 MiB maximum stdout reply. On timeout, oversized reply, or exit, bbot kills the entire process group.
- **Secrets:** never print or log secret config values. bbot masks keys marked `"secret": true` whenever config is listed.

## Manifest (`plugin.json`)

```json
{
  "api": 1,
  "name": "weather",
  "version": "0.1.0",
  "description": "Weather by city",
  "run": ["./weather"],
  "build": ["sh", "-c", "(test -f package.lock || blood pkg lock) && blood build -o weather"],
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
- `commands`: optional array of `{ "name", "description" }`. Names match `[a-z][a-z0-9_]{0,31}`, cannot collide with another plugin or with core commands (`new`, `stop`, `engine`, `model`, `effort`, `cd`, `plugins`, `update`, `status`, `help`).
- `tools`: optional array of `{ "name", "description", "input" }`. Names match `[a-z][a-z0-9_]{0,31}`. `input` maps argument names to plain-text descriptions; agents call tools via `bbot call <plugin> <tool> '<json>'`.
- `every`: optional integer seconds for periodic `tick` events. `0` disables ticks; any nonzero value must be `>= 15`.
- `config`: optional array of `{ "key", "description", "secret", "required" }`. Keys match `[a-zA-Z_][a-zA-Z0-9_.-]{0,63}`.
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
  "build": ["sh", "-c", "(test -f package.lock || blood pkg lock) && blood build -o hello"],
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

### Release requirement for the Git SDK reference

Starters generated by `bbot plugin new` point at:

- URL: `https://github.com/varo6/bbot.git`
- Tag: `v0.1.0` (`app.DEFAULT_SDK_GIT_TAG`)
- Path: `sdk`

Before a release goes out, that Git tag must exist on `https://github.com/varo6/bbot.git` and contain `sdk/package.blood` (`caps: []`) and `sdk/sdk.blood`.
For offline or pre-release testing, set `BBOT_SDK_GIT_URL` (for example `file:///path/to/local/bbot-repo`) and optionally `BBOT_SDK_GIT_TAG`, or override `PluginStore.sdk_source` in code.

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
bbot plugin list
echo "Hola" | bbot plugin config hello set greeting
bbot call hello greet '{"name":"Ada"}'
bbot plugin rollback hello
bbot plugin remove hello
```

What `install` guarantees:

1. Acquires an exclusive lock under `$BBOT_HOME/plugins/.install.lock` so concurrent installs serialize.
2. Cleans any staging directories left behind by an earlier crash.
3. Copies the source folder into staging, skipping `.git` and `.blood` and refusing symlinks that point outside the source folder.
4. Runs `build`, runs `test`, and sends a `check` event in staging. Any failure aborts and leaves the active version untouched.
5. Atomically moves staging into `versions/<n>` (strictly increasing, never reused), updates `previous` then `current` via temporary symlink + `rename`, and prunes older versions while keeping the newest 3 plus `current` and `previous`.
