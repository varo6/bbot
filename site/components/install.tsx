'use client';
import { useState } from 'react';

const COMMAND = 'curl -fsSL https://raw.githubusercontent.com/varo6/bbot/main/install.sh | sh';

export function Install() {
  const [copied, setCopied] = useState(false);

  async function copy() {
    await navigator.clipboard.writeText(COMMAND);
    setCopied(true);
    setTimeout(() => setCopied(false), 1600);
  }

  return (
    <div className="flex items-center gap-2 rounded-xl border bg-fd-card p-1.5 ps-4">
      <code className="min-w-0 flex-1 overflow-x-auto whitespace-nowrap py-2 font-mono text-sm">{COMMAND}</code>
      <button
        type="button"
        onClick={copy}
        className="shrink-0 rounded-lg bg-fd-secondary px-3 py-2 text-sm font-medium transition-colors hover:bg-fd-accent"
      >
        <span aria-live="polite">{copied ? 'Copied' : 'Copy'}</span>
      </button>
    </div>
  );
}
