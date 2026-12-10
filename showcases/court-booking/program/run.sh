#!/usr/bin/env sh
# Starts the court booking server. Extra arguments are passed on, e.g. ./run.sh --port 8080
cd "$(dirname "$0")" || exit 1

if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "Python 3.12 or newer is required but was not found." >&2
  exit 1
fi

exec "$PY" -m courtbooking "$@"
