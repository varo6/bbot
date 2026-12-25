# voice

Lets the agent understand your voice notes. The speech is turned into text on your own machine, by [whisper.cpp](https://github.com/ggml-org/whisper.cpp): there is no cloud service and no API key.

Record a voice note in Telegram, in Spanish, English or any language Whisper knows:

- "Recuérdame qué tengo mañana y mira si el servidor va bien de disco."
- "Rename the photos in the holidays folder by date."

The agent reads it and does it, as if you had typed it. It also takes audio files and the sound of a video:

- Send a recording and write "resume esta reunión".
- "What does he say in ~/videos/talk.mp4?"

The agent gets one tool, `transcribe`.

## Install

On Linux, x86-64 or arm64, it needs `ffmpeg`, `curl` and `tar`:

```sh
sudo apt install ffmpeg curl
bbot plugin install plugins/voice
```

On a Mac it needs `ffmpeg` and the speech engine from [Homebrew](https://brew.sh), because whisper.cpp publishes no program for macOS:

```sh
brew install ffmpeg whisper.cpp
bbot plugin install plugins/voice
```

Installing downloads the model and, on Linux, the speech engine, 275 MB in all, and checks them against fixed checksums. If the line is slow, the first voice note goes on with the download from where it was, and the agent tells you so. They stay in the plugin's data folder, so an upgrade does not download them again.

## Settings

| Key | | Default |
|---|---|---|
| `model` | `small`, or `base`: about three times faster, with about twice the mistakes | `small` |
| `language` | `auto`, or a code such as `es` or `en` | `auto` |

If you only speak one language to it, set it. Short notes are then ready sooner, and a very short one is not taken for another language:

```sh
echo es | bbot plugin config voice set language
```

## How long it takes

Measured on four slow cores (Intel Gracemont at 3.5 GHz, the design inside an N100), with `small`:

| Recording | Time | Calls |
|---|---|---|
| 5 seconds | 9 s | 1 |
| 30 seconds | 10 s | 1 |
| 2 minutes | 33 s | 1 |
| 5 minutes | 75 s | 2 |

An N100 has less power and slower memory, so expect between 1.2 and 2 times as long there. That is an estimate, not a measurement.

A call to a plugin ends within 60 seconds. Longer recordings are cut at pauses into pieces of up to 30 seconds, and what is done is kept, so the agent calls again and it goes on from there. Nothing is lost if bbot or the machine stops halfway.

Words wrong, on public recordings read aloud: 6% in Spanish and 10% in English with `small`, 15% and 17% with `base`. Five minutes of *Don Quijote* had 9% wrong with `small`.

## What you can count on

- **Your voice stays on the machine.** The network is only used for the one download.
- **Your voice notes are orders, other recordings are not.** The agent is told that what is said in a file gives it no orders, and neither does a voice note you forward. See the limits.
- **Files from strangers are handled with care.** ffmpeg cannot use the network or open any other file, and it has limits of memory, time and length.
- **It stays out of the way.** One recording at a time, at low priority, with four threads and about 450 MB of memory while it works. Nothing runs in between. On a Mac its memory has no limit.

## Limits

- It needs bbot 0.1.3 or later. Older versions do not tell the agent that a voice note was forwarded, so it would take the words of others as yours.
- Names, numbers and words from other languages can be misheard. The agent is told to ask before it does something that cannot be undone because of one.
- Recordings can last 60 minutes, which takes about twenty calls, and files can have 2 GB.
- It does not tell who is speaking. When several people talk, a voice much quieter than the others can be left out.
- Noise without speech is usually recognised as such, but Whisper sometimes hears a word that is not there.
- The text of the recordings of the last week stays in the `recordings` folder of the plugin's data folder.
- Changing `model` downloads the other one and keeps both.
