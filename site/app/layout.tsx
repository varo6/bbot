import type { Metadata } from 'next';
import { Bricolage_Grotesque, Geist, Geist_Mono } from 'next/font/google';
import { appName, siteUrl, tagline } from '@/lib/shared';
import { Provider } from '@/components/provider';
import './global.css';

const body = Geist({ subsets: ['latin'], variable: '--font-body' });
const title = Bricolage_Grotesque({ subsets: ['latin'], variable: '--font-title' });
const code = Geist_Mono({ subsets: ['latin'], variable: '--font-code' });

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: { default: `${appName}: ${tagline.toLowerCase()}`, template: `%s | ${appName}` },
  description:
    'A tiny Telegram bot that drives Claude Code, Codex and Antigravity on your own machine, and writes its own plugins.',
  icons: '/icon.svg',
  openGraph: { siteName: appName, images: '/social.png' },
  twitter: { card: 'summary_large_image' },
};

export default function Layout({ children }: LayoutProps<'/'>) {
  return (
    <html
      lang="en"
      className={`${body.variable} ${title.variable} ${code.variable}`}
      suppressHydrationWarning
    >
      <body className="flex min-h-screen flex-col font-sans">
        <Provider>{children}</Provider>
      </body>
    </html>
  );
}
