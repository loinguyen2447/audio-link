#!/bin/bash
set -euo pipefail

if [[ $(uname -s) != Darwin ]]; then
    printf 'Run this installer on the Mac that will send audio.\n' >&2
    exit 1
fi
version=$(/usr/bin/sw_vers -productVersion)
if (( ${version%%.*} < 14 )); then
    printf 'Audio Link requires macOS 14 or later.\n' >&2
    exit 1
fi

export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
root=$(cd "$(dirname "$0")/.." && pwd -P)
if ! command -v python3.12 >/dev/null || ! command -v brew >/dev/null; then
    printf 'Install Homebrew and run: brew install python@3.12 portaudio\n' >&2
    exit 1
fi
portaudio=$(brew --prefix portaudio)
if [[ ! -f "$portaudio/include/portaudio.h" ]]; then
    printf 'Install the PortAudio headers with: brew install portaudio\n' >&2
    exit 1
fi

python3.12 -m venv "$root/.venv"
CPPFLAGS="-I$portaudio/include ${CPPFLAGS:-}" LDFLAGS="-L$portaudio/lib ${LDFLAGS:-}" \
    "$root/.venv/bin/python" -m pip install -r "$root/requirements.txt"

app="$HOME/Applications/Audio Link.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
install -m 755 "$root/scripts/launch-macos.sh" "$app/Contents/MacOS/AudioLink"
install -m 644 "$root/scripts/macos-Info.plist" "$app/Contents/Info.plist"
install -m 644 "$root/assets/icons/audio-link.icns" "$app/Contents/Resources/audio-link.icns"
printf '%s\n' "$root" > "$app/Contents/Resources/project-root"
/usr/bin/plutil -lint "$app/Contents/Info.plist"
printf 'Open in Finder: %s\n' "$app"
