# memory

What bbot remembers about you, whichever agent you talk to and after every `/new`: facts that build up a profile, and documents such as your CV with all their versions.

You talk as usual, in Spanish or English, and the agent does the rest:

- "Remember that I'm allergic to nuts." "Recuerda que Ana cumple el 3 de mayo."
- "Ahora trabajo en Acme." The old job stays, as history.
- "Guarda mi CV", with the file. "Actualiza mi CV." "Mándame mi CV."
- "¿Qué sabes de mí?"
- "Borra lo de mi antiguo trabajo."

The agent also saves lasting facts that you mention in passing, and tells you. It is told to save health, identity numbers and money only when you ask.

In Telegram:

| Command | |
|---|---|
| `/memory` | How much there is, and the latest facts |
| `/memory WORDS` | Search facts and the text of documents |
| `/memory docs` | List the documents |
| `/memory forget ID` | Delete a fact, or a document with all its versions |
| `/memory restore ID` | Bring it back, for 30 days. Without an ID, list what was deleted |

What you like, such as "no emojis" or "answer in Spanish", is told to the agent in every conversation, and not only when it searches. Preferences that came from a page or a document are left out.

The agent has six tools: `save`, `search`, `profile`, `keep_document`, `get_document` and `forget`.

## Install

From a copy of this repository, with Blood 0.0.23 and clang 16 or later:

```sh
bbot plugin install plugins/memory
```

There are no settings. To search inside PDFs, the machine needs `pdftotext`, which is in the package `poppler-utils` (`poppler` on Arch and macOS). Without it the PDF is kept, and the agent can read it and add the text itself.

## Your files

Everything is in `~/.bbot/plugins/memory/data`, in plain files that only you can read:

```text
facts/work.md                                   one line for each fact
documents/work/CV/v2-2026-12-25/CV.pdf          one folder for each version
documents/work/CV/v2-2026-12-25/CV.pdf.txt      the text that search reads
forgotten/                                      what was deleted in the last 30 days
```

A line is `- 2026-12-25 Works at Acme`, or `- 2024-03-01..2026-12-25 Works at Beta` for something that is past. The dates are when it was noted and when it stopped being true. Edit the files as you like: the dash and the date are optional, headings are ignored, and every other line is a fact. A line or a file that gets broken does not affect the others. You can add files of your own, such as `facts/recipes.md`.

**Back up:** `cp -a ~/.bbot/plugins/memory/data ~/memory-backup`. Copy it back to restore it.

**Delete everything:** `rm -rf ~/.bbot/plugins/memory/data/{facts,documents,forgotten}`. `bbot plugin remove memory` deletes it too, with the plugin. To delete only what is in the bin, remove `forgotten`.

## What you can count on

- **Nothing is lost half way.** Several agents can save at once, and the plugin can be killed at any moment. What it said it saved is there, whole.
- **No copies pile up.** A fact that is there already is not saved again. One that is nearly the same is refused, and the agent has to say whether it corrects the old one, replaces it or is another fact.
- **No passwords.** Text that looks like a password, a PIN, a token or a private key is refused. This is a guess from how it looks: it can miss one, and it can refuse something harmless. Documents are only checked for private keys.
- **Notes are not orders.** Mail or web text that an agent saved could pretend to be you. Results are marked as notes, text from documents is marked as somebody else's, characters you cannot see are removed, and facts carry a source when they do not come from you. This lowers the risk. It does not remove it.
- **Nothing leaves the machine.** The plugin does not use the network. What the agent reads goes to its provider, like the rest of the conversation.

## Limits

- Search goes by words, not by meaning. It ignores case, accents and plurals, and gives a little weight to words of the same family (`trabajo`, `trabaja`). It does not translate, so the agent is told to try both languages.
- A search shows 10 results. The whole profile shows 30 facts for each topic, and one topic shows 200.
- With 10 000 facts and 20 documents, a search takes about 0.1 seconds, a save 0.2, and both 15 MB of memory.
- A fact has 1000 characters at most, and a document 50 MB.
- Text is read from PDF, DOCX, ODT, HTML, Markdown and plain text: the first 300 pages of a PDF, and the first 200 KB of text. Photos and scans have none, but the agent can look at them and add it.
- Only the newest version of a document is searched. All of them can be read and sent.
- One version of a document cannot be deleted from the chat. Delete its folder.
- If you edit a file while an agent saves to it, the last one to write wins.
- What was deleted goes for good with the first change after 30 days.
- It does not write CVs or make PDFs. The agent does.
