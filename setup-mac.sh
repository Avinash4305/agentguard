#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
for d in ml-service scanner-service; do
  echo "=== Setting up $d ==="
  (cd "$ROOT/$d" && python3.11 -m venv venv && source venv/bin/activate \
     && pip install --upgrade pip && pip install -r requirements.txt)
done
echo "Done."
