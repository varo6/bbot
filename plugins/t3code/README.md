# t3code

Handles your [T3 Code](https://t3.codes) threads from Telegram: see what they are doing, read one, answer it, start one, and hear when one finishes, fails or waits for an answer.

`/t3` shows the threads that wait for you, those that work and the last ones that ended, without an agent. `/t3 ~/code/app` shows those of one project.

## What you can say

The agent has six tools: `threads`, `read`, `send`, `start`, `follow` and `limits`.

- "¿Qué están haciendo mis hilos?" "What does the login thread say?"
- "Dile al hilo de la web que sí, que lo publique"
- "Start a thread in ~/code/app that updates the dependencies, in its own worktree"
- "Avísame cuando termine el hilo de las traducciones"
- "Tell me whenever any thread of ~/code/app finishes" "Stop telling me about app"
- "¿Cuánto me queda de Claude y de Codex?"

A thread can be named by its id, its link or words of its title that no other one has.

You are told by itself about the threads you start or write to from here, until their work ends. Any other thread, or a whole project, is followed when you ask.

## Install

```sh
bbot plugin install t3code
```

T3 Code has to be running. The plugin uses its command `t3`, which it looks for in the `PATH`, in `~/.local/bin` and where the app keeps its versions.

T3 Code has no command that lists projects, so the plugin remembers those you use. The first time, say the folder. Or name them from the start in the setting `projects`, with commas in between:

```
~/code/app, ~/code/web
```

## T3 on another machine

The setting `machines` gives a name to each one, and how `ssh` reaches it:

```
pc=me@192.168.1.20, laptop=laptop
```

Then put the name in front of a project: `pc:~/code/app`. In the setting `projects` too.

- The user that bbot runs as needs to get in with a key and without a password. A service has no ssh agent, so a key with a passphrase does not work.
- Connect once by hand as that user, to accept the key of the machine: `ssh me@192.168.1.20 true`.
- For a port or a key of its own, give the machine a name in `~/.ssh/config` and use that one.
- A machine that is off is asked less and less often, up to every ten minutes, and does not hold up the others. You are not told about it. Ask what is being followed to see it.

## What you can count on

- **Each thing is told once**, also when bbot or the machine restarts. What was over before you asked to follow a thread is not told.
- **A notice is not lost.** It stays due until bbot has delivered it to Telegram. If the machine dies just after sending, you may get the same message twice.
- **Several at once share a message**, and of one thread you only get the latest.
- **It costs nothing while nothing is followed.** Asking T3 Code takes about a second of CPU time, so it is asked every half a minute while something you follow works, every two minutes while it does not, and less when T3 Code is closed.
- **It never starts an agent of bbot.** What a thread says reaches the agent only when you ask for it, and marked as the text of others.
- **It only uses the command `t3`.** It does not read the files of T3 Code, where its credentials are, and leaves out the email addresses that `limits` comes with.

## Limits

- A notice comes up to half a minute after it happens, and up to two minutes for a thread that was not working.
- When several turns begin and end between two looks, only the last one is told.
- Two requests for a permission in the same turn can look like one when the first is answered between two looks. Questions are told apart.
- It cannot say what a thread asks, because the command `t3` does not. The link in the notice opens the thread, where the question is.
- When a message is sent and no answer comes back, the plugin cannot know whether it arrived. It says so, and does not send it again.
- It cannot settle, stop or configure a thread, nor approve what one asks permission for. The link in each notice opens it in T3 Code.
