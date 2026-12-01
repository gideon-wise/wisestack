#!/usr/bin/env bash
# WiseStack installer (macOS, Linux). Run from the WiseStack folder: ./install.sh
set -e
cd "$(dirname "$0")"
if command -v uv >/dev/null 2>&1; then
  uv venv -q .venv && uv pip install -q -p .venv -e .
  PY=.venv/bin/python
else
  python3 -m venv .venv && .venv/bin/pip install -q -e .
  PY=.venv/bin/python
fi
"$PY" -m wise.cli doctor
echo
echo "Next: connect it to your AI app"
echo "  Claude Code:     $PY -m wise.cli setup claude-code"
echo "  Claude Desktop:  $PY -m wise.cli setup claude-desktop"
echo "  Cursor:          $PY -m wise.cli setup cursor"
