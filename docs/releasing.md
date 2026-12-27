# Releasing bbot

bbot releases are built and published by GitHub Actions whenever a `vX.Y.Z` tag is pushed.

## Steps

1. Add a `## X.Y.Z` section to [CHANGELOG.md](../CHANGELOG.md) describing the release: what is new in bbot first, and what is new in the plugins under `### Plugins`. The release workflow publishes this section verbatim as the GitHub Release notes.
2. If a plugin changed since the last release, raise `version` in its `plugin.json` and the same line in `core/ready.blood`, which a test compares. bbot only offers later versions, so without this nobody gets the change.
3. Bump `VERSION` in `core/types.blood` and validate the changelog entry:
   ```sh
   ./scripts/release.sh X.Y.Z   # or: patch | minor | major
   ```
4. Run the full verification suite:
   ```sh
   blood check && blood test && blood lint
   ```
5. Commit, tag, and push using the commands printed by `scripts/release.sh`:
   ```sh
   git add core/types.blood CHANGELOG.md
   git commit -m "chore(release): vX.Y.Z"
   git tag -a "vX.Y.Z" -m "Release vX.Y.Z"
   git push origin main "vX.Y.Z"
   ```

The tag must contain `sdk/`: the starters written by that version of bbot refer to it. Never move or delete a published tag.

## What CI does on a `v*` tag

`.github/workflows/release.yml`:

1. Verifies the tag matches `VERSION` in `core/types.blood` and extracts the `## X.Y.Z` section from `CHANGELOG.md`.
2. On each system, in two jobs side by side, installs Blood `0.0.23` (SHA-256 verified) and `clang`. One runs `blood check`, `blood test` and `blood lint` and builds the binary, and the program in `e2e/` that tries it. The other tests, builds and packs the plugins into one archive with `scripts/pack-plugins.sh`:

   | Runner | Assets | Built for |
   |---|---|---|
   | `ubuntu-22.04` | `bbot-linux-x86_64`, `plugins-linux-x86_64.tar.gz` | glibc 2.35, x86-64-v3 |
   | `ubuntu-22.04-arm` | `bbot-linux-arm64`, `plugins-linux-arm64.tar.gz` | glibc 2.35, any arm64 processor (`BLOOD_CPU=generic`) |
   | `macos-15` | `bbot-macos-arm64`, `plugins-macos-arm64.tar.gz` | macOS 15, Apple silicon |
3. On each system, installs those files with that program: bbot, one plugin with its button in the chat and the others by name.
4. Only when all of that worked, generates one `SHA256SUMS` for all the files and publishes the GitHub Release.

A new plugin in `plugins/` needs a line in `core/ready.blood`, and nothing in the workflow.

That program also works on your own machine, from the root of the repository:

```sh
blood build app.main --release -o /tmp/bbot
blood build e2e.main --release -o /tmp/e2e
/tmp/e2e /tmp/bbot
```

It works with a stand-in for the plugins, but for crew and factory, which it builds, unless you add the folder that `scripts/pack-plugins.sh HOST OUT` made. It installs that binary in a temporary folder and talks to it through a fake Bot API, with a stand-in for Claude Code. On a Mac it uses launchd, and refuses to run while a bbot of yours is running.

Releases are built without a cached Blood store. Pull requests and `main` do cache it, in the folder `ci.yml` names with `BLOOD_DB`.

## When a release turns out to be broken

`bbot rollback` puts `bbot.previous` back. If the new binary does not even start, the old one can do it alone:

```sh
~/.bbot/bin/bbot.previous rollback
```

Restart the service afterwards. An update never replaces the binary unless the new one matches its checksum and answers `version`, and `install.sh` does the same.
