#!/usr/bin/env bash
# Build a macOS disk image from the PyInstaller .app bundle.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="$ROOT/dist/WindowTime.app"
VERSION="$(awk -F'"' '/^__version__/{print $2; exit}' "$ROOT/src/windowtime/__init__.py")"

if [[ -z "$VERSION" ]]; then
    echo "Cannot determine the package version." >&2
    exit 1
fi
if [[ ! -d "$APP" ]]; then
    echo "WindowTime.app not found at '$APP'. Build it with PyInstaller first." >&2
    exit 1
fi

STAGE="$ROOT/dist/dmg"
DMG="$ROOT/dist/WindowTime-${VERSION}-macos.dmg"

rm -rf "$STAGE"
mkdir -p "$STAGE"
ditto "$APP" "$STAGE/WindowTime.app"
ln -s /Applications "$STAGE/Applications"
hdiutil create -volname "WindowTime" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
rm -rf "$STAGE"

echo "$DMG"
