#!/bin/bash
# Copy this workflow source into Alfred's workflows folder, then restart Alfred.
# The source directory is canonical; the installed copy is a build artifact.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.sync/Alfred/Alfred.alfredpreferences/workflows/org.rightnowmedia.alfred.giphysearch"

mkdir -p "$DEST"
rsync -a --delete \
  --exclude '.git' \
  --exclude 'tests' \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  --exclude 'install.sh' \
  --exclude 'prefs.plist' \
  "$SRC/" "$DEST/"

echo "Installed to: $DEST"

# Restart Alfred so it reloads the workflows folder and picks up changes.
echo "Restarting Alfred…"
osascript -e 'tell application id "com.runningwithcrayons.Alfred" to quit' 2>/dev/null \
  || killall Alfred 2>/dev/null || true
sleep 1
open -b com.runningwithcrayons.Alfred

echo "Done. Set your GIPHY API key in: Alfred → Workflows → GIPHY Search → Configure Workflow."
