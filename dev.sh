#!/usr/bin/env bash
# Rebuild the site and serve it locally.
#   ./dev.sh          serve on port 3000
#   ./dev.sh 8080     serve on a custom port
set -e

ROOT="$(dirname "$(readlink -f "$0")")"
PORT="${1:-3000}"
cd "$ROOT"

PID=$(lsof -ti tcp:"$PORT" 2>/dev/null || true)
if [ -n "$PID" ]; then
  echo "Stopping existing server on port $PORT (pid $PID)..."
  kill "$PID"
  sleep 0.5
fi

echo "Building..."
uv run build/build.py

echo "Serving dist/ at http://localhost:$PORT"
cd dist
python3 -m http.server "$PORT"
