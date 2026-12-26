# mail

Read, search and send email from bbot, over IMAP and SMTP, with one account or several.

- `/mail` shows the last unread messages of every account.
- New messages in any inbox are announced within about two minutes, with sender and subject.
- The agent can list, search, read, send and reply, and download attachments. Every result says which account a message is in.

## Install

```sh
bbot plugin install mail
```

## Add an account

It takes two steps. First ask bbot in your own words, "add my work account, ada@example.com", or do it yourself in Telegram:

```text
/mail add work ada@example.com imap.example.com smtp.example.com
```

The name, `work` here, is one short word. You will see it next to each message, and you use it to say which account you mean.

Then tell bbot that you want to give it the password. It asks you with a button, saves what you write next and deletes your message, and no agent gets to see it. Telegram does, so if you prefer, set it in a terminal on the machine. This shows nothing on the screen and keeps it out of the shell history:

```sh
read -rs P && printf '%s' "$P" | bbot plugin config mail set password.work; unset P
```

**Never send a password without having pressed that button.** It would go to the agent. No tool and no command of this plugin takes one. Send `/mail` to see whether the account works.

`/mail accounts` lists your accounts, and `/mail remove work` forgets one together with its password. To change an account, remove it and add it again. You can have 10. A new account always starts without a password, also when one was left under its name: bbot deletes that one, because it may have been given for other servers.

## App passwords

An app password works for one program, and you can revoke it without changing your own. Both providers ask for two-step verification first.

**Gmail.** Create one at <https://myaccount.google.com/apppasswords>. Use `imap.gmail.com` and `smtp.gmail.com`. Some work and school accounts do not allow them.

**iCloud.** Create one at <https://account.apple.com>, under Sign-In and Security. Use `imap.mail.me.com` and `smtp.mail.me.com`, with `587` as the SMTP port, which you ask the agent for because `/mail add` has no place for it. The address is your iCloud Mail address. If signing in fails, use the part before the `@` as the user name.

**Outlook.com and Microsoft 365** do not accept passwords in mail programs, so they do not work with this plugin.

## If you used it before 0.2.0

There is nothing to do. The account you had is still in the settings of the plugin and works as before, and no notice is lost or repeated by the update. It is called `main` now. To give it another name:

```sh
echo 'personal' | bbot plugin config mail set account
```

You can add others next to it, and remove it like any other.

## Settings

`bbot plugin config mail` shows them, with the passwords hidden.

| Key | | Default |
|---|---|---|
| `notify` | Announce new mail, in all accounts: `on` or `off` | `on` |
| `password.NAME` | Password of the account `NAME` | none |

These are the account in the settings, for those who had one before 0.2.0 or prefer to set one up in a terminal:

| Key | | Default |
|---|---|---|
| `account` | Its name | `main` |
| `email` | Its address | required |
| `password` | Its password, usually an app password | required |
| `imap_host` | Server to read from | required |
| `smtp_host` | Server to send with | required |
| `username` | Name to sign in with | `email` |
| `imap_port` | IMAP port, with TLS from the start | `993` |
| `smtp_port` | `465` uses TLS from the start, any other port uses STARTTLS | `465` |
| `name` | Your name, as others see it | none |

`add` takes the same fields, except for the password.

## Tools for the agent

| Tool | |
|---|---|
| `list` | Messages of a folder, in one account or in all |
| `search` | Messages by text, sender or date, in one account or in all |
| `read` | One message and the list of its attachments |
| `attachment` | Download an attachment |
| `send` | Send a message from an account |
| `reply` | Answer the sender of a message |
| `accounts` | Which accounts there are, and whether they are ready |
| `add` | Add an account, without its password |
| `remove` | Forget an account and its password |

A message is called by its account and its number, such as `work:412`, because `412` alone is another message in another account.

## What you can count on

- **A reply leaves from the account that received the message.** The account is part of what the message is called, and `reply` has no way to use another one.
- **Nothing guesses who sends.** With several accounts, `send` does nothing until it is told which one, and its answer says which one it was.
- **Mail is untrusted.** Anyone can write to you, so the agent gets the content of messages between markers with a random number that a sender cannot guess, and hidden characters are removed. Nothing in a message starts an agent. This lowers the risk that a message gives orders to the agent. It does not remove it.
- **A message goes out once.** The plugin never sends again by itself. When the connection breaks just after the message was handed over, it says that it does not know whether it arrived. If the server refuses one recipient, nobody gets the message.
- **Passwords stay here.** They are in the settings, a file only your user can read, and not in the list of accounts. A password only travels inside TLS, and only to the servers of its account. The certificate and the host name are always checked, and there is no setting to turn that off. If a server does not offer STARTTLS, nothing is sent. The password is removed from every error, also when a server repeats it.
- **Reading changes nothing.** Folders are opened read-only, so messages stay unread.
- **One account does not hold up another.** All are asked at the same time. If one fails, you get the others and a line about the one that failed. The answer waits for a server that accepts the connection and then says nothing, 40 seconds at most.
- **New mail is never announced twice.** The first run only notes where each inbox is. If the plugin dies before it has noted what it announced, the next run repeats the work and you still get one notice. If the plugin, bbot or the machine dies in the moment between that note and Telegram, that notice is lost. The message is still in your inbox and in `/mail`.

## Limits

- It needs a server with TLS 1.3. TLS is Blood's own and has not had an independent audit.
- A call ends within 60 seconds. It has 40 seconds to work, so a big attachment on a slow line can fail.
- Attachments can be up to 50 MB. They are saved in the `attachments` folder of the plugin's data folder, and stay there until you delete them, also after you remove the account.
- `read` gives the first 60 KB of text. `list` and `search` give 50 messages of each account at most.
- It sends plain text, without attachments, to 50 people at most. Addresses with characters outside ASCII are not supported.
- Whether a copy appears in your sent folder depends on the provider. Gmail keeps one.
- `reply` answers the sender only.
- Only inboxes are watched, not other folders. Notices are on or off for all accounts together.
- Going back to version 0.1.1 leaves you with the account in the settings. The others are there again when you update.
- To trust a private certificate authority, set `SSL_CERT_FILE` for bbot. That file replaces the authorities of the system.
