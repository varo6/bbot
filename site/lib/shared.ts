import { createGetUrl } from 'fumadocs-core/source';

export const appName = 'bbot';
export const siteUrl = 'https://bbot.ptylabs.dev';
export const tagline = 'Your server, in a Telegram chat';
export const repoUrl = 'https://github.com/varo6/bbot';
export const docsRoute = '/docs';
export const docsImageRoute = '/og/docs';

const getImageUrl = createGetUrl(docsImageRoute);

export function getPageImageUrl(page: { slugs: string[]; locale?: string }) {
  const segments = [...page.slugs, 'image.png'];

  return { segments, url: getImageUrl(segments, page.locale) };
}
