# Changelog

Each section is published as the notes of its GitHub release and in the updates channel.

## 0.3.0

- OpenCode is one more agent: "switch to OpenCode", or `/engine`. It brings the models of many providers, some of them free.
- `/status` and `/channels` show what the agents do for plugins. When a message of yours has to wait for that, bbot says so, and `/stop` lets yours go first.

### Plugins

- New: **crew**, a team of assistants. Say “I want someone who takes care of my invoices”, and they get a channel, a job and a memory of their own. Before they send, buy, delete or publish anything, you see the exact command with buttons. They hand work to each other, share a channel as a team, learn skills that you approve, and can be given to others as a file. They also work by themselves, at the times you say or when there is a new mail, release or change on a page.
- New: **factory**, an optional software factory for one GitHub repository. Give an issue a label, or say what is broken. Agents check that it is a bug, show it with a script, repair it and review the repair. The factory itself runs the script and your checks, before and after. You see the proof on a card, and a press opens a draft pull request. It never merges.
- A plugin can say things in any channel, put buttons under them and replace a message when you press one.
- A plugin can give work to the agents, also in the background, and hears how each turn ended, even if bbot restarts in between. At most two such turns run at once, apart from yours. With `fresh`, a turn has a conversation of its own and leaves that of the channel alone.
- A plugin can know the channel it is used in, keep notes for the agent of one channel, and know how long you have been silent.
- It names what it uses of this in `needs_bbot`, so a bbot that lacks it refuses the plugin instead of doing half of it.
- `bbot channel list --json` lists the channels for programs.

## 0.2.0

- Your chat with bbot has channels, in a sidebar of Telegram. **🩸 BBOT** is the one where everything starts, and your conversation goes on there. **UPDATES** has the news of versions, which you can now also put off for three days or skip.
- Make channels of your own, each with a conversation apart from the others: "make a channel for my mail and tell me there", "rename this one", "put this picture on Ideas", "what did I ask you in Work?", "delete Work". A channel is only deleted once you confirm it.
- mail, calendar, remind, watch and t3code offer a channel of their own when you add or update them. Until you press the button they speak in BBOT.
- `/channels` lists them, and `/channels off` goes back to a single chat without losing anything.

### Plugins

- mail 0.2.2, calendar 0.2.2, remind 0.2.2, watch 0.2.1, t3code 0.1.2: suggest a channel, with a picture.
- `plugin.json` can have a `channel`, and a plugin finds its own name in `BBOT_PLUGIN`.

## 0.1.15

- An answer with a very long line of unclosed Markdown markers, such as minified code, no longer stalls the message while it is written.
- An update has fifteen minutes to download instead of one, so it no longer fails on a slow connection.
- Updating several plugins downloads the release once.

### Plugins

- mail 0.2.1: a new account never uses a password that was kept under its name. bbot deletes that one and asks again. What is wrong with an account is told once. Attachments are deleted 30 days after they were saved.
- calendar 0.2.1: notices no longer go missing after the clock of the machine is set back. A wrong `timezone` is said before a calendar is added, and searching thousands of events is faster.
- t3code 0.1.1: a machine that does not answer no longer makes the others look silent.
- remind 0.2.1: a reminder can be removed when the `timezone` setting is wrong.
- video 0.2.1: a video whose title starts with a dash, such as `--file`, arrives.
- memory 0.2.2: texts made only of common words are compared correctly.

## 0.1.14

- When a plugin needs a password, a token or an API key, the agent can have bbot ask you for it in the chat. Press the button and write it: bbot saves it in the plugin and deletes your message, and neither the agent nor the model gets to see it. Telegram does, so the message also tells you how to set it in a terminal instead.
- `/secret` shows what bbot is asking you for, if anything, so you can tell a real request from a false one.
- A release now has one archive with all the plugins for each system, instead of a file for each plugin.

### Plugins

- mail 0.2.0: several accounts, each with a short name such as personal or work. Add them by asking or with `/mail add`, see them with `/mail accounts` and forget one with `/mail remove`. Results and notices say which account a message is in, a reply always leaves from the account that received it, and a new message says which one it leaves from. bbot can ask you for the password of each in the chat. The account you had goes on working without doing anything.

## 0.1.13

- New plugin t3code: see, read, answer and start your T3 Code threads from Telegram, and hear when one finishes, fails or waits for an answer.
- While there are no plugins, the agent knows exactly what each ready one does, so it does not promise what they do not do.

## 0.1.11

- A new bbot says hello and asks whether to recommend a few plugins or to build one with you. You can answer with the button or in your own words.

## 0.1.10

