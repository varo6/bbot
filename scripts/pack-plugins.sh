#!/bin/sh
# Tests and builds every plugin for this machine, and packs each as a release carries it:
#   scripts/pack-plugins.sh HOST OUT      # HOST as in bbot-HOST, such as linux-x86_64
set -eu

pack() {
  name=$(basename "$1")
  files=$(mktemp -d)
  trap 'rm -rf "$files"' EXIT
  cd "$1"
  blood pkg fetch
  # As it is built below. CI tests the plain build, and exhaustive models need the speed on a slow runner.
  blood test --release
  blood build --release --opt z -o "$files/$name"
  cp plugin.json README.md "$files"
  # Without the first setting, macOS adds files of its own.
  COPYFILE_DISABLE=1 tar -czf "$3/plugin-$name-$2.tar.gz" -C "$files" plugin.json README.md "$name"
}

if [ $# -eq 3 ]; then
  pack "$@"
  exit
fi

[ $# -eq 2 ] || { echo "usage: $0 HOST OUT" >&2; exit 2; }
mkdir -p "$2"
out=$(cd "$2" && pwd)
# Three at a time: one alone does not keep the cores busy, and a runner has three or four.
printf '%s\0' plugins/*/ | xargs -0 -P 3 -I '{}' sh -c '
  if log=$(sh "$0" "$1" "$2" "$3" 2>&1); then echo "ok: $1"; else printf "%s\n" "failed: $1" "$log" >&2; exit 1; fi
' "$0" '{}' "$1" "$out"
