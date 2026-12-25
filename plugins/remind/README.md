# remind

Reminders and scheduled work for bbot. Say it in your own words, in any language:

- "Remind me tomorrow at nine to call mum."
- "Recuérdame cada lunes y jueves a las 20:00 que saque la basura."
- "In 20 minutes, tell me to take the pizza out."
- "Every weekday at 8, summarise my unread mail."
- "Laura's birthday is on 15 March, remind me every year."
- "What do I have pending?" and "Move the call to ten."
- "In half an hour again", after a reminder came.

There are two kinds. A **reminder** sends you a text. A **task** starts the agent with your instruction, and you get the result. The agent answers with the exact time it set, such as "Fri 1 Jan 2027, 09:00 CET, in 7 days".

`/reminders` shows what is pending, the next one first. `/reminders remove 3` removes number 3.

## Install

From a copy of this repository, with Blood 0.0.23 and clang 16 or later:

```sh
bbot plugin install plugins/remind
echo 'Europe/Madrid' | bbot plugin config remind set timezone
```

## Settings

| Key | | Default |
|---|---|---|
| `timezone` | Where you live, as an IANA name | the server's, from `/etc/localtime` |

Many servers run in UTC, so set it. Without it every answer says which zone was used. When you change it, times such as "09:00" move to the new zone. Times counted from now, such as "in 20 minutes" or "every 2 hours", stay where they are.

## Tools for the agent

`add_reminder` and `add_task` take `text`, `when` and `repeat`. `list` shows what is pending and the local time. `remove` takes an `id`.

| `when` | `repeat` |
|---|---|
| `09:00` (the next one) | nothing: once |
| `tomorrow 09:00`, `fri 09:00` | `30 minutes`, `2 hours`, `3 days`, `2 weeks` |
| `2027-01-31 09:00` | `daily`, `weekdays`, `mon,wed,fri` |
| `in 20 minutes`, `in 3 days` | `monthly 15`, `yearly 03-15` |

## How it counts

- **Clock changes.** 09:00 stays at 09:00. A time that does not exist that day comes as much later as the clocks moved: 02:30 becomes 03:30. A time that happens twice counts the first time.
- **Minutes and hours** are time that passes, so "every 12 hours" moves by an hour on the clock when the clocks change. Use `daily` to stay on the clock.
- **`monthly 31`** comes on the last day of a shorter month, and `yearly 02-29` on 28 February when there is no 29.
- **After the server was off**, what was missed still comes, marked as late. All the missed times of something that repeats come as one.

## What you can count on

- **A reminder is not lost.** It is marked as done only after Telegram has taken it. If Telegram is out of reach, it is tried again on every tick, and after 10 minutes you are told. The price: when something dies between Telegram taking a message and the mark, or the reply of Telegram is lost, you get that message once more. Each such failure can cost one repeat.
- **A task never runs twice.** It is marked as done before bbot starts the agent. The price: if the plugin, bbot or the server dies in between, that run is lost. Something that repeats comes again at its next time. bbot does not tell a plugin whether the agent started, so the plugin cannot notice.
- **A full disk sends nothing twice.** Nothing leaves while the plugin cannot save, and you are told why.

## Limits

- The clock is looked at every 15 seconds, so things come up to 15 seconds late, and later when bbot is busy.
- One task starts per tick. When several are due, the others start on the next ticks.
- A task goes to your private chat with bbot and joins the conversation there. If an agent is working, it waits for its turn. `/stop` and `/new` drop what is waiting. bbot takes 16 waiting messages and refuses more, tasks included, and says so.
- 200 pending at most, 2,000 bytes of text each. A task repeats every 5 minutes at the most often.
- No end date.
- Version 0.1.0 cannot read `yearly`. Before you go back to it, remove what repeats every year, or it does nothing and says that its file is damaged. Nothing is lost: 0.2.0 reads it again.
- The server needs time zone data (`tzdata`) for any zone but UTC.
