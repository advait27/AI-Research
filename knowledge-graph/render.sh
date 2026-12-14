#!/usr/bin/env bash
# Rebuild and render the paper knowledge graph.
#   knowledge-graph/render.sh            public map (commit the results)
#   knowledge-graph/render.sh --private  adds graph.private.json -> knowledge-graph/private/ (gitignored)
# Needs Python 3, Node and the Archify skill (ARCHIFY defaults to ~/.claude/skills/archify).
set -euo pipefail
cd "$(dirname "$0")/.."
ARCHIFY="${ARCHIFY:-$HOME/.claude/skills/archify}"
OUT=knowledge-graph
[[ "${1:-}" == "--private" ]] && OUT=knowledge-graph/private
python3 knowledge-graph/build.py ${1:-}
# Each run gets fresh browser evidence so re-renders never collide with old receipts.
node "$ARCHIFY/bin/archify.mjs" finalize architecture "$OUT/archify/candidate.json" "$OUT/knowledge-graph.html" \
  --quality showcase --out-dir "$OUT/.archify-review/$(date +%Y%m%d-%H%M%S)"
rm -f "$OUT/knowledge-graph.svg"
node "$ARCHIFY/bin/export-svg.mjs" "$OUT/knowledge-graph.html" "$OUT/knowledge-graph.svg" auto
echo "rendered $OUT/knowledge-graph.html and $OUT/knowledge-graph.svg"