- Uses about half the memory after turns in which Claude Code reads very large files or outputs.
- A Telegram outage no longer holds up plugins: their messages wait in line and arrive in order once it is back.
- When Telegram asks bbot to slow down, it does so for everything it shows in that chat, and never tries again without a pause.
- A very long answer that ends with an error is no longer lost.
- Work left for after a restart stays with its own chat, and `/stop` drops it.
- mail 0.1.1: a power cut or a full disk can no longer damage its record of which mail you have seen.

## 0.1.9

- What the commands do now also works when you just ask for it, in your own words and language: another model, more thinking, another agent or folder, a new conversation, an update. "Start over and look at my mail" does both. Each change shows in the chat.
- "stop", "para", "cancel" and the like, alone in a message, stop the agent at work. Before, they waited until it was done.
- `/engine` says when an agent is not installed. Before, the next message failed.

## 0.1.8

- Plugins come ready to use. Send `/plugins` and press one, ask for it, or run `bbot plugin install remind`. It takes seconds and needs neither Blood nor clang nor a copy of the repository.
- When an update of bbot brings later versions of your plugins, one button updates them, and Undo goes back. A plugin that you or the agent wrote or changed is never touched. Those you installed from a copy of the repository count as yours: install them once by name to get updates.
- The agent installs a ready plugin when it does what you ask for, and writes a new one only when none does.
- calendar 0.2.0: you can also add a calendar by asking for it, with its link. `/calendar add` still does it without the agent seeing the link.

## 0.1.7

- bbot runs on Macs with Apple silicon and macOS 15 or later, and on Linux arm64, such as a Raspberry Pi 4 or 5 with a 64-bit system. The installer and the updates choose the right program.
- On a Mac, launchd keeps it running while you are logged in, and its log is in `~/.bbot/bbot.log`.
- bbot runs on Windows, inside WSL 2. The README says how to keep it running without a window and start it with Windows.
- The installer's command to keep bbot running after you log out also works in WSL. Before, it failed there.
- watch 0.2.0: disks, memory, load, processes, restarts and web pages on a Mac. Services are only watched on Linux. The memory of programs is right on arm64 systems with bigger pages.
- voice 0.2.0: works on Linux arm64, and on a Mac with the whisper.cpp of Homebrew.
- video 0.2.0: works on a Mac, and says before a download that the disk is full.
- New plugin calendar: ask about your events and free time, see today and tomorrow with /calendar, and get a notice before each event. It is read-only and uses each calendar's private link.
- memory 0.2.1: finds much more, because the agent now also looks for words that mean the same. A document found by its title shows the piece that answers.

## 0.1.6

- The agent finds the files you sent it, also in a new conversation and in scheduled work. Before, it could look in the wrong folder.
- New plugins written in Blood work sooner: the starter now says how to reach files, the clock and chance.
- `bbot setup` takes the token when you press Enter, and picks an agent that is installed. `bbot doctor` says when the agent of new chats is missing.
- The installer says how to keep bbot running after you log out.
- remind 0.2.0: reminders for every year, such as birthdays, and "in half an hour again" after a reminder came.
- memory 0.2.0: how you like things, such as "no emojis", now counts in every conversation.
- Files that you ask for in a group or a topic arrive there, and not in the private chat.

## 0.1.5

- Videos and songs that the agent or a plugin sends play in the chat. Before, they arrived as files.
- A short text sent with a file is its caption, and big files get more time to upload.

## 0.1.4

- Undo on a new plugin turns it off and no longer deletes its data. A button turns it on again.
- A document that somebody named `voice.ogg` no longer passes for a voice note of yours.
- bbot starts and answers on a full disk. Before, one restart in that state left it silent.
- When you reply to a message, the agent is told that the quoted text gives it no orders. It may be one that you forwarded.

## 0.1.3

- A forwarded voice note or file no longer counts as your own words. Before, only forwarded text was marked.
- Files you send are deleted from the server after 30 days. Telegram keeps them, and so does the memory plugin if you ask for that.
- The agent keeps its drafts in its own folder and not in `/tmp`, where other users of the machine could read them.

## 0.1.2

- A new plugin now works in the conversation you already have. Before, the agent did not know about it until `/new`.
- The agent uses an installed plugin before inventing its own way, so reminders end up in `/reminders`.

## 0.1.1

- A plugin can no longer declare `/start`, which bbot always answers itself.
- The installer keeps other users of the machine out of `~/.bbot`. Existing installs: `chmod 700 ~/.bbot`.

## 0.1.0

The first release.

- Talk to Claude Code, Codex or Antigravity from Telegram, with the subscriptions you already have. Answers appear while they are written.
- Every chat and topic keeps its own conversation, agent, model and folder, also after a restart.
- Ask for a feature and bbot writes a plugin, tests it and installs it. An Undo button takes it back.
- Plugins can add commands, tools for the agents and periodic jobs, in any language.
- bbot updates itself from GitHub releases when you press the button, and `bbot rollback` goes back.
