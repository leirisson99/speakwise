#!/usr/bin/env bash
# PreToolUse (Edit|Write): bloqueia segredos e arquivos gerados.
# Exit 2 devolve o motivo ao Claude sem executar a ferramenta.
set -euo pipefail

path=$(jq -r '.tool_input.file_path // empty')
[ -z "$path" ] && exit 0

case "$path" in
  */.env|*/.env.local|*/.env.production)
    echo "Bloqueado: $path guarda segredos. Edite .env.example e peça ao usuário para atualizar o .env." >&2
    exit 2 ;;
  */.venv/*|*/node_modules/*|*/.next/*|*/uv.lock|*/package-lock.json)
    echo "Bloqueado: $path é gerado por ferramenta. Use o gerenciador de pacotes." >&2
    exit 2 ;;
esac
exit 0
