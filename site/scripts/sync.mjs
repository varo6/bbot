// Pages that already exist in the repository are not written twice: this turns the guides and the
// READMEs of the plugins into pages, and points their links to the site or to GitHub.
import { copyFileSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, posix } from 'node:path';
import { fileURLToPath } from 'node:url';

const site = join(dirname(fileURLToPath(import.meta.url)), '..');
const repo = join(site, '..');
const out = join(site, 'content/docs');
const github = 'https://github.com/varo6/bbot/blob/main';

const plugins = readdirSync(join(repo, 'plugins')).sort();

const pages = [
  { from: 'docs/plugins.md', to: 'write-a-plugin', title: 'Write a plugin', description: 'The manifest, the messages and a full example in Blood and in Python.' },
  { from: 'docs/architecture.md', to: 'architecture', title: 'How it works', description: 'The daemon, its files, the plugins and the updates, from the inside.' },
  { from: 'docs/releasing.md', to: 'releasing', title: 'Releasing', description: 'How a version of bbot is built, tried and published.' },
  { from: 'CHANGELOG.md', to: 'changelog', title: 'Changelog', description: 'What changed in each version.' },
  ...plugins.map((name) => {
    const manifest = JSON.parse(readFileSync(join(repo, 'plugins', name, 'plugin.json'), 'utf8'));
    return { from: `plugins/${name}/README.md`, to: `plugins/${name}`, title: name, description: `${manifest.description}.` };
  }),
];

const routes = new Map(pages.map((p) => [p.from, `/docs/${p.to}`]));
for (const name of plugins) routes.set(`plugins/${name}`, `/docs/plugins/${name}`);
routes.set('plugins', '/docs/plugins');

function link(from, target) {
  if (/^([a-z]+:|#|\/)/.test(target)) return target;
  const [path, hash] = target.split('#');
  const file = posix.join(posix.dirname(from), path).replace(/\/$/, '');
  return (routes.get(file) ?? `${github}/${file}`) + (hash ? `#${hash}` : '');
}

for (const page of pages) {
  const text = readFileSync(join(repo, page.from), 'utf8')
    // The page shows the title itself.
    .replace(/^# .*\n+/, '')
    .replace(/^## Next\n[\s\S]*?(?=^## )/m, '')
    .replace(/\]\(([^)\s]+)\)/g, (_, target) => `](${link(page.from, target)})`);
  const head = { title: page.title, description: page.description, source: page.from };
  const yaml = Object.entries(head).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join('\n');
  const file = join(out, `${page.to}.md`);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, `---\n${yaml}\n---\n\n${text}`);
}

// A plugin that is gone must not keep its page.
for (const file of readdirSync(join(out, 'plugins'))) {
  if (file.endsWith('.md') && !plugins.includes(file.slice(0, -3))) rmSync(join(out, 'plugins', file));
}

mkdirSync(join(site, 'public'), { recursive: true });
for (const name of ['bbot.svg', 'chat.svg', 'icon.svg']) copyFileSync(join(repo, 'docs/assets', name), join(site, 'public', name));
