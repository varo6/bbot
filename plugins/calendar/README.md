# calendar

Reads your calendars for bbot, and tells you before an event starts. Ask in your own words, in any language:

- "¿Qué tengo mañana?"
- "Am I free on Thursday afternoon?"
- "¿Cuándo es lo del dentista?"
- "Tell me half an hour before each event", or "no more notices".
- "Every weekday at 8, tell me what I have today." This one needs the plugin [remind](../remind), which starts the agent, and the agent asks this plugin.

`/calendar` shows today and tomorrow without an agent.

It only reads. It cannot make, move or answer an event, because the link it uses does not allow that.

## Install

From a copy of this repository, with Blood 0.0.23 and clang 16 or later:

```sh
bbot plugin install plugins/calendar
echo 'Europe/Madrid' | bbot plugin config calendar set timezone
```

## Add a calendar

Get the calendar's private link and send it to bbot in your own words: "add my work calendar", and the link. The agent does the rest. Then delete your message. **Whoever has that link can read the whole calendar.**

That way the link stays in the conversation and goes to the company that runs the model. With this command it does not, because no agent sees it:

```text
/calendar add work https://calendar.google.com/calendar/ical/…/basic.ics
```

| Provider | Where the link is |
|---|---|
| Google Calendar | On a computer: Settings, the calendar's name, "Secret address in iCal format". Not the public one |
| iCloud | In Calendar, share the calendar and turn on "Public Calendar" |
| Outlook | Settings, Calendar, Shared calendars, Publish a calendar, "Can view all details", the ICS link |
| Nextcloud | The calendar's menu, share link, "Copy subscription link" |
| Others | Look for iCal, ICS or "subscribe" |

`/calendar remove work` forgets a calendar and deletes its copy. You can have 20.

## Settings

| Key | | Default |
|---|---|---|
| `timezone` | Where you live, as an IANA name | the server's, from `/etc/localtime` |

Many servers run in UTC, so set it. Without it every answer to the agent says which zone was used.

You are told 15 minutes before each event. Ask the agent to change that, from 0 to 1440 minutes, or to turn it off. Events of a whole day are quiet, and so are the ones you declined.

## Tools for the agent

| Tool | |
|---|---|
| `events` | The events between two days |
| `find` | When something is, by words of its title, place or notes, from a year ago to two years from now |
| `free` | The free time of a day, from 08:00 to 22:00 unless told otherwise |
| `calendars` | Which calendars there are, and whether they can be read |
| `notice` | How long before an event you are told |
| `add` | Add a calendar by its link |
| `remove` | Forget a calendar |

## What you can count on

- **The link stays here.** It is in a file only your user can read. No answer, error or log line has it. When an agent adds it, the link is for a moment among the arguments of a program, where other users of the server could see it. Only the name of its server is shown. It is not in the settings of the plugin because those are single values with fixed names, and this is a list that is checked before it is saved.
- **Your network is out of reach.** Only https, and never an address inside the server's network, not even through a redirect.
- **What strangers write is data.** Anybody who sends you an invitation chooses its text. The agent gets it between markers that say so, and nothing in an event can start an agent.
- **A notice is not lost.** It counts as sent only after Telegram has taken it. The price: when something dies in the moment between the two, it comes again, and says that you may have had it already. If the server was off, a notice comes up to 10 minutes after the start, and later than that not at all.
- **An event that is moved is told again**, before its new time.
- **When a server cannot be reached**, answers come from the last copy and say how old it is. After 6 hours you are told once.
- **What it does not understand, it says.** An event with a repetition it does not follow is named in the answer, and so is the number of events it could not read.

## How it reads a calendar

It follows RFC 5545: daily, weekly, monthly and yearly repetitions with `INTERVAL`, `COUNT`, `UNTIL`, `BYDAY`, `BYMONTHDAY`, `BYMONTH`, `BYSETPOS` and `WKST`, extra and missing days, and single events of a series that were moved or cancelled. Time zones may have IANA names, the names of Windows that Outlook writes, or a description in the file.

- 25,000 random repetitions and files were compared with two well-known Python libraries: 13,200 rules with python-dateutil, all the same, and 12,000 files with recurring-ical-events, all the same except for one kind of case. An event that lasts "8 hours" (`DURATION:PT8H`) over a change of the clock lasts 8 hours here, as the RFC says, and until the same hour on the clock there.
- 09:00 stays at 09:00 when the clocks change. A time that does not exist that day comes as much later as the clocks moved, and one that happens twice counts the first time.

## Limits

- Changes take time to arrive. The server is asked every 15 minutes, and again before an answer when the copy is older than 5. A file over 2 MB from a server that cannot say "nothing changed" is asked for once an hour. Many providers also make the file again only every few hours, and nothing here can speed that up.
- Notices come up to a minute late, or a minute and a half when a server is slow.
- Not followed: `BYWEEKNO`, `BYYEARDAY`, repetitions by the hour or faster, and calendars that are not Gregorian. Those events are named as not certain.
- A Nextcloud at home, on the network of the server, cannot be read, nor a server without TLS 1.3 or with a certificate of its own. `SSL_CERT_FILE` in the environment of bbot can name other authorities.
- That you declined an invitation is only known when the calendar has your address as its name, as the main one of Google does.
- 32 MB for each calendar. An answer lists 80 events at most and says how many it left out.
- The server needs time zone data (`tzdata`) for any zone but UTC.
