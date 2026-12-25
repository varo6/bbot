# Changelog

Each section is published as the notes of its GitHub release and in the updates channel.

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
