# crew

A team of assistants in Telegram. Each has a name, a job, a channel and a memory of its own, and asks you with buttons before it does something that cannot be undone.

It is inspired by Grok Bot, and not connected with xAI.

`/crew` shows who there is, what waits for you, who works for whom and the rules, without an agent. `/crew skills` lists the skills, and `/crew stop` ends all work that one handed to another. While the crew is empty, it has buttons for a first member: mail, money, study or home.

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

**A file of a member** has the name, the job and the skills that this member saved or used, 5 at most. It has nothing of what the member knows, none of your rules and no secret that Crew has. Look through it before you give it away, since a job or a skill can name people. When you get one, you see all that is in it first, and nobody is hired before you press the button. If you have a skill of the same name, yours stays.

## Secrets

A command may need a password or a key. The agent asks for it by name, bbot asks you in a card of its own, and you answer there: it stays in the settings of the plugin, which only your user can read. A command that needs it gets it in a variable, and the card says so.

Crew leaves it out of what the command prints, also in base64, hex or percent-encoded, and refuses a command or a memory with it inside. It cannot recognise a part of it, or one that is encrypted or spelled backwards. A command that needs no yes can use a secret too, and a misled agent could send it somewhere with one: give the crew keys that can do little.

## What it keeps

- Rules, facts and a log for each member, and a few things for everybody. The rules and the latest facts are in what the agent always reads, and it searches for the rest. At most 20 rules, 150 facts and 100 lines of log each. The oldest lines of the log go by themselves.
- What comes from a mail, a page or a file can be a fact, with its source, and never a rule.
- Nothing that looks like a password, a key or the number of a card.
- What was decided on the cards, for 30 days.
- The teams, the skills, and the work that is handed over until it has ended, or up to an hour longer.

All of it is in plain files in the folder of the plugin, which only your user can read.

With the plugin [memory](../memory/README.md), what is known about you in general stays there, for all your agents. Crew then keeps only what is of its members, and says so.
