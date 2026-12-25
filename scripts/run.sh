#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker is required" >&2
  exit 1
fi

if docker compose version >/dev/null 2>&1; then
  COMPOSE=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE=(docker-compose)
else
  echo "docker compose is required" >&2
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  if sudo docker info >/dev/null 2>&1; then
    COMPOSE=(sudo docker compose)
  else
    echo "docker daemon is not reachable" >&2
    exit 1
  fi
fi

"${COMPOSE[@]}" up -d

echo "Waiting for Watchman lists..."
for _ in $(seq 1 90); do
  if curl -sf --max-time 3 "http://127.0.0.1:8084/v2/listinfo" 2>/dev/null | python3 -c '
import json, sys
try:
    info = json.load(sys.stdin)
except Exception:
    sys.exit(1)
needed = {"us_ofac", "eu_csl", "uk_csl", "un_csl"}
lists = info.get("lists") or {}
sys.exit(0 if needed <= set(lists) and all(lists[name] > 0 for name in needed) else 1)
'; then
    python3 "$ROOT/scripts/screen.py"
    exit 0
  fi
  sleep 2
done

echo "Watchman did not load the four sanctions lists in time" >&2
"${COMPOSE[@]}" logs --tail=50 || true
exit 1
