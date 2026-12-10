#!/usr/bin/env sh
# Start Fairshare. Optional: PORT (use exactly this port), FAIRSHARE_DATA (data file path).
# Without PORT the program tries 8000 to 8009 and prints the address it uses.
set -e
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "Python 3.12 or newer is required but was not found." >&2
  exit 1
fi

DATA="${FAIRSHARE_DATA:-$(pwd)/fairshare_data.json}"

if [ -n "${PORT:-}" ]; then
  exec "$PY" -m fairshare --port "$PORT" --data "$DATA" "$@"
else
  exec "$PY" -m fairshare --data "$DATA" "$@"
fi
