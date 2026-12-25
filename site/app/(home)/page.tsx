import Link from 'next/link';
import type { ReactNode } from 'react';
import { Install } from '@/components/install';
import { repoUrl } from '@/lib/shared';

const SAID = [
  ['“Put my new job in my CV and send it to me”', 'The PDF arrives in the chat. The old version is kept.'],
  ['“What do I have tomorrow?”', 'It reads your calendars and tells you.'],
  ['A voice note of five seconds', 'Turned into text on your own machine, then done.'],
  ['“Use Opus for this, and think more”', 'Another model from now on, in this chat only.'],
  ['“Warn me when the disk goes over 90 %”', 'It keeps an eye on it, without an agent running.'],
];

const PLUGINS = [
  ['⏰', 'remind', 'Reminders, and work for the agent at a set time'],
  ['🧠', 'memory', 'Facts about you, and your documents with their versions'],
  ['📅', 'calendar', 'Google, iCloud, Outlook and Nextcloud calendars'],
  ['🖥️', 'watch', 'Disks, services and websites, with a warning in time'],
  ['🎤', 'voice', 'Voice notes, understood on your own machine'],
  ['🎬', 'video', 'The video of a link, sent to your chat'],
  ['✉️', 'mail', 'Your mail over IMAP and SMTP'],
];

const GROWS = [
  ['You ask', '“Add a /disk command.” In your own words, in the same chat.'],
  ['The agent writes it', 'A small program with its tests, in a folder of its own.'],
  ['It has to pass', 'It must build, pass its tests and answer a check. If not, nothing changes.'],
  ['You keep the last word', 'bbot says what is new, with an Undo button.'],
];

function Section({ title, lead, children }: { title: string; lead: string; children: ReactNode }) {
  return (
    <section className="mx-auto w-full max-w-6xl px-6 py-14 md:py-20">
      <h2 className="text-balance text-3xl font-bold md:text-4xl">{title}</h2>
      <p className="mt-3 max-w-2xl text-pretty text-lg text-fd-muted-foreground">{lead}</p>
      <div className="mt-9">{children}</div>
    </section>
  );
}

export default function HomePage() {
  return (
    <main className="flex-1">
      <section className="mx-auto grid w-full max-w-6xl items-center gap-12 px-6 py-14 md:py-20 lg:grid-cols-[1.05fr_1fr]">
        <div className="min-w-0">
          <img src="/bbot.svg" alt="" width={104} height={104} className="-ms-3" />
          <h1 className="mt-4 text-balance text-5xl font-extrabold leading-[1.02] md:text-6xl">
            Your server, in a Telegram chat
          </h1>
          <p className="mt-5 max-w-xl text-pretty text-lg text-fd-muted-foreground">
            bbot drives Claude Code, Codex and Antigravity on your own machine, with the subscriptions you already have.
            When it cannot do something yet, it writes the plugin.
          </p>
          <div className="mt-8 max-w-xl">
            <Install />
          </div>
          <div className="mt-5 flex flex-wrap items-center gap-3">
            <Link
              href="/docs/quick-start"
              className="rounded-xl bg-blood px-5 py-2.5 font-medium text-white transition-colors hover:bg-[#b9152d]"
            >
              Quick start
            </Link>
            <a href={repoUrl} className="rounded-xl border px-5 py-2.5 font-medium transition-colors hover:bg-fd-accent">
              Source on GitHub
            </a>
          </div>
          <p className="mt-6 text-sm text-fd-muted-foreground">
            One 2.6 MB program, 6 MB of memory while it waits. Linux, macOS, and Windows with WSL 2.
          </p>
        </div>
        <img
          src="/chat.svg"
          width={760}
          height={582}
          className="h-auto w-full"
          alt="An example chat: a voice note becomes a reminder, bbot writes a plugin when asked, sends back an updated CV and warns that a service failed"
        />
      </section>

      <div className="border-y bg-fd-card">
        <Section title="Just say it" lead="In any language. There are commands too, but they are only shortcuts.">
          <dl className="divide-y border-y">
            {SAID.map(([said, done]) => (
              <div key={said} className="grid gap-1 py-4 md:grid-cols-2 md:gap-8">
                <dt className="font-medium">{said}</dt>
                <dd className="text-fd-muted-foreground">{done}</dd>
              </div>
            ))}
          </dl>
        </Section>
      </div>

      <Section
        title="It grows when you ask"
        lead="Everything beyond the chat is a plugin, so an update of bbot never touches what you added."
      >
        <ol className="grid gap-x-8 gap-y-7 sm:grid-cols-2 lg:grid-cols-4">
          {GROWS.map(([step, text], i) => (
            <li key={step} className="border-t-2 border-blood pt-4">
              <h3 className="font-semibold">
                {i + 1}. {step}
              </h3>
              <p className="mt-1.5 text-pretty text-fd-muted-foreground">{text}</p>
            </li>
          ))}
        </ol>
      </Section>

      <div className="border-y bg-fd-card">
        <Section title="Seven plugins, ready to use" lead="Send /plugins and press the ones you want. They take seconds.">
          <ul className="grid gap-x-10 sm:grid-cols-2">
            {PLUGINS.map(([icon, name, text]) => (
              <li key={name} className="border-t">
                <Link href={`/docs/plugins/${name}`} className="group flex gap-4 py-4">
                  <span aria-hidden className="text-2xl leading-7">
                    {icon}
                  </span>
                  <span>
                    <span className="font-semibold group-hover:text-fd-primary group-hover:underline">{name}</span>
                    <span className="block text-fd-muted-foreground">{text}</span>
                  </span>
                </Link>
              </li>
            ))}
            <li className="border-t">
              <Link href="/docs/write-a-plugin" className="group flex gap-4 py-4">
                <span aria-hidden className="text-2xl leading-7">
                  🩸
                </span>
                <span>
                  <span className="font-semibold group-hover:text-fd-primary group-hover:underline">yours</span>
                  <span className="block text-fd-muted-foreground">In any language, by you or by the agent</span>
                </span>
              </Link>
            </li>
          </ul>
        </Section>
      </div>

      <Section
        title="Know what you are trusting"
        lead="Its agents have full control of your user account and ask for no permission. Whoever controls your Telegram account controls the machine."
      >
        <p className="flex flex-wrap gap-x-6 gap-y-2 font-medium">
          <Link href="/docs/security" className="text-fd-primary underline underline-offset-4">
            How to keep the damage small
          </Link>
          <Link href="/docs/architecture" className="text-fd-primary underline underline-offset-4">
            How it works inside
          </Link>
        </p>
      </Section>

      <footer className="border-t">
        <p className="mx-auto max-w-6xl px-6 py-8 text-sm text-fd-muted-foreground">
          MIT license. Written in{' '}
          <a href="https://github.com/anomalyco/blood" className="underline underline-offset-4">
            Blood
          </a>
          .
        </p>
      </footer>
    </main>
  );
}
