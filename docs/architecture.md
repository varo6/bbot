# Architecture

bbot is a small Telegram front end for coding agents that are already installed and signed in on the machine. It has no agent loop, no model API and no API keys of its own. The core stays small, and everything else is a plugin.

## A message, end to end

1. The daemon long-polls Telegram and drops every update that does not come from the owner.
2. A slash command goes to the core or to the plugin that declares it. Anything else becomes a turn.
3. A turn starts one agent process, feeds the prompt on stdin and reads newline-delimited JSON from stdout.
4. Text is streamed into one Telegram message by editing it. The process exits when the turn ends.

There is no resident agent process, so an idle bbot is a single process waiting on a socket.

One loop owns all the state and never touches the network. A poller feeds it updates, a fixed set of workers runs agents and plugins, two more run the turns that plugins ask for, and one sender delivers what the loop says, in order. While a turn runs, a second task shows its progress, so a slow Telegram does not hold up the agent or `/stop`.

Set `BBOT_TELEGRAM_API` to try the daemon against a fake Bot API on the same machine. Plain HTTP and private addresses are allowed only then, ready plugins come from `/releases` on that server, and the news of updates from `/latest`.

## Packages

| Package | What it holds | Host access |
|---|---|---|
| `core` | Types, decoders, state machines, formatting | None (`caps: []`) |
| `app` | The `bbot` binary: network, processes, files | Yes |
| `sdk` | Helpers for plugins written in Blood | None (`caps: []`) |
| `e2e` | Installs a built bbot and talks to it, with a fake Telegram and a stand-in for Claude Code | Yes |

Anything that can be a pure function lives in `core`, where it is covered by property tests and, for state machines, by exhaustive model checking with `verify`.

### Commands in the owner's own words

What a slash command does also works when the owner asks an agent for it. The daemon alone owns the state, and the agent is a process of a turn that is running, so a request goes like this:

1. For every turn the daemon makes a private folder, `turns/CHAT_TOPIC_TURN_START`, and names it to the agent in `BBOT_TURN`. That says which chat it is: the agent cannot get it wrong.
2. `bbot chat COMMAND` checks the value with the code of the slash command, so an unknown agent, one that is not installed or a missing folder is refused at once. Then it writes the file `COMMAND` in that folder, under a temporary name first.
3. When the turn ends, after its answer is in the chat, the daemon renames the folder, which closes it, and does what it finds with the functions of the slash commands. Each says in the chat what it changed. An agent of a turn that is over finds no folder and is told that nothing was changed.
4. `--then TEXT` is the rest of what the owner wanted. It starts the next turn, in front of the messages that waited, and is shown in the chat. That turn begins once the notices about the change are sent, or its answer could stand above them. A turn that is such a rest cannot leave another one, so agents cannot keep themselves going.

A folder is deleted once its settings are saved, and one with a rest when the turn of that rest begins. A daemon that was killed finds the folders that are left when it starts and does what they say. Doing a setting twice changes nothing, and a rest that has begun is not begun again, like any message.

`/stop`, `/new` and a change of agent or folder drop what the turn had asked for, and the owner is told. `/model` and `/effort` replace the same request.

A message that is only a word such as "stop" or "para" counts as `/stop` while an agent works in that chat. It would wait behind the very work it is meant to stop.

