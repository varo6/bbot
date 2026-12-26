#!/bin/sh
# POSIX installer for bbot on Linux and macOS (no root required).
# Downloads the latest GitHub release, verifies SHA256SUMS, installs to
# ~/.bbot/bin/bbot, links ~/.local/bin/bbot, and writes the systemd user unit
# or the launchd user agent.
set -eu

say() { printf '%s\n' "$*"; }
err() { printf 'bbot-install: %s\n' "$*" >&2; }
die() { err "$*"; exit 1; }

if [ "$(id -u)" -eq 0 ]; then
  die "do not run as root; install bbot as your own user"
fi

[ -n "${HOME:-}" ] || die "HOME is not set"

platform=$(uname -sm) || die "failed to detect platform"
case "$platform" in
  "Linux x86_64") ASSET_NAME="bbot-linux-x86_64" ;;
  "Linux aarch64") ASSET_NAME="bbot-linux-arm64" ;;
  "Darwin arm64") ASSET_NAME="bbot-macos-arm64" ;;
  *) die "unsupported platform '$platform' (bbot runs on Linux x86_64 and aarch64, and on macOS arm64)" ;;
esac

command -v curl >/dev/null 2>&1 || die "curl is required"
if command -v sha256sum >/dev/null 2>&1; then
  sha_tool="sha256sum"
elif command -v shasum >/dev/null 2>&1; then
  sha_tool="shasum"
else
  die "sha256sum or shasum is required"
fi

BBOT_REPO=${BBOT_REPO:-varo6/bbot}
BBOT_API_URL=${BBOT_API_URL:-"https://api.github.com/repos/${BBOT_REPO}/releases/latest"}
BBOT_HOME=${BBOT_HOME:-"$HOME/.bbot"}
LOCAL_BIN="$HOME/.local/bin"
case "$platform" in
  Darwin*) SERVICE_FILE="$HOME/Library/LaunchAgents/bbot.plist" ;;
  *) SERVICE_FILE="$HOME/.config/systemd/user/bbot.service" ;;
esac
SUMS_NAME="SHA256SUMS"

stage_bin="$BBOT_HOME/bin/bbot.new.$$"
stage_link="$LOCAL_BIN/bbot.new.$$"
stage_unit="$SERVICE_FILE.new.$$"

tmp=$(mktemp -d "${TMPDIR:-/tmp}/bbot-install.XXXXXX") || die "failed to create temp directory"
cleanup() {
  rc=$?
  rm -rf "$tmp" || :
  rm -f "$stage_bin" "$stage_link" "$stage_unit" || :
  exit "$rc"
}
trap cleanup EXIT INT TERM

