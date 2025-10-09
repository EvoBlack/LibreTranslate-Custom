#!/bin/sh
set -e

echo "--- Environment Variables ---"
printenv
echo "--- Starting App ---"

# Default PORT if not provided by the environment
: "${PORT:=5000}"

exec ./venv/bin/python main.py --host 0.0.0.0 --port "$PORT" --load-only en,hi,mr --threads 4
