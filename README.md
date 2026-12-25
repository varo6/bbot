<div align="center">

<img src="docs/assets/banner.svg" alt="bbot: your server, in a Telegram chat. It drives your coding agents and writes its own plugins" width="100%">

<br>

[![CI](https://img.shields.io/github/actions/workflow/status/varo6/bbot/ci.yml?style=flat-square&label=ci&labelColor=1d0a12)](https://github.com/varo6/bbot/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/varo6/bbot?style=flat-square&color=dc1f3a&labelColor=1d0a12)](https://github.com/varo6/bbot/releases) [![Written in Blood](https://img.shields.io/badge/written%20in-Blood-dc1f3a?style=flat-square&labelColor=1d0a12)](https://github.com/anomalyco/blood) [![License](https://img.shields.io/badge/license-MIT-dc1f3a?style=flat-square&labelColor=1d0a12)](LICENSE)

**[Quick start](#quick-start)** · **[Plugins](#plugins)** · **[Write a plugin](docs/plugins.md)** · **[How it works](#how-it-works)** · **[Changelog](CHANGELOG.md)**

</div>

bbot puts **Claude Code**, **Codex** and **Antigravity** in your Telegram. It runs the vendors' own programs with the subscriptions you are signed in to, so there are no API keys and no agent loop of its own.

<div align="center">
<img src="docs/assets/chat.svg" alt="An example chat: a voice note becomes a reminder, bbot writes a plugin when asked, sends back an updated CV and warns that a service failed" width="640">
</div>

## Why bbot

<table>
<tr>
<td width="50%" valign="top">

### 🩸 Tiny

One program of 2.5 MB that uses about 6 MB of memory while it waits. Agents and plugins run only when they have something to do.

</td>
<td width="50%" valign="top">

### 🧩 It extends itself

Ask for a feature. The agent writes a plugin, tests it and installs it, and you get an **Undo** button.

</td>
</tr>
<tr>
<td valign="top">

### 💬 Talk to your machine

Send text, files or, with a plugin, voice notes, and watch the answer being written. Each chat and each topic is its own conversation.

</td>
<td valign="top">

### 🔄 It stays up to date

Everything beyond chat is a plugin, so updating the core leaves what you added alone. An update is one button.

</td>
</tr>
</table>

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

**4.** Write to your bot.

<details>
<summary><b>What you need</b></summary>
<br>

- One of these:
  - Linux on x86-64 or arm64, with glibc 2.35 or later. On x86-64, a processor with AVX2.
  - A Mac with Apple silicon and macOS 15 or later. The service is a launchd agent there: instead of step 3, use the command that the installer and `bbot setup` print.
- At least one of `claude`, `codex` or `agy`, installed and signed in.
- A bot token from [@BotFather](https://t.me/BotFather).
- To let it write plugins of its own in Blood: [Blood](https://github.com/anomalyco/blood) 0.0.23 and clang 16 or later, both on your `PATH` when you run the installer. Plugins in other languages do not need them.

</details>

<details>
<summary><b>On Windows</b></summary>
<br>

bbot runs inside [WSL 2](https://learn.microsoft.com/windows/wsl/install), the Linux that comes with Windows 10 and 11. Open PowerShell **as administrator**, install Ubuntu, and restart Windows if it asks for that:

```powershell
wsl --install -d Ubuntu-24.04
```

Open Ubuntu and follow the four steps above in it. Install and sign in to your agents there too: `bbot doctor` must not show one under `/mnt/c`, because that is the Windows version.

By default that Linux takes 700 MB to 1 GB of memory, though bbot uses only 6 MB of it. These lines leave out what it needs to show windows, and keep it from growing beyond 2 GB. They count for every Linux you have in WSL. If the file is already there, add them to it by hand:

```powershell
"[wsl2]", "guiApplications=false", "memory=2GB" | Out-File "$env:USERPROFILE\.wslconfig" -Encoding ascii -NoClobber
wsl --shutdown
```

Windows stops Ubuntu seconds after you close its last window, and bbot with it. This task keeps it running without a window and starts it with Windows, before you sign in. Paste it into PowerShell as administrator:

```powershell
$run = New-ScheduledTaskAction -Execute wsl.exe -Argument "-d Ubuntu-24.04 --exec sleep infinity"
$as = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType S4U
$set = New-ScheduledTaskSettingsSet -ExecutionTimeLimit 0 -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask bbot -Action $run -Principal $as -Settings $set -Trigger (New-ScheduledTaskTrigger -AtStartup)
Start-ScheduledTask bbot
```

After `wsl --shutdown`, run `Start-ScheduledTask bbot` again. bbot does not answer while the computer sleeps. To undo it: `Unregister-ScheduledTask bbot`.

The agents can also reach your Windows files, under `/mnt/c`. With the lines above, the Linux machine takes about 400 MB of memory at rest, and gives back what a busy agent used after a few minutes.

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
| `/engine` | Choose Claude, Codex or Antigravity |
| `/model`, `/effort` | Choose the model and the reasoning effort |
| `/cd` | Choose the working folder |
| `/plugins` | Add, update and list plugins, or undo the last change to one |
| `/update` | Update bbot |
| `/status`, `/help` | What it is doing, and what it can do |

You can also just ask, in your own words and language: "use Opus for this", "work in ~/code/web", "start over and look at my mail", "update yourself", or only "stop" while it works.

Any other slash command goes to the agent, so Claude Code's own commands work.

Plugins add their own.

</details>

## Plugins

These are in this repository, and each has a README. None is part of the core:

| Plugin | What it does |
|---|---|
| ⏰&nbsp;[remind](plugins/remind/README.md) | Reminders, and work that the agent does at a time or every so often |
| 🧠&nbsp;[memory](plugins/memory/README.md) | Remembers facts about you across conversations, and keeps documents such as your CV with their versions |
| 📅&nbsp;[calendar](plugins/calendar/README.md) | Answers "what do I have tomorrow?" from your Google, iCloud, Outlook or Nextcloud calendars, and tells you before an event starts |
| 🖥️&nbsp;[watch](plugins/watch/README.md) | Says how the machine is, and warns you when a disk fills up, a service fails or a website goes down |
| 🎤&nbsp;[voice](plugins/voice/README.md) | Understands your voice notes, turned into text on your own machine |
| 🎬&nbsp;[video](plugins/video/README.md) | Downloads the video of a link from YouTube, X, Instagram, TikTok and more, and sends it to you |
| ✉️&nbsp;[mail](plugins/mail/README.md) | Reads and sends mail over IMAP and SMTP |

The installer does not bring them. Send `/plugins` and press the ones you want, ask the agent for one, or use a terminal:

```sh
bbot plugin list             # yours, and the ready ones
bbot plugin install remind
```

They come already built, in under 1 MB each, and work from the next message on, without a restart. When an update of bbot brings later versions, one button updates them. It leaves alone any plugin that you or the agent wrote or changed.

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
    bbot <--> agents["claude · codex · agy<br/>one process per message"]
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

---

<div align="center">

<img src="docs/assets/bbot.svg" alt="" width="64">

[MIT](LICENSE) · Made with 🩸 in [Blood](https://github.com/anomalyco/blood)

</div>
