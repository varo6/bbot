<div align="center">

<img src="docs/assets/banner.svg" alt="bbot: a tiny 2.6 MB agent bot. Runs in your Telegram chat, writes its own plugins, written in Blood" width="100%">

<br>

[![CI](https://img.shields.io/github/actions/workflow/status/varo6/bbot/ci.yml?style=flat-square&label=ci&labelColor=1d0a12)](https://github.com/varo6/bbot/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/varo6/bbot?style=flat-square&color=dc1f3a&labelColor=1d0a12)](https://github.com/varo6/bbot/releases) [![Written in Blood](https://img.shields.io/badge/written%20in-Blood-dc1f3a?style=flat-square&labelColor=1d0a12)](https://github.com/anomalyco/blood) [![License](https://img.shields.io/badge/license-MIT-dc1f3a?style=flat-square&labelColor=1d0a12)](LICENSE)

**[Documentation](https://bbot.ptylabs.dev)** · **[Quick start](#quick-start)** · **[Plugins](#plugins)** · **[Write a plugin](docs/plugins.md)** · **[How it works](#how-it-works)** · **[Changelog](CHANGELOG.md)**

</div>

bbot puts **Claude Code**, **OpenCode**, **Codex** and **Antigravity** in your Telegram. It runs the vendors' own programs with the accounts you are signed in to, so there are no API keys to give it and no agent loop of its own.

<div align="center">
<img src="docs/assets/chat.svg" alt="An example chat: a voice note becomes a reminder, bbot writes a plugin when asked, sends back an updated CV and warns that a service failed" width="640">
</div>

## A small core, and plugins

What you install is a skeleton. It connects Telegram with your agents, keeps each conversation, runs plugins and updates itself, and that is all it does. **Everything else is a plugin**, and a new bbot has none.

So the first thing your bot asks you is this:

> Do you want me to recommend a few to start with? Or describe what you would like me to do, and we will build your own.

| | The core | Plugins |
|---|---|---|
| What it is | One program of 2.6 MB that waits with under 10 MB of memory | Small programs, in any language, that run only when there is something to do |
| What it does | The chat, the agents, updates | Reminders, memory, calendar, voice notes, whatever you ask for |
| Where it comes from | The [releases](https://github.com/varo6/bbot/releases) of this repository | The ready ones in [`plugins/`](plugins), your agent, or you |
| Where it lives | `~/.bbot/bin` | `~/.bbot/plugins`, one folder each, with their versions |
| Who changes it | You press **Update** | You press **Add** or **Undo**, or ask |

There are three ways to get a plugin:

1. **Add a ready one.** Send `/plugins` and press it. It comes built and tested.
2. **Ask for one.** "Add a /disk command, and warn me over 90 %." The agent writes it with its tests, and bbot turns it on only if it builds, passes them and answers a trial request.
3. **[Write one](docs/plugins.md).** A folder with a `plugin.json` and a program that reads JSON and answers JSON.

Because they are apart, an update of the core never touches what you added, and a plugin that breaks takes down only itself.

## Quick start

> [!WARNING]
> bbot gives its agents full control of your user account, without asking for permission. Anyone who controls the Telegram account you pair, or the bot token, controls the machine. Turn on two-step verification in Telegram, and consider a separate user or a virtual machine.

**1.** Create a bot with [@BotFather](https://t.me/BotFather) and copy its token.

**2.** Install bbot, and pair it with your account:

```sh
curl -fsSL https://raw.githubusercontent.com/varo6/bbot/main/install.sh | sh
bbot setup      # asks for the token and pairs your account
bbot doctor     # checks agents, plugins and network
```

**3.** Keep it running, also after you log out:

```sh
systemctl --user enable --now bbot
loginctl enable-linger "$USER"
```

**4.** Your bot says hello and offers a few plugins. Press the ones you want, or tell it what you need.

<details>
<summary><b>What you need</b></summary>
<br>

- One of these:
  - Linux on x86-64 or arm64, with glibc 2.35 or later. On x86-64, a processor with AVX2.
  - A Mac with Apple silicon and macOS 15 or later. The service is a launchd agent there: instead of step 3, use the command that the installer and `bbot setup` print.
- At least one of `claude`, `opencode`, `codex` or `agy`, installed and signed in.
- A bot token from [@BotFather](https://t.me/BotFather).
- To let it write plugins of its own in Blood: [Blood](https://github.com/anomalyco/blood) 0.0.23 and clang 16 or later, both on your `PATH` when you run the installer. Plugins in other languages do not need them.

</details>

<details>
<summary><b>On Windows</b></summary>
<br>

bbot runs inside [WSL 2](https://learn.microsoft.com/windows/wsl/install), the Linux that comes with Windows 10 and 11. [The Windows guide](https://bbot.ptylabs.dev/docs/windows) has the commands to install it, to keep it running without a window and to halve the memory it takes.

</details>

<details>
<summary><b>What the installer does</b></summary>
<br>

The installer checks the download against its SHA-256, puts the program in `~/.bbot/bin`, links it from `~/.local/bin` and writes a systemd user service. The service looks for agents in the `PATH` you had at that moment, so run the installer again if you install one somewhere new.

</details>

<details>
<summary><b>Commands in the chat</b></summary>
<br>

| Command | What it does |
|---|---|
| `/new` | Start a new conversation |
| `/stop` | Stop the agent |
| `/engine` | Choose Claude, Codex, OpenCode or Antigravity |
| `/model`, `/effort` | Choose the model and the reasoning effort |
| `/cd` | Choose the working folder |
| `/channels` | Show your channels, delete one, or turn them off |
| `/plugins` | Add, update and list plugins, or undo the last change to one |
| `/secret` | Show the password or key that bbot is asking you for, if any |
| `/update` | Update bbot |
| `/status`, `/help` | What it is doing, and what it can do |

You can also just ask, in your own words and language: "use Opus for this", "work in ~/code/web", "start over and look at my mail", "make a channel for my mail", "update yourself", or only "stop" while it works.

Any other slash command goes to the agent, so Claude Code's own commands work.

Plugins add their own.

</details>

### Channels

Your chat with bbot has channels in a sidebar. **🩸 BBOT** is where everything starts and **UPDATES** has the news of versions. Make others in your own words, such as "make a channel for my mail and tell me there". Each has a conversation of its own, and can have a purpose, a picture and plugins that speak in it. `/channels off` goes back to a single chat.

## Plugins

The ready ones are in [`plugins/`](plugins), and each has a README:

| Plugin | What it does |
|---|---|
| ⏰&nbsp;[remind](plugins/remind/README.md) | Reminders, and work that the agent does at a time or every so often |
| 🧠&nbsp;[memory](plugins/memory/README.md) | Remembers facts about you across conversations, and keeps documents such as your CV with their versions |
| 👥&nbsp;[crew](plugins/crew/README.md) | A team of assistants, each with a job, a channel and a memory, who ask you with buttons before they do what cannot be undone |
| 🏭&nbsp;[factory](plugins/factory/README.md) | Takes bug reports of one GitHub repository to a draft pull request: it proves the bug, repairs it, proves the fix, has it reviewed and asks you |
| 📅&nbsp;[calendar](plugins/calendar/README.md) | Answers "what do I have tomorrow?" from your Google, iCloud, Outlook or Nextcloud calendars, and tells you before an event starts |
| 🖥️&nbsp;[watch](plugins/watch/README.md) | Says how the machine is, and warns you when a disk fills up, a service fails or a website goes down |
| 🎤&nbsp;[voice](plugins/voice/README.md) | Understands your voice notes, turned into text on your own machine |
| 🎬&nbsp;[video](plugins/video/README.md) | Downloads the video of a link from YouTube, X, Instagram, TikTok and more, and sends it to you |
| 🧵&nbsp;[t3code](plugins/t3code/README.md) | Shows, reads, answers and starts your T3 Code threads, and tells you when one finishes, fails or waits for an answer |
| ✉️&nbsp;[mail](plugins/mail/README.md) | Reads and sends mail over IMAP and SMTP |

Send `/plugins` and press the ones you want, ask the agent for one, or use a terminal:

```sh
bbot plugin list             # yours, and the ready ones
bbot plugin install remind
```

They come already built, in under 2 MB each, and work from the next message on, without a restart. When an update of bbot brings later versions, one button updates them. It leaves alone any plugin that you or the agent wrote or changed.

Ask for one that is not there:

> Add a /disk command that tells me how full the disks are, and warn me when one goes over 90 %.

Or write one. A plugin is a folder with a `plugin.json` and a program in any language that reads one JSON object from stdin and writes one to stdout:

```sh
bbot plugin new hello
bbot plugin install ~/.bbot/workspace/src/hello
```

The build, the tests and a check have to pass before a new version becomes active, and `bbot plugin rollback hello` goes back. See [docs/plugins.md](docs/plugins.md).

## How it works

```mermaid
flowchart LR
    you(["You, in Telegram"]) <--> bbot["bbot<br/>one small daemon"]
    bbot <--> agents["claude · opencode · codex · agy<br/>one process per message"]
    bbot <--> plugins["plugins<br/>one process per event"]
    agents -- "bbot call" --> plugins
    agents -- "write, test, install" --> plugins
```

The `core` is pure and has no access to the machine. Its state machines are checked exhaustively, and its parsers are tested with arbitrary bytes. `app` is a thin shell around it. A plugin that hangs or crashes takes down only itself. [docs/architecture.md](docs/architecture.md) tells the rest.

## Updates

bbot looks for a new [release](https://github.com/varo6/bbot/releases) every six hours and offers you a button. It checks the download, keeps the old version and waits for running agents and plugins before it restarts. `bbot rollback` undoes it.

If you give `bbot setup --channel ID` a channel where the bot is an administrator, release notes are posted there too.

## Limits

- Linux and Macs with Apple silicon only. On Windows it runs inside WSL 2.
- On a Mac, bbot runs only while you are logged in and the Mac is awake.
- Antigravity is supported from its documented output format, but has not been tried with a signed-in account yet.
- HTTPS uses Blood's own TLS, which has not had an independent audit.
- One owner per bot.

## Development

```sh
blood pkg fetch
blood test && blood check && blood lint
blood build app.main --release --opt z -o bbot
```

[docs/releasing.md](docs/releasing.md) covers releases.

The website is in `site/`: `bun install && bun run dev` there. It takes the guides in `docs/`, the README of each plugin and the changelog from where they are, so change them there. `bun run deploy` publishes it.

---

<div align="center">

<img src="docs/assets/bbot.svg" alt="" width="64">

[MIT](LICENSE) · Made with 🩸 in [Blood](https://github.com/anomalyco/blood)

</div>
