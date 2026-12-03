#!/usr/bin/env bash
set -euo pipefail

# Resolve real directory even when invoked through a symlink (e.g. ~/.gemini/config/skills/publicity-studio)
SOURCE="${BASH_SOURCE[0]}"
while [ -L "$SOURCE" ]; do
  DIR="$(cd -P "$(dirname "$SOURCE")" && pwd)"
  SOURCE="$(readlink "$SOURCE")"
  [[ "$SOURCE" != /* ]] && SOURCE="$DIR/$SOURCE"
done
SCRIPT_DIR="$(cd -P "$(dirname "$SOURCE")" && pwd)"
ROOT_DIR="$(cd -P "$SCRIPT_DIR/.." && pwd)"

if command -v publicity-studio >/dev/null 2>&1; then
  exec publicity-studio "$@"
else
  export PYTHONPATH="${ROOT_DIR}${PYTHONPATH:+:$PYTHONPATH}"
  exec python3 -m publicity_studio "$@"
fi
