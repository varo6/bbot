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

## What CI does on a `v*` tag

`.github/workflows/release.yml` runs on `ubuntu-22.04` (for broad glibc compatibility; Blood targets x86-64-v3 by default):

1. Verifies the tag matches `VERSION` in `core/types.blood` and extracts the `## X.Y.Z` section from `CHANGELOG.md`.
2. Installs Blood `0.0.23` (SHA-256 verified) and `clang`, then runs `blood check`, `blood test`, and `blood lint`.
3. Builds `bbot-linux-x86_64`, smoke-tests it, generates `SHA256SUMS`, and publishes the GitHub Release with both assets attached.
