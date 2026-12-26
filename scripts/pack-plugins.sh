#!/bin/sh
# Tests and builds every plugin for this machine, and packs them all as a release carries them:
#   scripts/pack-plugins.sh HOST OUT      # HOST as in bbot-HOST, such as linux-x86_64
set -eu

pack() {
  name=$(basename "$1")
  files=$2/$name
  mkdir "$files"
  cd "$1"
  blood pkg fetch
  # As it is built below. CI tests the plain build, and exhaustive models need the speed on a slow runner.
  blood test --release
  blood build --release --opt z -o "$files/$name"
  cp plugin.json README.md "$files"
  if [ -f channel.webp ]; then cp channel.webp "$files"; fi
}

if [ "${1-}" = --one ]; then
  shift
  pack "$@"
  exit
fi

[ $# -eq 2 ] || { echo "usage: $0 HOST OUT" >&2; exit 2; }
mkdir -p "$2"
staging=$(mktemp -d)
trap 'rm -rf "$staging"' EXIT
out=$(cd "$2" && pwd)
# Three at a time: one alone does not keep the cores busy, and a runner has three or four.
printf '%s\0' plugins/*/ | xargs -0 -P 3 -I '{}' sh -c '
  if log=$(sh "$0" --one "$1" "$2" 2>&1); then echo "ok: $1"; else printf "%s\n" "failed: $1" "$log" >&2; exit 1; fi
' "$0" '{}' "$staging"
# Only files: bbot takes no folders. Without the first setting, macOS adds files of its own.
(cd "$staging" && COPYFILE_DISABLE=1 tar -czf "$out/plugins-$1.tar.gz" */*)
