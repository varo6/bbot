# Releasing bbot

bbot releases are built and published by GitHub Actions whenever a `vX.Y.Z` tag is pushed.

## Steps

1. Add a `## X.Y.Z` section to [CHANGELOG.md](../CHANGELOG.md) describing the release. The release workflow publishes this section verbatim as the GitHub Release notes.
2. Bump `VERSION` in `core/types.blood` and validate the changelog entry:
   ```sh
   ./scripts/release.sh X.Y.Z   # or: patch | minor | major
   ```
3. Run the full verification suite:
   ```sh
   blood check && blood test && blood lint
   ```
4. Commit, tag, and push using the commands printed by `scripts/release.sh`:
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
2. On each system, installs Blood `0.0.23` (SHA-256 verified) and `clang`, runs `blood check`, `blood test` and `blood lint`, builds the binary, and tries it with `scripts/e2e.py`:

   | Runner | Asset | Built for |
   |---|---|---|
   | `ubuntu-22.04` | `bbot-linux-x86_64` | glibc 2.35, x86-64-v3 |
   | `ubuntu-22.04-arm` | `bbot-linux-arm64` | glibc 2.35, any arm64 processor (`BLOOD_CPU=generic`) |
   | `macos-15` | `bbot-macos-arm64` | macOS 15, Apple silicon |
3. Only when all three are there, generates one `SHA256SUMS` for them and publishes the GitHub Release.

`python3 scripts/e2e.py BBOT` also works on your own machine. It installs that binary in a temporary folder and talks to it through a fake Bot API, with a stand-in for Claude Code. On a Mac it uses launchd, and refuses to run while a bbot of yours is running.

Releases are built without a cached Blood store. Pull requests and `main` do cache it, in the folder `ci.yml` names with `BLOOD_DB`.

## When a release turns out to be broken

`bbot rollback` puts `bbot.previous` back. If the new binary does not even start, the old one can do it alone:

```sh
~/.bbot/bin/bbot.previous rollback
```

Restart the service afterwards. An update never replaces the binary unless the new one matches its checksum and answers `version`, and `install.sh` does the same.
