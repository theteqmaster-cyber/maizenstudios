#!/usr/bin/env bash
# Serve Maizen Studios 3D Inspector locally (useful for huge >6MB GLBs or live reload)
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PORT="${1:-8090}"

echo "[Maizen Studios] Serving 3D Studio Inspector at: http://127.0.0.1:${PORT}/studio.html"
echo "Press Ctrl+C to stop."
cd "$PROJECT_ROOT"
python3 -m http.server "$PORT" --bind 127.0.0.1
