import Link from 'next/link';

export default function NotFound() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-4 px-6 py-24 text-center">
      <img src="/bbot.svg" alt="" width={96} height={96} />
      <h1 className="text-3xl font-bold">There is no such page</h1>
      <Link href="/docs" className="text-fd-primary underline underline-offset-4">
        Go to the docs
      </Link>
    </main>
  );
}
