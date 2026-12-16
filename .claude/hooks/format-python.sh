#!/usr/bin/env bash
# PostToolUse (Edit|Write): formata e lint no arquivo Python recém-editado.
# Falha de lint volta ao Claude (exit 2) para ele corrigir na hora.
set -uo pipefail

path=$(jq -r '.tool_input.file_path // empty')
case "$path" in
  */backend/*.py) ;;
  *) exit 0 ;;
esac

cd "${CLAUDE_PROJECT_DIR:-.}/backend" || exit 0
[ -x .venv/bin/ruff ] || exit 0

.venv/bin/ruff format --quiet "$path"
if ! out=$(.venv/bin/ruff check --fix --quiet "$path" 2>&1); then
  echo "$out" >&2
  exit 2
fi
