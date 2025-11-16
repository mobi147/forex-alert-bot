#!/usr/bin/env bash
# Simple startup script to run the monitor with auto-restart
BASEDIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$BASEDIR"
source ./venv/bin/activate 2>/dev/null || true
echo "Starting forex-alert-system..."
while true; do
  python main.py || echo "main.py crashed with $?"
  sleep 5
done
