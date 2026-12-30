#!/usr/bin/env bash
# Maizen Studio HTML Law — Sync all .blend files into studio.html
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BLENDER_BIN="${BLENDER_BIN:-/home/mphatic/development/blender/blender}"

if ! command -v "$BLENDER_BIN" >/dev/null 2>&1; then
  BLENDER_BIN="blender"
fi

echo "[Maizen Studios] Syncing .blend files to studio.html via $BLENDER_BIN..."
"$BLENDER_BIN" --background --python "$SCRIPT_DIR/sync_studio.py"
echo "[Maizen Studios] Done! Open studio.html directly or run ./scripts/serve_studio.sh"
