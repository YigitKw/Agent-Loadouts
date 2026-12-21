#!/usr/bin/env bash
set -euo pipefail

if command -v agent-loadouts >/dev/null 2>&1; then
  exec agent-loadouts "$@"
elif command -v switch-ui >/dev/null 2>&1; then
  exec switch-ui "$@"
else
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  PYTHONPATH="$SCRIPT_DIR" exec python3 -m switch_ui "$@"
fi
