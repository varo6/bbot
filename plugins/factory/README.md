# factory

A small software factory for one GitHub repository. It takes a bug report to a draft pull request, and stops there: it never merges.

Agents do the thinking, each in a conversation of its own. What counts as proof, the factory runs itself. A step without its proof goes no further, whatever an agent says.

`/factory` shows what it is at, the queue and the last results, with buttons to pause and to stop.

## What you can say

- "Set up the factory for me/shop" "… with the checks `npm ci` and `npm test`" "Take the label `bug` instead"
- "The factory should look at this: the total is wrong with two coupons" "Give issue 42 to the factory"
- "What is the factory at?" "Pause it" "Go on" "Stop what it is doing"
- "Open the drafts without asking me" "Switch the factory off"

Or give an issue the label `factory`. On GitHub only people with rights on the repository can set one. Issues that had it before the setup do not count, unless you name their number. It looks every five minutes.

## Install

```sh
bbot plugin install factory
```

It needs `git` with your name set, and [`gh`](https://cli.github.com) signed in with an account that can push to the repository. It would like a channel of its own, and you should let it have one: its agents work in it, and without channels they hold up your chat.

It does nothing until you set it up. Then it gets a copy of the code, an agent looks at how the repository is tested, and you see the commands on a card. They run only after you confirm, and have to pass on the repository as it is.

## The way of a report

1. **Triage.** An agent reads the report and the code. Only a clear bug or performance problem goes on. You hear about the rest with the reason, and nothing is written on GitHub.
2. **Show it.** An agent writes a script that shows the problem. The factory runs it twice, each time in a clean checkout. Without the bug both times there is no fix. The agent can write the script twice.
3. **Fix.** An agent repairs it: 10 files and 400 lines at most, no binary files, and nothing of the CI, of editors and agents, no links and no keys.
4. **Prove it.** The factory runs the same script on the fix, twice, and then your checks. The agent cannot change the script any more.
5. **Review.** Another agent sees the report, the proof and the change, but not what the first one thinks of it. What it finds goes back to step 3. There are three fixes at most.
6. **You decide.** A card shows what was wrong, the proof, the size and the review: `✅ Open draft pull request` `📄 Show the change` `🗑 Discard`. A yes counts for the commit on that card and no other. Then the factory pushes a new branch and opens the draft.

The script says what it saw with its exit code: **42**, the bug is there. **43**, the right behaviour is there. Anything else, also 0, says nothing. So a script that breaks shows no bug and proves no fix.

## What you can count on

- **One draft at most for a report**, also if bbot or the machine stops at any point. It looks for the pull request before it makes one.
- **It never pushes to the default branch and never forces.** Its branches are called `factory/issue-7-1-3f2a91bc`.
- **One report at a time.** 20 more can wait. While a card waits for you, so do they, for three days at most.
- **Everything ends.** A report has four hours and 14 turns, a script 10 minutes, a check 30, and a checkout 4 GB. What they leave running is ended, and the checkouts are deleted.
- **Your own checkout is not touched.** The factory has a clone of its own, and agents work in copies of it that know no remote.

## What this does not protect from

- **Agents run as your user.** An agent could do what you can do on this machine, also push with your `gh`. The factory checks what comes out, and does not lock agents in.
- **Code of the repository runs on this machine**: the script, your checks and all that they install. They get no variables that look like passwords, but can read your files. Set it up only for a repository whose code you would run yourself.
- **What others write in an issue is given to agents** marked as data, and never gets into a command or a name. That makes it hard to mislead them, not impossible. The label is your first gate and the card your last. Look at the change before you say yes, and more so if you switched the card off.
- **A proof is as good as its script.** The reviewer is told to doubt it. You should too.
- **The pull request is as public as the repository.** It has the script, the reason and the review in it, but nothing that a program printed.

## Limits

- One repository on GitHub, without submodules or LFS, of 2 GB at most.
- Stopping a report does not stop the agent that is at it. It ends by itself, and what it does is not used. `/stop` in the channel ends it at once.
- On a Mac, a program that left its folder and its group can go on after its run.
- It costs turns of your agent: four for a report that goes well, and 14 at most.

## Settings

There are none to edit. What you say in the setup is shown on its card before it counts.

## Thanks

The idea of a factory that wants proof before a fix and a fresh reviewer after it comes from Benny in pstack, by Lauren Tan (poteto), under the MIT licence. Nothing of its text or code is used here.
