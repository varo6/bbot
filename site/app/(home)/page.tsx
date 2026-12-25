import Link from 'next/link';
import type { ReactNode } from 'react';
import { Eyes } from '@/components/eyes';
import { Install } from '@/components/install';
import { appName, repoUrl } from '@/lib/shared';

const PLUGINS = [
  ['remind', 'Reminders, and work for the agent at a set time'],
  ['memory', 'Facts about you, and your documents with all their versions'],
  ['calendar', 'Reads Google, iCloud, Outlook and Nextcloud calendars'],
  ['watch', 'Disks, services and websites'],
  ['voice', 'Turns voice notes into text, on your machine'],
  ['video', 'Downloads the video of a link and sends it to you'],
  ['mail', 'Reads, searches and sends, over IMAP and SMTP'],
];

const link = 'underline decoration-1 underline-offset-4 hover:decoration-2';

function You({ children }: { children: ReactNode }) {
  return (
    <p className="ms-auto w-fit max-w-[85%] rounded-2xl rounded-br-sm bg-blood px-4 py-2.5 text-white">{children}</p>
  );
}

function Bot({ children }: { children: ReactNode }) {
  return <div className="w-fit max-w-[85%] rounded-2xl rounded-bl-sm bg-fd-muted px-4 py-2.5">{children}</div>;
}

/** A piece of the chat, and beside it what happened on the machine. */
function Exchange({ time, note, children }: { time: string; note: ReactNode; children: ReactNode }) {
  return (
    <div className="grid gap-x-16 gap-y-4 md:grid-cols-[27rem_minmax(0,1fr)]">
      <div className="flex flex-col gap-2">
        <time className="text-center text-sm text-fd-muted-foreground">{time}</time>
        {children}
      </div>
      <p className="max-w-[34rem] text-pretty leading-relaxed text-fd-muted-foreground md:pt-9">{note}</p>
    </div>
  );
}

