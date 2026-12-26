import localFont from 'next/font/local';
import Link from 'next/link';
import type { ReactNode } from 'react';
import { Drop } from '@/components/drop';
import { Install } from '@/components/install';
import { appName, repoUrl } from '@/lib/shared';

const poster = localFont({ src: '../fonts/anton.woff2', variable: '--font-poster' });
const typed = localFont({ src: '../fonts/openmono-kinky-400.woff2', variable: '--font-typed' });
const strip = localFont({ src: '../fonts/openmono-brand-700.woff2', variable: '--font-strip' });

/** `color` is the background of the drawing in public/plugins, which the page continues. */
const PLUGINS = [
  { name: 'remind', text: 'Reminders and scheduled work', color: '#f2b020' },
  { name: 'memory', text: 'Facts about you, and your documents', color: '#a0c9b1' },
  { name: 'crew', text: 'Assistants who ask before they act', color: '#95b2c3' },
  { name: 'factory', text: 'From a bug to a draft pull request', color: '#d4ad86' },
  { name: 'calendar', text: 'Google, iCloud, Outlook, Nextcloud', color: '#b0d1e9' },
  { name: 'watch', text: 'Disks, services and websites', color: '#161f41', dark: true },
  { name: 'voice', text: 'Voice notes into text, on your machine', color: '#cab8ee' },
  { name: 'video', text: 'The video of a link, in your chat', color: '#0b514e', dark: true },
  { name: 'mail', text: 'Read, search and send', color: '#e4c9a0' },
  { name: 't3code', text: 'Your T3 Code threads, from your phone', color: '#f2d7d3' },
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

/** A button under a message, as Telegram shows it. Only a picture of one. */
function Button({ children }: { children: ReactNode }) {
  return (
    <span className="-mx-1.5 mb-0.5 mt-2.5 block rounded-lg bg-fd-background py-1.5 text-center text-sm font-medium">
      {children}
    </span>
  );
}

/** The drawing of a plugin on its colour. The text beside it already names the plugin. */
function Art({ name, className }: { name: string; className: string }) {
  return (
    <span className={`block shrink-0 ${className}`} style={{ background: PLUGINS.find((p) => p.name === name)?.color }}>
      <img src={`/plugins/${name}.webp`} alt="" width={560} height={560} loading="lazy" className="plugin-art w-full" />
    </span>
  );
}

/** A piece of the chat, and beside it what happened on the machine and the plugins that did it. */
function Exchange({ time, note, by = [], children }: { time: string; note: string; by?: string[]; children: ReactNode }) {
  return (
    <div className="grid gap-x-16 gap-y-4 lg:grid-cols-[27rem_minmax(0,1fr)]">
      <div className="flex flex-col gap-2">
        <time className="text-center text-sm text-fd-muted-foreground">{time}</time>
        {children}
      </div>
      <div className="flex max-w-[34rem] items-start gap-4 lg:pt-7">
        {by.length > 0 && (
          <div className="flex shrink-0">
            {by.map((name) => (
              <Art key={name} name={name} className="w-20 md:w-28" />
            ))}
          </div>
        )}
        <p className="text-pretty leading-relaxed text-fd-muted-foreground lg:pt-2">{note}</p>
      </div>
    </div>
  );
}

/** What makes the edges of the big letters and of the strips look torn. */
function Torn() {
  return (
    <svg width="0" height="0" className="absolute" aria-hidden>
      <filter id="ink" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="3" seed="7" />
        <feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G" />
      </filter>
      <filter id="torn" x="-5%" y="-20%" width="110%" height="140%">
        <feTurbulence type="fractalNoise" baseFrequency=".05 .09" numOctaves="3" seed="3" />
        <feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G" />
      </filter>
    </svg>
  );
}

export default function HomePage() {
  return (
    <>
      <div className={`${poster.variable} ${typed.variable} ${strip.variable} overflow-hidden bg-[#0a0a0a] text-[#f2f2f2]`}>
        <Torn />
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
        <div className="mx-auto grid max-w-5xl items-center gap-x-10 px-6 pb-14 lg:grid-cols-[22rem_minmax(0,1fr)] lg:pb-24 lg:pt-6">
          {/* The grid of the drop has room at the sides for the interference: it may leave the column. */}
          <Drop className="-ms-[3.25rem] w-[18rem] max-w-none lg:-ms-[6.5rem] lg:w-[36rem]" />
          <div className="relative min-w-0">
            <h1>
              <span
                className="block text-[7.5rem] uppercase leading-[1.15] text-[#dc1f3a] lg:text-[12.5rem]"
                style={{ fontFamily: 'var(--font-poster)', filter: 'url(#ink)' }}
              >
                {appName}
              </span>
              <span
                className="mt-2 block text-[0.92rem] leading-[1.9] sm:text-2xl sm:leading-[1.7]"
                style={{ fontFamily: 'var(--font-typed)' }}
              >
                Claude Code, OpenCode and more,
                <br />
                in your <b className="strip">Telegram chat</b>.
                <br />
                It writes its <b className="strip">own plugins</b>.
                <br />
                Written in <b className="strip">Blood</b>.
              </span>
            </h1>
            <div className="mt-8">
              <Install />
            </div>
            <p className="mt-4">
              Linux, macOS, and Windows with WSL 2.{' '}
              <Link href="/docs/quick-start" className={link}>
                How to set it up
              </Link>
            </p>
          </div>
        </div>
      </div>

      <main className="mx-auto w-full max-w-5xl px-6">
        <section aria-label="An example day" className="flex flex-col gap-14 py-16 md:py-20">
          <Exchange time="9:00" note="You install a small core that only does the chat. Everything else is a plugin, and a new bbot has none: this is its first message.">
            <Bot>
              Do you want me to recommend a few plugins to start with? Or describe what you would like me to do, and we
              will build your own.
              <Button>Recommend plugins</Button>
            </Bot>
          </Exchange>

          <Exchange time="9:12" by={['voice', 'remind']} note="The voice plugin turns it into text on your machine. The remind plugin does the rest.">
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
            <Bot>I will remind you of the laundry at 18:00.</Bot>
          </Exchange>

          <Exchange time="11:40" note="No plugin did this, so the agent wrote one. bbot tested it before turning it on.">
            <You>Add a /disk command</You>
            <Bot>
              New plugin <b>disk</b> 0.1.0: How full the disks are
              <br />
              /disk Free space on each disk
              <Button>Undo</Button>
            </Bot>
          </Exchange>

          <Exchange time="16:05" by={['memory']} note="The memory plugin keeps your documents and what you tell it.">
            <You>Put my new job in my CV and send it to me</You>
            <Bot>
              <span className="font-medium">CV.pdf</span>
              <br />
              Your CV, version 2. The old one is still there.
            </Bot>
          </Exchange>

          <Exchange time="3:27" by={['watch']} note="The watch plugin looks after the machine. No agent runs for it, so it spends none of your subscription.">
            <Bot>nginx.service has failed (exit-code)</Bot>
          </Exchange>
        </section>

      </main>

      <section aria-labelledby="plugins">
        <div className="mx-auto w-full max-w-5xl px-6 pb-8">
          <h2 id="plugins" className="text-2xl font-semibold">
            Plugins
          </h2>
          <p className="mt-3 max-w-[38rem] text-pretty leading-relaxed text-fd-muted-foreground">
            These are ready: send /plugins and press the ones you want.
          </p>
        </div>
        <ul className="grid grid-cols-2 md:grid-cols-3">
          {PLUGINS.map(({ name, text, color, dark }) => (
            <li key={name} style={{ background: color, color: dark ? '#fff5ec' : '#1c0a10' }}>
              <Link href={`/docs/plugins/${name}`} className="group block h-full px-4 pb-5 pt-2 focus-visible:outline-3 focus-visible:-outline-offset-6 focus-visible:outline-current md:px-6 md:pb-7">
                <Art name={name} className="mx-auto max-w-64" />
                <span className="block text-2xl font-bold tracking-tight underline-offset-4 group-hover:underline md:text-3xl">{name}</span>
                <span className="mt-1 block text-pretty leading-snug">{text}</span>
              </Link>
            </li>
          ))}
          {/* As wide as the ten above leave free, in two columns and in three. */}
          <li className="col-span-2" style={{ background: '#f9e29a', color: '#1c0a10' }}>
            <Link href="/docs/write-a-plugin" className="group block h-full px-4 pb-5 pt-2 focus-visible:outline-3 focus-visible:-outline-offset-6 focus-visible:outline-current md:px-6 md:pb-7">
              <img src="/channels/ideas.webp" alt="" width={560} height={560} loading="lazy" className="mx-auto w-full max-w-64" />
              <span className="block text-2xl font-bold tracking-tight underline-offset-4 group-hover:underline md:text-3xl">yours</span>
              <span className="mt-1 block text-pretty leading-snug">Say what you need, and bbot writes it</span>
            </Link>
          </li>
        </ul>
      </section>

      <div className="mx-auto w-full max-w-5xl px-6 pb-20">
        <section className="grid gap-x-16 gap-y-6 py-14 md:py-20 md:grid-cols-[17rem_minmax(0,1fr)]">
          <h2 className="text-2xl font-semibold">Before you install it</h2>
          <div className="flex max-w-[38rem] flex-col gap-4 text-pretty leading-relaxed md:pt-1">
            <p>
              The agents can do anything you can do on that computer, without asking. So can anyone who gets into your
              Telegram account.{' '}
              <Link href="/docs/security" className={link}>
                More on security
              </Link>
            </p>
            <p>
              bbot uses the subscription you already pay for. 2.6 MB, MIT license, written in{' '}
              <a href="https://github.com/anomalyco/blood" className={link}>
                Blood
              </a>
              .{' '}
              <Link href="/docs/architecture" className={link}>
                How it works inside
              </Link>
            </p>
          </div>
        </section>
      </div>
    </>
  );
}