# Extract a JSON string value by key; handles both pretty-printed and minified GitHub API JSON.
extract_tag() {
  awk '
    {
      line = $0
      while (match(line, /"tag_name"[[:space:]]*:[[:space:]]*"[^"]*"/)) {
        s = substr(line, RSTART, RLENGTH)
        sub(/^"tag_name"[[:space:]]*:[[:space:]]*"/, "", s)
        sub(/"$/, "", s)
        print s
        exit 0
      }
    }
  ' "$1"
}

extract_asset_url() {
  awk -v want="$2" '
    {
      line = $0
      while (match(line, /"browser_download_url"[[:space:]]*:[[:space:]]*"[^"]*"/)) {
        s = substr(line, RSTART, RLENGTH)
        sub(/^"browser_download_url"[[:space:]]*:[[:space:]]*"/, "", s)
        sub(/"$/, "", s)
        suffix = "/" want
        if (length(s) >= length(suffix) && substr(s, length(s) - length(suffix) + 1) == suffix) {
          print s
          exit 0
        }
        line = substr(line, RSTART + RLENGTH)
      }
    }
  ' "$1"
}

sha256_file() {
  if [ "$sha_tool" = "sha256sum" ]; then
    sha256sum "$1" | awk '{print tolower($1)}'
  else
    shasum -a 256 "$1" | awk '{print tolower($1)}'
  fi
}

lookup_checksum() {
  awk -v want="$2" '
    BEGIN { found = 0; val = "" }
    {
      sub(/\r$/, "", $0)
      if ($0 ~ /^[[:space:]]*$/) next
      # Counted by hand: the awk of Debian 12 and Ubuntu 22.04 does not know {64}.
      if (index($0, $1) != 1 || length($1) != 64 || $1 ~ /[^0-9A-Fa-f]/ || NF < 2) {
        exit 2
      }
      digest = tolower(substr($0, 1, 64))
      rest = substr($0, 65)
      if (substr(rest, 1, 2) == "  " || substr(rest, 1, 2) == " *") {
        name = substr(rest, 3)
      } else {
        sub(/^[[:space:]]+/, "", rest)
        name = rest
      }
      if (name == want) {
        if (found && val != digest) exit 3
        found = 1
        val = digest
      }
    }
    END {
      if (!found) exit 4
      print val
    }
  ' "$1"
}

say "Checking latest bbot release..."
curl -fsSL \
  --connect-timeout 15 \
  --max-time 60 \
  -H "Accept: application/vnd.github+json" \
  -H "User-Agent: bbot-install" \
  "$BBOT_API_URL" \
  -o "$tmp/latest.json" || die "failed to fetch latest release metadata from $BBOT_API_URL"

tag=$(extract_tag "$tmp/latest.json")
[ -n "$tag" ] || die "could not find tag_name in release metadata"

bin_url=$(extract_asset_url "$tmp/latest.json" "$ASSET_NAME")
[ -n "$bin_url" ] || die "release $tag does not contain $ASSET_NAME"

sums_url=$(extract_asset_url "$tmp/latest.json" "$SUMS_NAME")
[ -n "$sums_url" ] || die "release $tag does not contain $SUMS_NAME"

say "Downloading $ASSET_NAME ($tag) and $SUMS_NAME..."
curl -fsSL \
  --connect-timeout 15 \
  --max-time 60 \
  -H "User-Agent: bbot-install" \
  "$sums_url" \
  -o "$tmp/$SUMS_NAME" || die "failed to download $SUMS_NAME"

curl -fsSL \
  --connect-timeout 15 \
  --max-time 300 \
  -H "User-Agent: bbot-install" \
  "$bin_url" \
  -o "$tmp/$ASSET_NAME" || die "failed to download $ASSET_NAME"

expected_sha=$(lookup_checksum "$tmp/$SUMS_NAME" "$ASSET_NAME") || die "invalid or missing checksum for $ASSET_NAME in $SUMS_NAME"
actual_sha=$(sha256_file "$tmp/$ASSET_NAME")
if [ "$actual_sha" != "$expected_sha" ]; then
  die "SHA-256 mismatch for $ASSET_NAME (expected $expected_sha, got $actual_sha)"
fi
say "Verified SHA-256: $actual_sha"

mkdir -p "$BBOT_HOME/bin" "$LOCAL_BIN" "${SERVICE_FILE%/*}"
# Conversations and settings are the owner's alone.
chmod 700 "$BBOT_HOME"

if [ -d "$LOCAL_BIN/bbot" ] && [ ! -L "$LOCAL_BIN/bbot" ]; then
  die "$LOCAL_BIN/bbot is a directory; refusing to overwrite"
fi

# Atomic install into $BBOT_HOME/bin/bbot.
rm -f "$stage_bin"
cp "$tmp/$ASSET_NAME" "$stage_bin"
chmod 0755 "$stage_bin"
reported=$("$stage_bin" version) || die "the downloaded binary does not run on this machine"
[ "$reported" = "bbot ${tag#v}" ] || die "the downloaded binary is '$reported', not $tag"
# Keep the binary that is being replaced, for 'bbot rollback', unless it is the same one.
if [ -f "$BBOT_HOME/bin/bbot" ] && ! cmp -s "$stage_bin" "$BBOT_HOME/bin/bbot"; then
  ln -f "$BBOT_HOME/bin/bbot" "$BBOT_HOME/bin/bbot.previous"
fi
mv -f "$stage_bin" "$BBOT_HOME/bin/bbot"

# Atomic symlink from ~/.local/bin/bbot.
rm -f "$stage_link"
ln -s "$BBOT_HOME/bin/bbot" "$stage_link"
mv -f "$stage_link" "$LOCAL_BIN/bbot"

# The service is written but not started yet: setup writes the config first. It does not read the
# shell's startup files, so it gets the PATH of this moment: agents may live wherever npm, nvm and
# others put them.
write_systemd_unit() {
  if [ "$BBOT_HOME" = "$HOME/.bbot" ]; then
    unit_home="%h/.bbot"
  else
    unit_home="$BBOT_HOME"
  fi

  unit_path=$(printf '%s' "${PATH:-}" | sed 's/[\\"]/\\&/g; s/%/%%/g')

  cat > "$stage_unit" <<EOF
[Unit]
Description=bbot Telegram coding agent daemon
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
ExecStart=${unit_home}/bin/bbot run
Restart=always
RestartSec=3
Environment=BBOT_HOME=${unit_home}
Environment="PATH=%h/.local/bin:%h/.bun/bin:%h/.opencode/bin:%h/.blood/bin:/usr/local/bin:/usr/bin:/bin:${unit_path}"

[Install]
WantedBy=default.target
EOF
}

xml_text() { printf '%s' "$1" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g'; }

write_launch_agent() {
  agent_home=$(xml_text "$BBOT_HOME")
  agent_path=$(xml_text "$HOME/.local/bin:$HOME/.bun/bin:$HOME/.opencode/bin:$HOME/.blood/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}")
  # launchd only appends to the log, and bbot keeps it short. It is made here to be private.
  (umask 077 && : >> "$BBOT_HOME/bbot.log")

  cat > "$stage_unit" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>bbot</string>
  <key>ProgramArguments</key>
  <array>
    <string>${agent_home}/bin/bbot</string>
    <string>run</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>BBOT_HOME</key>
    <string>${agent_home}</string>
    <key>PATH</key>
    <string>${agent_path}</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>ThrottleInterval</key>
  <integer>3</integer>
  <key>StandardErrorPath</key>
  <string>${agent_home}/bbot.log</string>
</dict>
</plist>
EOF
  plutil -lint -s "$stage_unit" || die "could not write the launchd agent"
}

case "$platform" in
  Darwin*) write_launch_agent ;;
  *) write_systemd_unit ;;
esac
mv -f "$stage_unit" "$SERVICE_FILE"

say ""
say "Installed bbot $tag"
say "  binary:  $BBOT_HOME/bin/bbot"
say "  symlink: $LOCAL_BIN/bbot"
say "  service: $SERVICE_FILE"
say ""
say "Next steps:"
n=1
step() { say "  $n. $*"; n=$((n + 1)); }
case ":${PATH:-}:" in
  *":$LOCAL_BIN:"*) ;;
  *)
    step "Add $LOCAL_BIN to your PATH:"
    say "     export PATH=\"\$HOME/.local/bin:\$PATH\""
    ;;
esac
step "Pair your Telegram account:  bbot setup"
step "Check that all is well:      bbot doctor"
case "$platform" in
  Darwin*)
    if launchctl print "gui/$(id -u)/bbot" >/dev/null 2>&1; then
      step "It is running. Start this version of it:"
      say "     launchctl bootout gui/\$(id -u)/bbot"
    else
      step "Start it, now and each time you log in:"
    fi
    say "     launchctl bootstrap gui/\$(id -u) ~/Library/LaunchAgents/bbot.plist"
    ;;
  *)
    step "Start it, also after a restart and when you log out:"
    say "     systemctl --user daemon-reload"
    say "     systemctl --user enable --now bbot"
    say "     loginctl enable-linger \"\$USER\""
    ;;
esac
