#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="$SCRIPT_DIR/twitch_opener.cfg"
PYTHON_SCRIPT="$SCRIPT_DIR/twitch_opener.py"

die() {
    printf '[ERROR] %s\n' "$1" >&2
    exit 1
}

[[ -f "$CONFIG_FILE" ]] || die "Missing $CONFIG_FILE. Copy twitch_opener.cfg.template and fill it in."
[[ -f "$PYTHON_SCRIPT" ]] || die "Missing $PYTHON_SCRIPT."

# shellcheck source=twitch_opener.cfg
source "$CONFIG_FILE"

[[ "${GMAIL_APP_PASSWORD:-}" != "your-16-character-app-password" ]] || die "Replace the placeholder app password in $CONFIG_FILE."
command -v "$BROWSER_CMD" >/dev/null 2>&1 || die "Browser '$BROWSER_CMD' not found. Update BROWSER_CMD in $CONFIG_FILE."

export GMAIL_USER GMAIL_APP_PASSWORD GMAIL_LABEL MARK_AS_READ

printf '[INFO] Checking Gmail label: %s\n' "$GMAIL_LABEL"

CHANNELS_FILE="$(mktemp)"
trap 'rm -f "$CHANNELS_FILE"' EXIT

if ! python3 "$PYTHON_SCRIPT" 2>&1 1>"$CHANNELS_FILE"; then
    die "Gmail check failed."
fi

mapfile -t CHANNELS <"$CHANNELS_FILE"
if ((${#CHANNELS[@]} == 0)); then
    printf '[INFO] No channels to open.\n'
    exit 0
fi

export DISPLAY="${DISPLAY:-:0}"
export DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=/run/user/$(id -u)/bus}"

for CHANNEL in "${CHANNELS[@]}"; do
    [[ -z "$CHANNEL" ]] && continue
    URL="https://www.twitch.tv/${CHANNEL}"
    printf '[INFO] Opening %s\n' "$URL"
    "$BROWSER_CMD" "-new-window" "$URL" >/dev/null 2>&1 &
    sleep 1
done

printf '[INFO] Done.\n'
