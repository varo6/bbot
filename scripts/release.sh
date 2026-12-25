#!/bin/sh
# Bump core/types.blood VERSION, verify CHANGELOG.md, and print the git tag command.
set -eu

err() { printf 'release: %s\n' "$*" >&2; }
die() { err "$*"; exit 1; }

usage() {
  printf 'usage: %s <X.Y.Z | patch | minor | major>\n' "$0" >&2
  exit 2
}

[ $# -eq 1 ] || usage
arg=$1

TYPES_FILE="core/types.blood"
CHANGELOG_FILE="CHANGELOG.md"

[ -f "$TYPES_FILE" ] || die "run from the repository root ($TYPES_FILE not found)"
[ -f "$CHANGELOG_FILE" ] || die "$CHANGELOG_FILE not found"

is_semver() {
  case "$1" in
    *[!0-9.]*|""|.*|*.|*..*) return 1 ;;
  esac
  old_ifs=$IFS
  IFS=.
  # shellcheck disable=SC2086
  set -- $1
  IFS=$old_ifs
  [ $# -eq 3 ] || return 1
  for seg in "$1" "$2" "$3"; do
    case "$seg" in
      ""|0[0-9]*) return 1 ;;
    esac
  done
  return 0
}

current=$(awk '
  /^pub const VERSION: str = "/ {
    s = $0
    sub(/^pub const VERSION: str = "/, "", s)
    sub(/"$/, "", s)
    print s
    exit 0
  }
' "$TYPES_FILE")

is_semver "$current" || die "could not parse current VERSION from $TYPES_FILE (got '$current')"

case "$arg" in
  patch|minor|major)
    old_ifs=$IFS
    IFS=.
    # shellcheck disable=SC2086
    set -- $current
    IFS=$old_ifs
    maj=$1
    min=$2
    pat=$3
    case "$arg" in
      patch) next="${maj}.${min}.$((pat + 1))" ;;
      minor) next="${maj}.$((min + 1)).0" ;;
      major) next="$((maj + 1)).0.0" ;;
    esac
    ;;
  *)
    is_semver "$arg" || die "invalid version '$arg' (expected X.Y.Z, patch, minor, or major)"
    next=$arg
    ;;
esac

# Verify CHANGELOG.md contains a non-empty section for the target version.
notes=$(awk -v ver="$next" '
  BEGIN { in_sec = 0; lines = 0 }
  /^## / {
    heading = $0
    sub(/^##[[:space:]]+/, "", heading)
    sub(/^\[/, "", heading)
    sub(/\].*$/, "", heading)
    sub(/[[:space:]].*$/, "", heading)
    if (heading == ver) {
      in_sec = 1
      next
    }
    if (in_sec) exit 0
  }
  in_sec && $0 !~ /^[[:space:]]*$/ { lines++ }
  END {
    if (!in_sec) exit 2
    if (lines == 0) exit 3
    print lines
  }
' "$CHANGELOG_FILE") || {
  rc=$?
  if [ "$rc" -eq 2 ]; then
    die "$CHANGELOG_FILE has no '## $next' section"
  elif [ "$rc" -eq 3 ]; then
    die "'## $next' section in $CHANGELOG_FILE is empty"
  else
    die "failed to inspect $CHANGELOG_FILE"
  fi
}

if [ "$next" = "$current" ]; then
  printf 'VERSION is already %s (found %s changelog lines).\n' "$next" "$notes"
else
  tmp="${TYPES_FILE}.new.$$"
  awk -v next_ver="$next" '
    /^pub const VERSION: str = "/ && !done {
      printf "pub const VERSION: str = \"%s\"\n", next_ver
      done = 1
      next
    }
    { print }
    END { if (!done) exit 1 }
  ' "$TYPES_FILE" > "$tmp" || {
    rm -f "$tmp"
    die "failed to update VERSION in $TYPES_FILE"
  }
  mv -f "$tmp" "$TYPES_FILE"
  printf 'Bumped VERSION: %s -> %s (%s changelog lines verified).\n' "$current" "$next" "$notes"
fi

printf '\nRun checks, then commit and tag:\n'
printf '  blood check && blood test && blood lint\n'
printf '  git add %s %s\n' "$TYPES_FILE" "$CHANGELOG_FILE"
printf '  git commit -m "chore(release): v%s"\n' "$next"
printf '  git tag -a "v%s" -m "Release v%s"\n' "$next" "$next"
printf '  git push origin main "v%s"\n' "$next"
