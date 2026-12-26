# crew

A team of assistants in Telegram. Each has a name, a job, a channel and a memory of its own, and asks you with buttons before it does something that cannot be undone.

It is inspired by Grok Bot, and not connected with xAI.

`/crew` shows who there is, what waits for you, who works for whom, the rules and the routines, without an agent. `/crew skills` lists the skills, and `/crew stop` ends all work that one handed to another. While the crew is empty, it has buttons for a first member: mail, money, study or home.

## What you can say

In **BBOT**, or in the channel of somebody of your crew:

- "I want someone who takes care of my invoices" "Give me Ada, who writes the posts of the shop"
- "Make my Travel channel the one of a new member"
- "Nora, always answer me in English" "What do you know about me?" "Forget that"
- "You can send invoices to Ana without asking" "Always ask me before you spend anything"
- "Who is on my team?" "What did you do this week?"
- "Nora, let Ada write the text for it" "Stop everything they are doing for each other"
- "Make a channel for the shop with Nora and Ada, to sell more" "Take Ada out of Shop"
- "Save this as a skill", also with a video, pictures or a voice message of how you do it. "Which skills are there?" "Delete that one"
- "Give me Nora as a file" and, with such a file from somebody else, "I want this one in my crew"
- "Nora, every weekday at 9 tell me which invoices are due" "On 1 March at 10 remind me of the tax office"
- "Tell me when there is a new release of anomalyco/blood, but only if it breaks something"
- "Which routines do you have?" "Try the one of the invoices now" "Pause it until I say so" "Make it at 8" "Delete it"
- "Look twice a day whether you can take something off my hands" "Stop looking"
- "Let Nora go" "Delete what Nora knew"

A member is a channel: rename it or change what it is for, and you have renamed the member or changed their job. Delete it, and they are let go. What somebody knows is kept until you want it deleted, and comes back if you hire them again.

## Install

```sh
bbot plugin install crew
```

It needs channels: `/channels on`.

## Asking first

Before a member sends, buys, deletes or publishes something, changes who can see it, or does anything else that cannot be undone, you get a card:

> 📤 **Nora** wants to: Send the May invoice to Ana
>
> **Reaches:** ana@example.com \
> **Can be undone:** no \
> **Folder:** /home/me/invoices \
> **Files:** May.pdf (48 KB, 3f2a91bc)
> ```
> mail-invoice --to ana@example.com May.pdf
> ```
> `✅ Allow` `🔁 Always allow` `🚫 No`

- **What runs is what you saw**, to the letter, and Crew runs it, not the agent. A command that is too long for a message comes as a file, and only then can you allow it.
- **It runs once at most**, however often you press, and also if bbot restarts between the card and the press.
- **If all stops while it runs**, such as when the machine restarts or bbot updates itself, you are told that nobody knows whether it was done. It is not run again by itself.
- **The files it names** are looked at again before it runs. If one has changed since the card, nothing runs.
- **After a no** the same command cannot be proposed again until you write.
- **A card that you did not ask for**, because a plugin or another channel began the work, ends after 30 minutes. The others wait.

A command has an hour. What it leaves running in the background is ended with it.

**Rules** say what needs no yes and what always needs one, in your words, for one member or for all: 20 of each at most. If both fit, you are asked. "Always allow" shows the rule that it saves. An agent can take down that you want to be asked more, and you see it with an Undo button. That you want to be asked less counts only once you press a button, or write `/crew allow TEXT`.

### What this does not protect from

It is an agreement with the agents, and not a wall. They run as your user, so an agent could do without asking what your user can do, or change the files of Crew. The rules in your words are read by the agent too, not checked by Crew.

What it does is make the honest way easy, and show you exactly what you say yes to. For a mail that wants to mislead an agent, that is one more thing to get past, and the card is where you would see it. So read whom it reaches, and give rules that are narrow: "send invoices to Ana", not "send mail".

A card shows what a command says, not what it leads to. Crew checks the files that are written out in it, up to 50. It does not follow variables, wildcards, a `cd`, what a script loads, programs that change, or a file that changes in the instant after the check.

## Working together

**One hands work to another** when you ask for it, or when the job is clearly the other's. The other channel shows what was asked, the work is done there with what that member knows, and the answer goes back to who asked, who goes on with it. `/crew` shows who waits for whom.

- One request of yours leads to 6 pieces of work at most, and through no more than 3 hands. Nobody can hand work to somebody who waits for it.
- Three work for others at a time, and the crew gets 30 turns an hour for all of it. The rest waits, and you are told.
- If bbot restarts in the middle, the work is given again, with a note to look first at what is done already. If it fails, you stop it or the member is let go, the one who asked hears that.
- Work that somebody else handed over is no yes of yours: what cannot be undone still comes to you as a card, and the work waits for it.
- `/crew stop` ends all of it. What a member is in the middle of may still come to its end, and goes nowhere: `/stop` in that channel ends it at once.

