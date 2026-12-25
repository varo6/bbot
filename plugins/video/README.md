# video

Send a link, and the video arrives in the chat, ready to play on a phone. It downloads with [yt-dlp](https://github.com/yt-dlp/yt-dlp).

You are the one who has to have the right to download what you ask for.

## What you can say

The link by itself is enough. You can also say what you want of it:

- "https://youtu.be/jNQXAC9IVRw"
- "Bájame esto" and the link
- "Only the audio"
- "From 1:20 to 2:05"
- "The whole thing in 1080p"
- "The first three of this playlist"
- "How are my videos doing?"

The agent has two tools for it, `download` and `status`. `/video` does the same without an agent, so it answers sooner and costs nothing:

```text
/video https://youtu.be/aqz-KE-bpKQ
/video https://youtu.be/aqz-KE-bpKQ audio
/video https://youtu.be/aqz-KE-bpKQ 720p 1:20-2:05
/video                                        what is on its way
```

## Sites

yt-dlp knows more than a thousand sites, and tries to find the video in the pages of the others. From a home connection and without an account, on 25 December 2026:

| Site | |
|---|---|
| YouTube, X, Instagram reels, TikTok, Facebook, Wikimedia Commons | A public video was downloaded and sent |
| Twitch clips, Dailymotion | The video was found. It was not downloaded |
| Reddit, Vimeo | Refused without an account |

This changes from week to week, and a server in a data centre is refused more often than a home. Instagram and X also ask for an account for part of what they have.

## Install

It needs ffmpeg, and for YouTube also [Deno](https://deno.com) 2.3 or later or Node.js 22 or later. The Node.js of Ubuntu 24.04 is older than that. Without one of them YouTube still works for many videos, but not for all.

```sh
sudo apt install ffmpeg   # on a Mac: brew install ffmpeg
```

From a copy of this repository, with Blood 0.0.23 and clang 16 or later:

```sh
bbot plugin install plugins/video
```

yt-dlp itself comes with the first download, from its releases on GitHub and compared with their checksum. It is kept in the folder of the plugin, apart from any other on the machine. When a download fails and the copy was not compared with the latest release for a day, a newer one is fetched and the download tried once more. A new one that does not run does not replace the old one.

To arrive as a video that plays in place, and not as a file, it needs a bbot that sends videos as such (`bbot send --file` with an MP4). With an older one it works the same and arrives as a file.

## Settings

There is one, and most people do not need it: `cookies`, for sites that only show a video to people who are signed in.

1. Sign in to the site in a private window of your browser.
2. Export its cookies with an extension that writes a `cookies.txt` file in the Netscape format, and close that window. yt-dlp [recommends some](https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp).
3. Give the file to the plugin, and delete it:

```sh
bbot plugin config video set cookies < cookies.txt
```

**Whoever has that file is signed in as you.** Export only the cookies of the site you need. Sites can also block accounts that download like this, so use one that you can afford to lose. The cookies are used only after a site has refused to serve the video without them. `bbot plugin config video unset cookies` removes them.

The plugin never reads the cookies of a browser.

## What you can count on

- **You know what is coming.** The answer says the title, the length, the quality and the size. If something fails you hear why: it is private, it was removed, it needs an account, it is not available in your country, it is live.
- **It fits.** Telegram takes 50 MB from a bot. The best quality up to 1080p that fits is chosen, and when it is less than there is, the message says so. A video of up to 10 minutes is made smaller when what fits would look poor. What does not fit is not downloaded, and you are told what can be sent instead: the audio, or a piece.
- **It is not lost, and not sent twice.** It goes on after bbot or the machine restarts. If one of them dies just when Telegram has taken a video, you may get it twice. If Telegram cannot be reached, it is tried again for about an hour.
- **Nothing stays.** A video is deleted once it was sent, and so is what a crash left behind.
- **It does not get in the way.** There is one download at a time, with low priority, and up to 20 wait. Each one stops after 20 minutes or 1 GB, and none starts with less than 2 GB free on the disk.
- **It only goes out.** Links to this machine and to its network are refused, also when a page on the internet leads there.
- **What others write stays text.** The agent reads titles marked as text of others, and they never start an agent.

## Limits

- No live streams, and nothing that is protected or behind a payment.
- Only videos and their sound. Photos of Instagram or X are not downloaded.
- 10 videos of a playlist at a time.
- A piece of more than 10 minutes can start a few seconds early.
- What is only published in a format that phones do not play is converted, up to 10 minutes of it.
- It works on Linux, on x86-64 and arm64, and on macOS.
