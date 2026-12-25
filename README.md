<div align="center">

<img src="docs/assets/bbot.svg" alt="bbot, a small red drop with big eyes" width="180">

# bbot

**A tiny Telegram assistant that lives on your server and writes its own plugins.**

[![CI](https://github.com/varo6/bbot/actions/workflows/ci.yml/badge.svg)](https://github.com/varo6/bbot/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/varo6/bbot?color=dc1f3a)](https://github.com/varo6/bbot/releases) [![Written in Blood](https://img.shields.io/badge/written%20in-Blood-dc1f3a)](https://github.com/anomalyco/blood) [![MIT](https://img.shields.io/badge/license-MIT-dc1f3a)](LICENSE)

[Install](#install) · [Plugins](#plugins) · [Write a plugin](docs/plugins.md) · [How it works](docs/architecture.md) · [Changelog](CHANGELOG.md)

<img src="docs/assets/chat.svg" alt="An example chat: a voice note becomes a reminder, bbot writes a plugin when asked, sends back an updated CV and warns that a service failed" width="640">

</div>

bbot works through the coding agents that you already have: **Claude Code**, **Codex** and **Antigravity**. It runs the vendors' own programs with the subscriptions you are signed in to. There are no API keys and no agent loop of its own.

- **🩸 Tiny.** One program of 2.3 MB, written in [Blood](https://github.com/anomalyco/blood), that uses about 6 MB of memory while it waits. Agents and plugins run only when they have something to do.
- **🧩 It extends itself.** Ask for a feature. The agent writes a plugin, tests it and installs it, and you get an Undo button.
- **💬 Talk to your machine.** Send text, files or, with a plugin, voice notes, and watch the answer being written. Each chat and each topic is its own conversation.
- **🔄 It stays up to date.** Everything beyond chat is a plugin, so updating the core leaves what you added alone. An update is one button.

## Before you install

> [!WARNING]
> bbot gives its agents full control of your user account, without asking for permission. Anyone who controls the Telegram account you pair, or the bot token, controls the machine. Turn on two-step verification in Telegram, and consider a separate user or a virtual machine.

You need:

- Linux x86-64 with glibc 2.35 or later and a processor with AVX2.
- At least one of `claude`, `codex` or `agy`, installed and signed in.
- A bot token from [@BotFather](https://t.me/BotFather).
- For the plugins below, and to let it write its own in Blood: [Blood](https://github.com/anomalyco/blood) 0.0.23 and clang 16 or later, both on your `PATH` when you run the installer. Plugins in other languages do not need them.

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/varo6/bbot/main/install.sh | sh
bbot setup      # asks for the token and pairs your account
bbot doctor     # checks agents, plugins and network
systemctl --user enable --now bbot
loginctl enable-linger   # keep it running after you log out
```

The installer checks the download against its SHA-256, puts the program in `~/.bbot/bin`, links it from `~/.local/bin` and writes a systemd user service. The service looks for agents in the `PATH` you had at that moment, so run the installer again if you install one somewhere new.

## Use

Write to your bot. These commands are always there, and plugins add their own:

| Command | What it does |
|---|---|
| `/new` | Start a new conversation |
| `/stop` | Stop the agent |
| `/engine` | Choose Claude, Codex or Antigravity |
| `/model`, `/effort` | Choose the model and the reasoning effort |
| `/cd` | Choose the working folder |
| `/plugins` | List plugins, or undo the last change to one |
| `/update` | Update bbot |
| `/status`, `/help` | What it is doing, and what it can do |

Any other slash command goes to the agent, so Claude Code's own commands work.

## Plugins

These are in this repository, and each has a README. None is part of the core:

| Plugin | What it does |
|---|---|
| ⏰ [remind](plugins/remind/README.md) | Reminders, and work that the agent does at a time or every so often |
| 🧠 [memory](plugins/memory/README.md) | Remembers facts about you across conversations, and keeps documents such as your CV with their versions |
| 🖥️ [watch](plugins/watch/README.md) | Says how the machine is, and warns you when a disk fills up, a service fails or a website goes down |
| 🎤 [voice](plugins/voice/README.md) | Understands your voice notes, turned into text on your own machine |
| 🎬 [video](plugins/video/README.md) | Downloads the video of a link from YouTube, X, Instagram, TikTok and more, and sends it to you |
| ✉️ [mail](plugins/mail/README.md) | Reads and sends mail over IMAP and SMTP |

The installer does not bring them. Get a copy of this repository and install the ones you want:

```sh
git clone https://github.com/varo6/bbot.git && cd bbot
bbot plugin install plugins/remind
bbot plugin install plugins/memory
```

They work from the next message on, without a restart.

Ask for one that is not there:

> Add a /disk command that tells me how full the disks are, and warn me when one goes over 90 %.

Or write one. A plugin is a folder with a `plugin.json` and a program in any language that reads one JSON object from stdin and writes one to stdout:

```sh
bbot plugin new hello
bbot plugin install ~/.bbot/workspace/src/hello
```

The build, the tests and a check have to pass before a new version becomes active, and `bbot plugin rollback hello` goes back. See [docs/plugins.md](docs/plugins.md).

## Updates

bbot looks for a new [release](https://github.com/varo6/bbot/releases) every six hours and offers you a button. It checks the download, keeps the old version and waits for running agents and plugins before it restarts. `bbot rollback` undoes it.

If you give `bbot setup --channel ID` a channel where the bot is an administrator, release notes are posted there too.

## Limits

- Linux x86-64 only.
- Antigravity is supported from its documented output format, but has not been tried with a signed-in account yet.
- HTTPS uses Blood's own TLS, which has not had an independent audit.
- One owner per bot.

## Development

```sh
blood pkg fetch
blood test && blood check && blood lint
blood build app.main --release --opt z -o bbot
```

[docs/architecture.md](docs/architecture.md) explains how it is put together: a pure `core` with exhaustively checked state machines, and a thin `app` around it. [docs/releasing.md](docs/releasing.md) covers releases.

## License

[MIT](LICENSE)
