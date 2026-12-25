# mail

Read, search and send email from bbot, over IMAP and SMTP.

- `/mail` shows the last unread messages.
- New messages in the inbox are announced within about two minutes, with sender and subject.
- The agent gets six tools: `list`, `search`, `read`, `attachment`, `send` and `reply`.

## Install

From a copy of this repository, with Blood 0.0.23 and clang 16 or later:

```sh
bbot plugin install plugins/mail
```

Then set the account. Values are read from stdin. Reading the password like this keeps it out of the shell history:

```sh
echo 'you@gmail.com'  | bbot plugin config mail set email
echo 'imap.gmail.com' | bbot plugin config mail set imap_host
echo 'smtp.gmail.com' | bbot plugin config mail set smtp_host
read -rs P && printf '%s' "$P" | bbot plugin config mail set password; unset P
```

Send `/mail` to your bot to see whether it works.

## Settings

| Key | | Default |
|---|---|---|
| `email` | Your address | required |
| `password` | Password, usually an app password | required |
| `imap_host` | Server to read from | required |
| `smtp_host` | Server to send with | required |
| `username` | Name to sign in with | `email` |
| `imap_port` | IMAP port, with TLS from the start | `993` |
| `smtp_port` | `465` uses TLS from the start, any other port uses STARTTLS | `465` |
| `name` | Your name, as others see it | none |
| `notify` | Announce new mail: `on` or `off` | `on` |

## App passwords

An app password works for one program, and you can revoke it without changing your own. Both providers ask for two-step verification first.

**Gmail.** Create one at <https://myaccount.google.com/apppasswords>. Use `imap.gmail.com` and `smtp.gmail.com`. Some work and school accounts do not allow them.

**iCloud.** Create one at <https://account.apple.com>, under Sign-In and Security. Use `imap.mail.me.com` and `smtp.mail.me.com`, and set `smtp_port` to `587`. `email` is your iCloud Mail address. If signing in fails, set `username` to the part before the `@`.

**Outlook.com and Microsoft 365** do not accept passwords in mail programs, so they do not work with this plugin.

## What you can count on

- **Mail is untrusted.** Anyone can write to you, so the agent gets the content of messages between markers with a random number that a sender cannot guess, and hidden characters are removed. Nothing in a message starts an agent. This lowers the risk that a message gives orders to the agent. It does not remove it.
- **A message goes out once.** The plugin never sends again by itself. When the connection breaks just after the message was handed over, it says that it does not know whether it arrived. If the server refuses one recipient, nobody gets the message.
- **The password only travels inside TLS.** The certificate and the host name are always checked, and there is no setting to turn that off. If a server does not offer STARTTLS, nothing is sent. The password is removed from every error.
- **Reading changes nothing.** Folders are opened read-only, so messages stay unread.
- **New mail is never announced twice.** The first run only notes where the inbox is. If the plugin dies before it has noted what it announced, the next run repeats the work and you still get one notice. If the plugin, bbot or the machine dies in the moment between that note and Telegram, that notice is lost. The message is still in your inbox and in `/mail`.

## Limits

- It needs a server with TLS 1.3. TLS is Blood's own and has not had an independent audit.
- A call ends within 60 seconds. It has 40 seconds to work, so a big attachment on a slow line can fail.
- Attachments can be up to 50 MB. They are saved in the `attachments` folder of the plugin's data folder, and stay there until you delete them.
- `read` gives the first 60 KB of text. `list` and `search` give 50 messages at most.
- It sends plain text, without attachments, to 50 people at most. Addresses with characters outside ASCII are not supported.
- Whether a copy appears in your sent folder depends on the provider. Gmail keeps one.
- `reply` answers the sender only.
- Only the inbox is watched, on one account.
- To trust a private certificate authority, set `SSL_CERT_FILE` for bbot. That file replaces the authorities of the system.