| Command | In words |
|---|---|
| `/new`, `/engine`, `/model`, `/effort`, `/cd` | `bbot chat new`, `engine`, `model`, `effort`, `cd` |
| `/channels` | `bbot channel list`, `new`, `rename`, `icon`, `purpose`, `plugins`, `picture`, `delete`, `read`, `ask`, `send`, `on`, `off` |
| `/update` | `bbot chat update`, which is the button. `bbot update` does the same inside a turn. `bbot update --check` only looks |
| `/status` | `bbot chat status`, which answers at once |
| `/stop` | One of the words above. Agents have no command for it |
| `/plugins` and its undo button | `bbot plugin list`, and `bbot plugin rollback NAME`, which the owner sees with an undo of its own |
| `/help` | The agent knows from its instructions and `bbot chat` |
| Settings of a plugin | `bbot plugin config NAME` |
| `/secret` | None. bbot answers it itself, so it tells a real [request](#asking-for-a-secret) from a message that looks like one |

This gives an agent that was misled by a page or a mail no power over the machine that it did not have: it could already change these files or replace bbot. New is an easy way to leave a lasting change in its chat, such as another model or a folder whose instructions the next agent will read, and to start one more turn. Each of them shows in the chat.

### Channels

A channel is a topic in the owner's private chat, with a conversation, model, effort and folder of its own, as each topic of a group has. It may have a purpose, which goes into the instructions of its agent, a picture and plugins that speak in it. bbot turns topics on with `setMySettings` at every start. The owner cannot make topics in the client, because with that permission every message outside of a topic would open a new one.

- The general channel, `🩸 BBOT`, shares conversation and queue with what is written outside of any topic. Each is answered where it was written. It cannot be deleted.
- `UPDATES` is made when there is first something to tell about a version. The answer to `/update` comes where it was asked for.
- If Telegram refuses topics, bbot works in the single chat and asks again at its next start. Without a network it keeps the channels it has. `/channels off` goes back to the single chat and keeps the list.

`ChannelDesk` in `core/channel.blood` decides which channels there are and when one gets a topic. It is saved in `channels.json` and not in `state.json`, because an older bbot rewrites that file without what it does not know. The loop alone changes it, and the sender alone talks to Telegram about it, so messages, new topics and pictures leave in the order in which they were asked for:

1. The channel is saved as `making`, and then the sender calls `createForumTopic`. What is said in the channel meanwhile waits.
2. The answer goes to the loop before anything else is sent, and is saved at once. Then come the picture and what waited. Nothing is pinned, because in a private chat Telegram shows what is pinned in one topic in all of them. A channel without a picture, or whose picture fails, opens with a line instead.
3. The call is repeated only if Telegram did not hear it or asked bbot to wait. If the answer gets lost, or bbot dies between the answer and the saved file, there may be a topic that bbot does not know. After two such tries it stops until the owner presses **Try again** in `/channels`, so there are never more than two copies. bbot answers what is written in one of them in `BBOT`, with a button to remove it.
4. A message that a topic did not take comes back to the loop. If the topic is gone, the channel gets another one, once, however many messages come back. What cannot be said there goes to `BBOT`, and what cannot be said in that one, outside of any topic.

The conversation of a channel is saved under the number of its first topic (`key`), so it goes on in another one, and what a running turn asked for is still found.

`bbot channel list` and `read` answer at once. Everything else is checked at once, left as a file in the folder of the turn as `bbot chat` does, and done in order when the turn ends, so a new channel can be used by the commands after it. An agent can only propose to delete one: the owner confirms it with a button. A turn can `ask` other channels four times. The turns that this starts can write to other channels but not ask on, or two agents could keep each other going forever.

`channels/ID.json` holds the last 40 messages of a channel for `bbot channel read`, each cut to 2,000 bytes. `read` marks every line, and says which messages pass on the words of others: those of plugins and forwarded ones. An answer to a request for a secret is taken before anything is recorded.

A plugin speaks in the channel that has it on its list, or else in `BBOT`: with `text` and `ask` in the reply to a tick, and with `bbot send`, which knows the plugin by `BBOT_PLUGIN`. In a turn or a command `bbot send` writes where that was asked, which it knows by `BBOT_HERE`.

The pictures of the two built-in channels are constants in `core/pictures.blood`, made from `core/assets`, because Blood cannot embed a file.

### What plugins say and ask for

The `say` of a reply is a list of texts, with buttons, and of turns for the agents. [Writing plugins](plugins.md#say-in-channels-with-buttons-and-turns) has the contract. `app/daemon_plugins.blood` does it, in the loop.

A turn that a plugin asks for has a `ref`, and the plugin hears its end once:

1. `AskDesk` in `core/ask.blood` notes all the asks of a reply down in `asks.json`, before any of them begins or anything is said.
2. `AskLine` holds those that wait, in memory, in one line for all chats. The first one whose chat is idle begins, as long as fewer than two run. So a chat is never taken by an ask that has not begun, and what the owner writes there goes first.
3. The two have workers of their own. With the workers of the owner, ten turns of two seconds in five channels made the owner wait two seconds in any other channel, and real turns take minutes. Now a message in another channel starts at once, and one in the channel that is at work waits for that turn alone.
4. However the turn ends, `AskDesk.step_chat` writes the end down: it steps the state machine of the chat, whose effect `Over` names the ask.
5. The plugin gets its `answer`, and the record goes when its program has run. What the plugin asks for in reply is saved in the same write.

A bbot that starts takes what was open as `restarted`, and gives again an answer that it was just giving. The model in `core/ask_model_tests.blood` checks all of this with two chats, room for one ask, an owner who writes and stops, and a bbot that dies at any moment.

The message of an ask is never put together with those of the owner, or the answer would be to both. A `quiet` turn differs only in what is shown.

A `fresh` one gets no conversation to go on with, and its worker does not tell the loop which one it began, so nothing of it is in the state of the chat and there is nothing to put back after a restart. A file `fresh` in the folder of the turn makes `bbot chat` refuse.

The callback data of a button is `p:PLUGIN:CHANNEL:DATA`. The channel is in it because Telegram does not say in which topic an old message is. `Presses` in `core/say.blood` lets one press of a message through at a time, and after the message is replaced only what is on it now. It is in memory only, so that a press that got lost with bbot can be made again.

A tool runs in a process of the agent and not in the daemon. What it says is left as a file in the folder of the turn, as `bbot channel` does, and said when the turn ends.

### Asking for a secret

An agent never asks for a password, a token or an API key in words, because the answer would go to the model. It has bbot ask:

1. `bbot plugin config NAME ask KEY --why TEXT` works only inside a turn and only for a setting that the plugin declares as `secret`. One declared as `password` also covers `password.NAME`, for a plugin with a password for each account. It leaves the file `secret-NAME.KEY` in the folder of the turn, with TEXT in it.
2. When the turn ends, the daemon shows the owner a card in their private chat, also if the agent works in a group. It says which setting it is, what for in the words of the agent, and what happens to the value. Text from the agent and from the plugin is one line in a style of its own, so it cannot pass for the words of bbot.
3. The owner presses **Write it now**. Their next message in the private chat is the secret. The daemon looks at this before anything else: it saves the value with `config_set`, deletes the message and says whether that worked.
4. The next turn of the chat that asked begins with the news that the setting is saved, and never with the value.

`SecretDesk` in `core/secret.blood` decides which request is open. It is saved in `state.json`, because the message with the secret may arrive after a restart. A request:

- ends after 30 minutes, or 5 minutes after the button was pressed;
- ends with its button **Do not give it**, with "cancel" or `/stop` once the owner has been told to write, or with a new conversation, agent or folder in the chat that asked;
- is over the moment a message is taken for it, so nothing can answer it twice. The buttons carry its number, so an old one does nothing to a newer request;
- is shown alone. Up to three others wait their turn.

If the time runs out, or an agent starts a new conversation, after the button was pressed, the owner may be writing the secret just then. The next message is therefore deleted without being used, and the owner is told to send it again if it was something else. The same happens to a reply to an old request. The commands of bbot and the plugins keep working meanwhile.

A message is refused, deleted and asked for again if it is a file, or if Telegram took signs in it for formatting, because the value would not be the one the owner wrote. One of more than 2,000 bytes ends the request: Telegram may have cut it, and the other half must not go to the agent either.

What this gives and what it does not:

| | |
|---|---|
| The value is not in a prompt, a conversation, a log, an error, the arguments of a process or `state.json` | It passes only through the memory of the daemon, and `config.json` of the plugin, 0600 |
| Only the owner can answer | Updates from anyone else are dropped before the loop sees them |
| Telegram sees the value | Chats with bots are not end-to-end encrypted. `deleteMessage` takes it out of the chat, and nobody outside Telegram can check what else is kept. The card says so and gives the command for a terminal |
| The agent could read the file | It runs as the same user. Its instructions forbid it, and nothing else does |
| An agent that was misled could imitate the card | It can write to the chat, and read the bot token from `config.json`. `/secret` shows whether a request is real, unless something on the machine tampers with bbot itself |

The other ways were left out for what they need. A page served by bbot needs an address the phone can reach, with a certificate. Telegram's Mini Apps need a page on the public internet, whose author has to be trusted with the value instead.

## Files on disk

`BBOT_HOME` defaults to `~/.bbot`.

```text
config.json                 0600: token, owner id, channel id, default engine
state.json                  per-chat session, engine, model; Telegram offset; open requests for secrets, without values
channels.json               0600: the channels of the private chat
asks.json                   0600: the turns that plugins asked for and have not heard the end of
channels/<id>.json          0600: what was last said in a channel, deleted with it
bin/bbot                    the running binary; bin/bbot.previous after an update
bbot.log                    0600, macOS only: what the daemon printed; bbot.log.old before that
workspace/                  where agents run: AGENTS.md, CLAUDE.md, src/<plugin>/
turns/<turn>/               0700: what the agent of a running turn asked of bbot, one file per command or secret
inbox/                      files sent by the owner, deleted after 30 days
plugins/.build/             where plugins are built, one at a time
plugins/.fetched/           where a ready plugin is unpacked and checked
plugins/<name>/versions/<n>/   an installed build, never modified
plugins/<name>/current         symlink to the active version
plugins/<name>/previous        symlink to the version before it
plugins/<name>/config.json     0600: settings and secrets
plugins/<name>/data/           the plugin's own files, kept across versions
```

Every write to `config.json`, `state.json`, `channels.json`, `asks.json` and the symlinks goes to a temporary name in the same folder, followed by a rename. A crash leaves the old file or the new one, never half of one.

## Plugins

A plugin is a folder with a `plugin.json` and a program in any language. bbot starts the program for one event, writes one JSON object to its stdin, reads one JSON object from its stdout and waits for it to exit. A crash or a hang in a plugin cannot take the core down, and an idle plugin uses no memory.

```json
{
  "api": 1,
  "name": "weather",
  "version": "0.1.0",
  "description": "Weather by city",
  "run": ["./weather"],
  "build": ["blood", "build", "-o", "weather"],
  "test": ["blood", "test"],
  "commands": [{ "name": "weather", "description": "Forecast for a city" }],
  "tools": [{ "name": "forecast", "description": "Forecast for a city", "input": { "city": "city name" } }],
  "every": 0,
  "config": [{ "key": "units", "description": "metric or imperial", "secret": false, "required": false }]
}
```

- `name` matches `[a-z][a-z0-9-]{0,31}`. Command and tool names match `[a-z][a-z0-9_]{0,31}`.
- `needs_bbot` names what the plugin uses of the pieces that came after `api` 1: `say`, `channel`, `silent` and `fresh`. A plugin gets only what it names, and a bbot that lacks one refuses to install it.
- `run` is required. `build`, `test`, `commands`, `tools`, `every` and `config` are optional.
- `every` is a period in seconds for a `tick` event. `0` means never, and the minimum is 15.
- `input` describes the tool's arguments, one entry per argument.

Request, on stdin:

```json
{ "api": 1, "kind": "command", "name": "weather", "text": "Madrid", "chat": 42, "input": {} }
```

`kind` is `check`, `command`, `tool`, `tick`, `button` or `answer`. `text` holds what followed a command. `input` holds a tool's arguments.

Reply, on stdout:

```json
{ "text": "18 degrees and sunny", "ask": "", "error": "" }
```

- `text` is Markdown for the owner, or the result of a tool call. Empty means there is nothing to say.
- `ask` starts an agent turn with this prompt.
- `error` reports a failure.
- `say` is a list of [things to say and to ask for](#what-plugins-say-and-ask-for) in channels.

The program runs with its version folder as the working directory and with `BBOT_PLUGIN` (its name), `BBOT_PLUGIN_CONFIG` (path of its config file), `BBOT_PLUGIN_DATA` (path of its data folder) and `BBOT_BIN`. It has 60 seconds to answer.

### Installing

`bbot plugin install DIR` copies `DIR` to a build folder that all plugins share, one at a time, runs `build`, runs `test`, sends a `check` event and requires a reply without an error. Only then does it move the folder to `versions/<n>` and switch `current`. Any failure leaves the active version untouched. `bbot plugin rollback NAME` switches back to `previous`. A plugin whose files no longer load is reported as damaged and does not affect the others.

### Ready plugins

Each release carries the plugins of `plugins/` built for each system: one `plugins-HOST.tar.gz` with a folder for each plugin, and its checksum in the same `SHA256SUMS` as the binary. `core/ready.blood` has the list, with the versions that this version of bbot was released with, so nothing has to be asked over the network to know what there is or what is out of date.

`bbot plugin install NAME` takes the archive from the release of the bbot that is running and not from the latest: the two were tested together, and a new version of a plugin always comes with one of bbot. It compares the checksum, takes the folder of that plugin out of the archive (plain files side by side, no links), sends `check` and activates it like any other version. Nothing is built on the machine, and the tests ran before the release was published. In a folder that holds one with that name, it installs that folder.

A version that came from a release has a file `.release` with the checksum of each of its files, published in the same step as the version. bbot offers to update a plugin only if the active version has that record and still matches it, and asks again, once the new one is ready, that the same version is still active. What was installed from a folder never has a record, so it is the owner's. Installing by name is an explicit wish: it does replace the owner's version, which stays as the one to go back to.

### How agents use plugins

Agents call a tool with `bbot call PLUGIN TOOL '{"city":"Madrid"}'` from their shell. The system prompt lists the installed tools in one line each. Agents keep the system prompt a conversation began with, so when it changes bbot repeats it once, in front of the next message. That works the same in Claude Code, Codex and Antigravity and needs no MCP server.

### How bbot improves itself

When the owner asks for a feature, the agent installs the ready plugin that has it, or writes one in `workspace/src/<name>`, with tests, and installs it with the same command. The new plugin is active for the next message. bbot reports what changed and offers an undo button. Agents never edit the core, so core updates always apply cleanly.

## Commands of the binary

```text
bbot run                       start the daemon
bbot setup                     write the config and pair the owner
bbot doctor                    check config, engines, plugins and network
bbot update [--check]          install the latest release; bbot rollback undoes it
bbot chat [COMMAND]            for an agent: change the chat it answers in
bbot channel [COMMAND]         for an agent: manage channels in the private chat
bbot call PLUGIN TOOL [JSON]   call a plugin tool
bbot send [--to CHANNEL|CHAT/TOPIC] [--file PATH] TEXT
                               message the owner; MP4 and MP3 arrive as videos and songs
bbot plugin new|install|list|remove|rollback|config
bbot plugin config NAME ask KEY --why TEXT
                               for an agent: have the owner give a secret in the chat
```

## Commands in Telegram

`/new`, `/stop`, `/engine`, `/model`, `/effort`, `/cd`, `/channels`, `/plugins`, `/secret`, `/update`, `/status`, `/help`, plus one per plugin command.

## Updates

Releases are GitHub releases with one binary for each system, `bbot-linux-x86_64`, `bbot-linux-arm64` and `bbot-macos-arm64`, a `SHA256SUMS` file and one archive for each system with the [ready plugins](#ready-plugins). bbot asks for the binary of its own system, so these names never change. The daemon checks every six hours, posts new release notes to the updates channel and offers the owner to update, to hear of it again in three days or to skip that version. An update verifies the checksum, runs the new binary's `version` command, keeps the old binary as `bbot.previous` and ends, and the service starts the new one. That one says so to the owner, with a button for the plugins it brings later versions of. Each is updated by itself, and one that fails its `check` stays at the version it had.

## Linux and macOS

`core/platform.blood` holds what is a matter of names: the release file and the commands of the service. The rest is a check of `std.os.target()` where the systems differ:

| | Linux | macOS |
|---|---|---|
| Service | systemd user unit | launchd agent in `~/Library/LaunchAgents`, which needs the user to be logged in |
| Log | The journal | `bbot.log`, which the daemon empties at 1 MiB after copying it to `bbot.log.old` |
| When the service stops | systemd ends the agents too | The daemon catches the signal and ends them, because launchd leaves other process groups alone. If the daemon is killed or crashes, a running agent goes on to its end |
| Processes that work in a folder | `/proc` | `lsof` |
| `./program` of a plugin | Found from the folder it runs in | Made absolute, because it would be looked for in the folder of the daemon |

## Module ownership

| Files | Contents |
|---|---|
| `core/types.blood` | Shared types |
| `core/engine.blood`, `app/runner.blood` | Command lines, event decoding, running a turn |
| `core/telegram.blood`, `core/format.blood`, `core/media.blood`, `app/telegram.blood` | Bot API types, Markdown to Telegram HTML, what a file is, HTTP calls |
| `core/plugin.blood`, `app/plugins.blood`, `sdk/` | Manifest, protocol, install and rollback |
| `core/ready.blood`, `app/ready.blood` | The plugins that a release carries, their archives, where an installed version came from |
| `core/turn.blood` | The per-chat turn state machine |
| `core/say.blood` | What a plugin says: its limits, its buttons and their presses |
| `core/ask.blood` | The turns that plugins ask for, until they have heard the end |
| `core/channel.blood` | Channels: which there are, when one gets its topic, what agents ask about them, their record |
| `core/secret.blood` | Requests for secrets: their state machine and what the owner reads |
| `core/release.blood`, `app/update.blood` | Versions, checksums, self-update |
| `core/platform.blood` | What differs between Linux and macOS |
| `core/reply.blood`, `core/command.blood`, `core/prompt.blood` | The answer being written, slash commands, what agents are told |
| `app/config.blood` | Config and saved state |
| `app/daemon.blood`, `app/daemon_channels.blood`, `app/daemon_plugins.blood` | The daemon loop and its workers, what it does about channels and for plugins |
| `app/sender.blood`, `app/live.blood` | What leaves for Telegram, a running turn's messages |
| `app/chat.blood`, `app/channel.blood` | `bbot chat`, `bbot channel` and `bbot plugin config NAME ask`, and the folders in which they leave requests for the daemon |
| `app/main.blood`, `app/setup.blood` | The command line, pairing and `doctor` |