export default function HomePage() {
  return (
    <>
      <div className="bg-blood text-white">
        <header className="mx-auto flex max-w-5xl flex-wrap items-baseline justify-between gap-x-8 gap-y-2 px-6 py-6">
          <span className="text-xl font-bold">{appName}</span>
          <nav className="flex gap-6">
            <Link href="/docs" className="hover:underline">
              Docs
            </Link>
            <Link href="/docs/changelog" className="hover:underline">
              Changelog
            </Link>
            <a href={repoUrl} className="hover:underline">
              GitHub
            </a>
          </nav>
        </header>
        <div className="mx-auto grid max-w-5xl gap-x-12 gap-y-10 px-6 pb-16 pt-8 md:grid-cols-[minmax(0,1fr)_21rem] md:pb-24 md:pt-16">
          <Eyes className="w-52 md:order-last md:w-full" />
          <div className="min-w-0">
            <h1 className="text-balance text-[2rem] font-semibold leading-[1.15] md:text-[2.6rem]">
              A Telegram bot that runs Claude Code, Codex or Antigravity on your computer
            </h1>
            <p className="mt-5 max-w-lg text-pretty text-lg leading-relaxed">
              You write to it from your phone and it works on the machine at home, with the subscription you already pay
              for.
            </p>
            <div className="mt-8">
              <Install />
            </div>
            <p className="mt-4">
              For Linux and macOS, and Windows through WSL 2.{' '}
              <Link href="/docs/quick-start" className={link}>
                How to set it up
              </Link>
            </p>
          </div>
        </div>
      </div>

      <main className="mx-auto w-full max-w-5xl px-6 pb-20">
        <section aria-label="An example day" className="flex flex-col gap-14 py-16 md:py-20">
          <Exchange
            time="9:12"
            note={
              <>
                The voice note is turned into text on your machine, by whisper.cpp. At 18:00 the reminder comes from a
                small program, so no agent has to start for it.
              </>
            }
          >
            <You>
              <span className="flex items-center gap-3">
                <svg viewBox="0 0 84 20" className="h-5 w-[5.25rem]" fill="currentColor" role="img" aria-label="Voice note">
                  {[6, 10, 16, 9, 13, 20, 14, 7, 11, 18, 12, 5, 9, 15, 8, 4].map((h, i) => (
                    <rect key={i} x={i * 5.3} y={(20 - h) / 2} width="2.6" height={h} />
                  ))}
                </svg>
                <span className="text-sm">0:05</span>
              </span>
            </You>
            <Bot>I will remind you at 18:00 to take the laundry out.</Bot>
          </Exchange>

          <Exchange
            time="11:40"
            note={
              <>
                There was no such command, so the agent wrote a plugin with its own tests. bbot turns a plugin on only if
                it builds, passes those tests and answers a trial request. The button takes it out again.
              </>
            }
          >
            <You>Add a /disk command, and warn me over 90{"\u00a0"}%</You>
            <Bot>
              New plugin <b>disk</b> 0.1.0: How full the disks are
              <br />
              /disk Free space on each disk
              <span className="-mx-1.5 mb-0.5 mt-2.5 block rounded-lg bg-fd-background py-1.5 text-center text-sm font-medium">
                Undo
              </span>
            </Bot>
          </Exchange>

          <Exchange
            time="16:05"
            note={
              <>
                The memory plugin keeps your documents, and what you have told it about yourself. Both are still there
                after you start a new conversation or change from Claude to Codex.
              </>
            }
          >
            <You>Put my new job in my CV and send it to me</You>
            <Bot>
              <span className="font-medium">CV.pdf</span>
              <br />
              Your CV, version 2. The old one is still there.
            </Bot>
          </Exchange>

          <Exchange
            time="3:27"
            note={
              <>
                This one you did not ask for. The watch plugin looks at your disks, services and websites all day without
                using the agent, so it spends nothing from your subscription.
              </>
            }
          >
            <Bot>nginx.service has failed (exit-code)</Bot>
          </Exchange>
        </section>

        <section className="grid gap-x-16 gap-y-6 border-t py-14 md:grid-cols-[17rem_minmax(0,1fr)]">
          <div className="min-w-0">
            <h2 className="text-2xl font-semibold">Plugins</h2>
            <p className="mt-3 text-pretty leading-relaxed text-fd-muted-foreground">
              bbot itself only does the chat. These seven are ready to install from Telegram with /plugins. For anything
              else, ask the agent or{' '}
              <Link href="/docs/write-a-plugin" className={`text-fd-foreground ${link}`}>
                write your own
              </Link>{' '}
              in any language.
            </p>
          </div>
          <dl className="flex flex-col gap-3.5 md:pt-1">
            {PLUGINS.map(([name, text]) => (
              <div key={name} className="grid sm:grid-cols-[7rem_minmax(0,1fr)]">
                <dt>
                  <Link href={`/docs/plugins/${name}`} className={`font-medium ${link}`}>
                    {name}
                  </Link>
                </dt>
                <dd className="text-fd-muted-foreground">{text}</dd>
              </div>
            ))}
          </dl>
        </section>

        <section className="grid gap-x-16 gap-y-6 border-t py-14 md:grid-cols-[17rem_minmax(0,1fr)]">
          <h2 className="text-2xl font-semibold">Before you install it</h2>
          <div className="flex max-w-[38rem] flex-col gap-4 text-pretty leading-relaxed md:pt-1">
            <p>
              The agents run as your user and never stop to ask for permission. Anyone who gets into your Telegram
              account, or finds the token of the bot, can do whatever you can do on that computer. Turn on two-step
              verification in Telegram, and give bbot a user of its own if the machine matters.{' '}
              <Link href="/docs/security" className={link}>
                More on security
              </Link>
            </p>
            <p>
              It is one program of 2.6 MB or less that uses under 10 MB of memory while it waits. The agents are the
              official ones, which you install and sign in to yourself.
            </p>
            <p>
              bbot is written in{' '}
              <a href="https://github.com/anomalyco/blood" className={link}>
                Blood
              </a>
              , under the MIT license.{' '}
              <Link href="/docs/architecture" className={link}>
                How it works inside
              </Link>
            </p>
          </div>
        </section>
      </main>
    </>
  );
}
