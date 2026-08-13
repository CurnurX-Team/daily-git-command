#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="$PROJECT_ROOT/.venv/bin/python"
LOG_DIR="$PROJECT_ROOT/logs"

if [[ ! -x "$PYTHON" ]]; then
  echo "venv Python을 찾을 수 없습니다: $PYTHON" >&2
  exit 1
fi

mkdir -p "$LOG_DIR"
exec >> "$LOG_DIR/run_daily.log" 2>&1

printf '\n[%s] daily Git lesson started\n' "$(date -Is)"
cd "$PROJECT_ROOT"
"$PYTHON" "$PROJECT_ROOT/main.py"
printf '[%s] daily Git lesson finished\n' "$(date -Is)"