**A team** is one channel for up to 6 members with one goal. Whoever you name answers, or who fits best, with their name in front. Each keeps their own rules there: what you allowed Nora still needs a yes from you when Ada wants it. A rule is written down for one of them by name, so `/crew allow` does not work there.

**A skill** is how a task is done: when to use it, what it needs, the steps, how to check it, what to give back and what needs your yes. You see the whole text and press a button before it is one, or before it changes. All agents see one line of each, and read the rest when they need it. There are 60 at most, and when their lines do not all fit, the agents are told to ask for the list.

**A file of a member** has the name, the job, the skills that this member saved or used, 5 at most, and up to 8 routines. It has nothing of what the member knows, none of your rules and no secret that Crew has. Look through it before you give it away, since a job, a skill or a routine can name people. When you get one, you see all that is in it first, and nobody is hired before you press the button. Its routines start paused: nothing in them runs or is looked at until you turn each one on. If you have a skill of the same name, yours stays.

## Routines

A routine is work that a member does by itself. You say what and when, see it as a card, and can test, pause or delete it there or in `/crew`. Each run is a turn of the agent in the channel of the member. You do not see it work: you get what it has to tell, and nothing if there is nothing to tell. `/crew` has the last 20 runs of each and how they ended.

It can start:

- **At a time**: every day, on weekdays, on the days you name, once a month, once, or every few minutes, 5 at least.
- **On something new**: issues, pull requests, comments or releases of a GitHub repository, mail from anybody or from somebody, a web page that changed, or a command whose output changed. What was there before does not count. GitHub needs the program `gh`, signed in, a page needs `curl`, and mail needs the plugin [mail](../mail/README.md).
- **On a signal** from a script or a terminal: `bbot call crew signal '{"routine":"Build","text":"it failed"}'`

You can say what matters, such as "only if it got cheaper". The agent judges that at the start of the run, so it costs a turn each time something new comes.

What others wrote reaches the agent marked as data, 4,000 bytes at most, and what cannot be undone still needs your yes. The card for it ends after 30 minutes.

### Times

They are in the time zone of the machine, or in yours: `echo 'Europe/Madrid' | bbot plugin config crew set timezone`

- **On the 31st**, a month without one has its run on the last day.
- **When the clocks change**, 02:30 comes at 03:30 on the day that has no 02:30, and once on the day that has two.
- **If the machine was off**, the last time that was missed runs once, late, and the agent is told what time it was for. If the next one is less than an hour away, the missed one is left out and `/crew` says so. What came while a routine was paused does not count.
- **If bbot restarts during a run**, you are told, with a button to run it again, except for a time run of a routine that comes every few minutes. It does not run again by itself, since nobody knows how much was done.

### Limits

50 routines for each member, with 8 things that start each. 5 web pages in all, read every 15 minutes. GitHub, mail and commands every 5 minutes. 60 runs in an hour in all, and 12 of one routine: what is more waits, and you are told. There is never more than one run of a routine at a time.

A page is read as it is without a browser, so one that is made by scripts looks empty, and one that is different each time cannot be watched. The agent can write a command for these that prints only the part that matters.

If you have not written for 14 days, Crew asks whether to go on, and pauses everything three days later if you do not answer.

## Check-ins

They are off until you turn them on, in `/crew` or by saying so. Once or twice a day the agent of **BBOT** then looks at your chats, at the crew, and at your calendar and mail if it can read them. If there is something that it could take over, it offers that one thing with the buttons `✅ Do it` and `🚫 No`. If not, you hear nothing.

It does only what the offer says. If that is a routine, you confirm the routine too. What got a no is not offered again. Each check-in costs a turn of your agent.

## Secrets

A command may need a password or a key. The agent asks for it by name, bbot asks you in a card of its own, and you answer there: it stays in the settings of the plugin, which only your user can read. A command that needs it gets it in a variable, and the card says so.

Crew leaves it out of what the command prints, also in base64, hex or percent-encoded, and refuses a command or a memory with it inside. It cannot recognise a part of it, or one that is encrypted or spelled backwards. A command that needs no yes can use a secret too, and a misled agent could send it somewhere with one: give the crew keys that can do little.

## What it keeps

- Rules, facts and a log for each member, and a few things for everybody. The rules and the latest facts are in what the agent always reads, and it searches for the rest. At most 20 rules, 150 facts and 100 lines of log each. The oldest lines of the log go by themselves.
- What comes from a mail, a page or a file can be a fact, with its source, and never a rule.
- Nothing that looks like a password, a key or the number of a card.
- What was decided on the cards, for 30 days.
- The teams, the skills, and the work that is handed over until it has ended, or up to an hour longer.
- The routines with their last 20 runs, what a watched page or command said last, and what was offered in check-ins.

All of it is in plain files in the folder of the plugin, which only your user can read.

With the plugin [memory](../memory/README.md), what is known about you in general stays there, for all your agents. Crew then keeps only what is of its members, and says so.
