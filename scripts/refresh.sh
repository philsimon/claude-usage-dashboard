#!/usr/bin/env zsh
# Rebuilds usage.json from Claude Code transcripts.
# The Mac app reads $OUT_DIR/usage.json. Schedule this script with launchd or cron.
# CLAUDE_USAGE_OUT_DIR overrides the output folder.

set -uo pipefail

SCRIPT_DIR="${0:A:h}"
OUT_DIR="${CLAUDE_USAGE_OUT_DIR:-$HOME/.claude/cache/claude-usage}"
PY="${PYTHON:-python3}"

mkdir -p "$OUT_DIR"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if ! "$PY" "$SCRIPT_DIR/build.py" "$TMP/rows.json" "$TMP/usage.json" > "$TMP/out.txt" 2>&1; then
  cat "$TMP/out.txt" >&2
  exit 1
fi

# An empty or invalid file would give an empty dashboard.
if ! "$PY" -c "import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if isinstance(d,list) and len(d)>0 else 1)" "$TMP/usage.json"; then
  echo "usage.json is empty or invalid" >&2
  exit 1
fi

mv "$TMP/rows.json" "$OUT_DIR/rows.json" && mv "$TMP/usage.json" "$OUT_DIR/usage.json"
head -1 "$TMP/out.txt" 2>/dev/null || true
