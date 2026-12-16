#!/usr/bin/env bash
# SessionStart: mostra o estado dos portões de cada spec para o Claude retomar o trabalho.
root="${CLAUDE_PROJECT_DIR:-.}"
echo "Estado das specs (portões de approval.md):"
found=0
for dir in "$root"/specs/*/; do
  [ -d "$dir" ] || continue
  found=1
  name=$(basename "$dir")
  status=$(grep -E '^- Status:' "$dir/approval.md" 2>/dev/null | sed 's/- Status: *//' | paste -sd'|' -)
  echo "  $name -> ${status:-sem approval.md}"
done
[ "$found" = 0 ] && echo "  (nenhuma spec ainda)"
exit 0
