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
- **Channel picture:** a plugin that suggests a channel may have a `channel.webp` beside `plugin.json`. The channel opens with it, and with the first line of the purpose under it.
- **Note for the agents:** what a plugin writes to `prompt.md` in its data folder is added to the instructions of every conversation, up to 1,200 bytes. It costs tokens in all of them, so keep it for what must always count, and never put text from outside in it. For one channel only there is [`notes/ID.md`](#notes-for-one-channel).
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
- `needs_bbot`: optional array with the [pieces of bbot](#what-a-plugin-needs-of-bbot) that the plugin uses: `say`, `channel`, `silent`, `fresh`.
- `name`: required, matches `[a-z][a-z0-9-]{0,31}`.
- `version`: required, non-empty string without control characters.
- `run`: required, non-empty array of strings (`run[0]` is the executable).
- `build`, `test`: optional string arrays, run in the staging folder during install.
- `commands`: optional array of `{ "name", "description" }`. Names match `[a-z][a-z0-9_]{0,31}`, cannot collide with another plugin or with core commands (`start`, `new`, `stop`, `engine`, `model`, `effort`, `cd`, `channels`, `plugins`, `secret`, `update`, `status`, `help`).
- `tools`: optional array of `{ "name", "description", "input" }`. Names match `[a-z][a-z0-9_]{0,31}`. `input` maps argument names to plain-text descriptions; agents call tools via `bbot call <plugin> <tool> '<json>'`.
- `every`: optional integer seconds for periodic `tick` events. `0` disables ticks; any nonzero value must be `>= 15`.
- `config`: optional array of `{ "key", "description", "secret", "required" }`. Keys match `[a-zA-Z_][a-zA-Z0-9_.-]{0,63}`.
- `channel`: optional `{ "name", "icon", "purpose" }`, a channel that the plugin would like to speak in. bbot offers it to the owner, and the plugin speaks in BBOT until they accept. `name` is required and cannot be `BBOT` or `UPDATES`. `icon` is one of the emoji that Telegram has for topics; any other is left out. `purpose` tells the agent of that channel what to do there. A bbot from before 0.2.0 refuses a manifest with this field.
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
| `tick` | Every `every` seconds in the daemon | `silent` |
| `button` | The owner pressed a button of the plugin | `name` (the `data` of the button), `chat`, `channel` |
| `answer` | A turn that the plugin asked for with a `ref` is over | `name` (the `ref`), `text`, `error`, `channel` |

`channel` and `silent` are there only for a plugin that names them in `needs_bbot`, `button` and `answer` come only to one that names `say`.

**Reply on stdout** (one JSON object; omitted fields default to `""`):

```json
{"text":"18 degrees and sunny","ask":"","error":""}
```

- `text`: Markdown sent to the owner (for `command`/`tick`) or returned to the agent (for `tool`). Empty means nothing to send.
- `ask`: starts an agent turn with this prompt. Ignored for `tool`, where an agent is already asking.
- `error`: reports a failure. A non-empty `error` during `check` aborts installation.
- `say`: several things to say, in one channel or several. See [below](#say-in-channels-with-buttons-and-turns).
- Exit status must be `0`. Any non-zero exit, signal, timeout, oversized stdout, or invalid JSON is treated as an error.

## What a plugin needs of bbot

A plugin that uses one of these pieces names it in `plugin.json`, best right after `api`:

```json
{ "api": 1, "needs_bbot": ["say", "channel", "silent"], "name": "notices" }
```

| Piece | What it gives |
|---|---|
| `say` | `say` in replies, and the events `button` and `answer` |
| `channel` | `"channel": {"id": 4, "name": "Nora"}` in the requests, and `notes/ID.md` |
| `silent` | `"silent": 7200` in a `tick`: the seconds since the owner last wrote or pressed something |
| `fresh` | `"fresh": true` in an `ask`: a turn in [a conversation of its own](#a-conversation-of-its-own) |

A plugin gets only what it names, so one without `needs_bbot` gets the same requests as before these pieces were there.
A bbot that lacks a piece refuses to install the plugin: "this plugin needs 'x', which this bbot does not have. Update bbot first". bbot 0.2.0 and older do not know the field and say `unknown field 'needs_bbot'`.

The `id` of a channel never changes and is never used for another one. Its name is what the owner calls it now. `channel` is left out where there is none: in a group, with channels off, in an `answer` whose channel is deleted, and in a `tick`.
A plugin sees all channels with `"$BBOT_BIN" channel list --json`: `{"on":true,"channels":[{"id":1,"name":"🩸 BBOT","kind":"general","purpose":"","plugins":[]}]}`.

`silent` counts from the first start of bbot if the owner has not written since, and goes on over a restart.

## Say: in channels, with buttons and turns

```json
{
  "say": [
    {
      "channel": 4,
      "text": "Publish this?\n\nWe are back on Monday.",
      "buttons": [[{ "text": "Publish", "data": "yes:17" }, { "text": "No", "data": "no:17" }]]
    },
    { "channel": 5, "ask": "Write the text for Tuesday.", "ref": "text-18", "quiet": true }
  ]
}
```

bbot does the entries in their order. Each has a `text`, an `ask` or both:

- `channel`: the `id` of a channel. Without it, the entry goes where the command or the button was, or where the plugin speaks by itself. What is for a deleted channel goes to BBOT, and with channels off all goes to the one chat.
- `text`: Markdown for the owner.
- `buttons`: rows of `{ "text", "data" }` under the text.
- `replace`: `true` puts this text and its buttons in the place of the message whose button was pressed. Not together with `channel`.
- `ask`, `ref`, `quiet`, `fresh`: [a turn of an agent](#turns-of-its-own).

Limits: 16 entries, 65,536 bytes in all their texts together, 3,000 bytes in a text with buttons, 8 rows of 1 to 4 buttons. A label is cut at 40 characters, `data` has 1 to 24 bytes and `ref` 1 to 64. A reply over a limit or with a field that bbot does not know is refused whole, and the owner sees why. A plugin can say 30 messages a minute. bbot leaves out the rest and tells the owner so once.

What a tool says is said when the turn of its agent ends, and not at all if the owner stops it. In one turn, 16 calls can do that. A tool that is called outside of a turn gets an error.

A tool also has the variables of the agent that calls it. `BBOT_TURN` is the folder of the turn, which goes away with it. If there is a file `no-rest` in it, the owner did not start that turn: a plugin, another channel or the agent itself did. So a plugin can keep for the owner what only they may ask for.

### Buttons

```json
{"api":1,"kind":"button","name":"yes:17","text":"","chat":42,"input":{},"channel":{"id":4,"name":"Nora"}}
```

The reply is like any other. Usually it replaces the message, so that nothing is left to press:

```json
{ "say": [{ "text": "✅ Published.", "replace": true }] }
```

- Only what the owner presses arrives.
- While the plugin works on a press, other presses on that message do not arrive. Once the plugin has replaced the message, only the buttons that it has now count.
- bbot forgets this when it restarts, and after 64 other messages. So put a number of your own in `data`, and look in your data folder whether it is already decided before you do what cannot be undone.
- A button of a plugin that is off or removed, or of a deleted channel, does nothing and says so. After an update of the plugin, old buttons still arrive: answer `data` that you do not know with an `error`.
- Text with buttons begins with "From the plugin **NAME**:", so nobody can take it for a question of bbot.

### Turns of its own

`ask` starts a turn, and `ref` is the name by which the plugin knows its end:

```json
{"api":1,"kind":"answer","name":"text-18","text":"Tuesday is market day.","chat":0,"input":{},"channel":{"id":5,"name":"Ada"},"error":""}
```

`text` is the last message of the agent, cut at 65,536 bytes. If there is none, `error` says why:

| `error` | |
|---|---|
| `stopped` | The owner stopped it, began a new conversation, changed the agent or folder or deleted the channel, or the plugin was turned off before it began |
| `restarted` | bbot ended while the turn waited or ran. What the agent had done by then is done |
| `busy` | 32 turns of the plugin already ran or waited. This comes when there is room again |
| `no channel` | There is no such channel, or not any more |
| `failed: …` | The agent failed |

What bbot promises:

- A `ref` that bbot has noted down gets exactly one `answer`, also after a restart or an update. Only if bbot dies while the plugin runs with an `answer`, the same one comes again.
- Answers come one at a time for each plugin. One that is off gets them once it is on again.
- As long as a `ref` has not had its answer, asking with it again does nothing. So it is safe to repeat an `ask` after a doubt.
- A plugin whose program fails on an `answer` does not get it again. The owner sees the error.
- An `ask` is lost without an answer if bbot dies before it has read the whole reply of the plugin, if the disk cannot save it, or if 64 of the plugin have had no answer yet. The owner is told of the last. Note what you ask for in your data folder, and ask again if nothing comes.

The turn runs in the conversation of its channel, one at a time there. bbot runs two such turns at once for all plugins, with agents of their own, so the owner never waits for one in another channel. What the owner writes in the channel where one runs is next after it, before all that plugins wait for. `/stop` ends that turn, and then what the owner wrote begins.

With `quiet`, the chat shows nothing of the turn, not even that it failed: say what matters when the `answer` comes. Requests for secrets, and what the agent did with `bbot chat` or `bbot channel`, are still shown. `/status` and `/channels` show the turn, and a message of the owner that has to wait for it is told so.

#### A conversation of its own

With `fresh` the agent starts without anything that was said in the channel, and the conversation of the channel goes on afterwards as if the turn had not been. It is for work that must not be biased by what came before, such as a review, and for long work that would fill the conversation. The rest is as in any `ask`: it has the instructions, the agent, the model and the folder of the channel, it takes the place in the line of the channel, and its `answer` is the same. Its agent cannot use `bbot chat`, because that would change the channel. It is a piece of its own: name `fresh` beside `say` in `needs_bbot`. With the `sdk` it is `fresh: .Some(true)`.

The older `ask` beside `text` stays: it shows in the chat, and the plugin does not hear its end.

### Notes for one channel

What a plugin writes to `notes/ID.md` in its data folder, with the `id` of a channel, is added to the instructions of that channel only, up to 1,200 bytes. It needs `channel`.

An agent keeps the instructions that its conversation began with. When they change, bbot repeats all of them once in the next message of that conversation, which costs their tokens again and makes the conversation longer. So write there what changes every few days, and put what changes with every turn in the `ask`. Writing the same text again costs nothing.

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

### Buttons and turns with the `sdk`

This one asks the owner before it publishes a text, and has an agent write one after a day of silence. Its `plugin.json` has `"needs_bbot": ["say", "channel", "silent"]`:

```blood
priv layer Publisher: sdk.Plugin {
    fn command(_ctx: sdk.Context, _name: str, text: str) -> sdk.Reply {
        sdk.Reply.say([sdk.Say { text: "Publish this?\n\n$text", buttons: [[sdk.Button { text: "Publish", data: "yes" }, sdk.Button { text: "No", data: "no" }]] }])
    }

    fn button(ctx: sdk.Context, data: str) -> sdk.Reply {
        let place = if ctx.channel is .Some(c) { " in ${c.name}" } else { "" }
        sdk.Reply.say([sdk.Say { text: if data == "yes" { "✅ Published$place." } else { "Not published." }, replace: true }])
    }

    fn tick(ctx: sdk.Context) -> sdk.Reply {
        if (ctx.silent ?? 0) < 86_400 { return sdk.Reply.ok() }
        sdk.Reply.say([sdk.Say { channel: .Some(4), ask: "Write a short text", ref: "daily", quiet: true }])
    }

    fn answer(_ctx: sdk.Context, ref: str, text: str, error: str) -> sdk.Reply {
        if !error.is_empty() { return sdk.Reply.err("$ref: $error") }
        sdk.Reply.say([sdk.Say { channel: .Some(4), text: text.clone() }])
    }
}
```

Tests make the events with `sdk.Request.button("yes")` and `sdk.Request.answer("daily", "A text")`.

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
