'use client';
import { useState } from 'react';

const COMMAND = 'curl -fsSL https://bbot.ptylabs.dev/install.sh | sh';

export function Install() {
  const [copied, setCopied] = useState(false);

  async function copy() {
    await navigator.clipboard.writeText(COMMAND);
    setCopied(true);
    setTimeout(() => setCopied(false), 1600);
  }

  return (
    <div className="flex w-fit max-w-full items-stretch bg-[#fff5ec] text-[#0a0a0a]">
      <code className="min-w-0 break-words px-3 py-3 font-mono text-[0.73rem] sm:px-4 sm:text-[0.9rem]">{COMMAND}</code>
      <button
        type="button"
        onClick={copy}
        className="w-16 shrink-0 sm:w-20 bg-blood text-sm font-semibold text-white hover:bg-[#b5162d] active:bg-[#9c1226]"
      >
        <span aria-live="polite">{copied ? 'Copied' : 'Copy'}</span>
      </button>
    </div>
  );
}
