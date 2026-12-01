#!/bin/bash
set -euo pipefail

resources="$(dirname "$0")/../Resources"
IFS= read -r root < "$resources/project-root"
if [[ ! -x "$root/.venv/bin/python" ]]; then
    /usr/bin/osascript -e 'display alert "Audio Link setup needed" message "Run scripts/setup-macos.sh again from the Audio Link folder."'
    exit 1
fi

export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
export AUDIO_LINK_DATA_DIR="${AUDIO_LINK_DATA_DIR:-$HOME/Library/Application Support/Audio Link}"
mkdir -p "$AUDIO_LINK_DATA_DIR"
cd "$root"
exec "$root/.venv/bin/python" "$root/app/floating_control.py" >> "$AUDIO_LINK_DATA_DIR/controller.log" 2>&1
