# watch

Watches the machine bbot runs on, its services and your web addresses, and writes to you when something goes wrong and when it is fine again.

Without any settings it watches:

- every disk, from 90% full
- memory, from 95% used
- systemd units that fail, those of the system and those of your user
- restarts of the machine

`/server` shows how the machine is: uptime, load, temperature, memory, disks, failed units, the busiest processes and what is wrong now.

## What you can say

The agent has five tools: `status`, `list`, `add`, `remove` and `mute`.

- "Avísame si se cae midominio.com"
- "Tell me if https://example.com/health stops saying ok"
- "Avisa si nginx deja de funcionar"
- "Warn me when /data is over 80%"
- "Avísame si la carga pasa de 8 durante media hora"
- "I am going to restart the server, no alerts for an hour"
- "¿Qué estás vigilando?" "Deja de vigilar midominio.com"

| `what` | Alert |
|---|---|
| `example.com`, `https://example.com/path` | It does not answer with a status from 200 to 299 after redirects, or with the `status` you say, or `text` is missing. For https also when its certificate ends in less than 10 days |
| `nginx.service` | The unit is not running, has failed or keeps restarting. For a task that runs from time to time, only when it fails |
| `disk`, `disk:/data` | Every disk, or one with a `limit` of its own |
| `memory` | Used memory reaches `limit` |
| `load` | The 5 minute average reaches `limit` for 15 minutes. The default is the number of CPUs |
| `units` | Any unit fails |
| `reboot` | The machine restarted |

`minutes` makes an alert wait until the problem has lasted that long.

## Install

From a copy of this repository, with Blood 0.0.23 and clang 16 or later:

```sh
bbot plugin install plugins/watch
```

There are no settings.

## What you can count on

- **One message for each problem.** It comes when two checks in a row, a minute apart, see the problem. Another one comes when it is over, with how long it lasted. In between there is one reminder a day. Several problems at once share a message.
- **What comes and goes does not fill your phone.** A problem has to be gone for 2.5 minutes before it counts as over, and longer each time it comes back within an hour.
- **An alert is not lost.** It stays due until bbot has delivered it to Telegram, also when the network fails or bbot or the machine restarts in between. If one of them dies just after sending, you may get the same message twice.
- **A slow address delays nothing else.** Everything is checked at the same time, and each check has its own time limit: 15 seconds for an address to answer.
- **It costs little.** With ten watches, a check every minute takes about 20 ms of CPU time.
- **It never starts an agent**, and what a web page says is not shown to anybody.

## On a Mac

It watches disks, memory, load, restarts and web addresses, and `/server` shows the busiest processes. There are differences:

- **Services are not watched.** Those of launchd do not say clearly whether they failed. A watch for a unit is refused, and `list` says that `units` is not being watched.
- **There is no temperature.** macOS only tells it to root.
- The disk of the system counts as `/`, with the use of the volume that holds your data. External disks are watched too, and images that cannot be written to are not.
- Used memory is what Activity Monitor calls used. Swap is not shown, because it grows when needed.

## Limits

- It cannot tell you that the machine is off, that bbot is not running or that the network is down until that is over. For that you need something outside this machine.
- It sees addresses from this machine. A site can work here and fail for others.
- It only speaks TLS 1.3, with Blood's own TLS, which nobody has audited. `add` refuses an address that cannot do that. To trust your own authority, set `SSL_CERT_FILE` for bbot.
- An outage that is over within a minute or two can go unnoticed. So can a service that crashes and is running again at each check.
- Every restart is told, also the ones you ask for. Mute the alerts before.
- Disks on the network and those in memory, such as `/tmp` on many systems, are not watched.
- It does not need root. Without it, `/server` can miss processes of others if the system hides them. The units of your user are seen when bbot runs as that user with `XDG_RUNTIME_DIR` set, as it does as a user service.
- In a container without systemd it says so and watches the rest. Memory, load and uptime are then those of the whole machine.
- There can be 40 watches.
