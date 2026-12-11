#!/bin/bash
# usage: tools/new-episode.sh 04-name [vertical]     (default landscape 1920x1080 for YouTube; vertical = 1080x1920 Shorts)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="$1"; [ -n "$NAME" ] || { echo "usage: $0 NN-name [vertical]"; exit 1; }
EP="$ROOT/episodes/$NAME"; [ ! -e "$EP" ] || { echo "$EP already exists"; exit 1; }
FMT="${2:-landscape}"
mkdir -p "$EP/scenes" "$EP/assets" "$EP/out"
for f in hyperframes.json package.json meta.json; do sed "s/EPISODE/$NAME/g" "$ROOT/template/$f" > "$EP/$f"; done
cat > "$EP/episode.json" <<JSON
{
  "title": "$NAME",
  "format": "$FMT",
  "draft": true,
  "wps": 2.5,
  "lead": 0.4,
  "tail": 1.8,
  "scenes": [{ "id": "s01" }]
}
JSON
printf '# %s\n\n## s01 · Title\n> visual note\nNarration goes here.\n' "$NAME" > "$EP/SCRIPT.md"
echo "Created $EP ($FMT). Write SCRIPT.md and scenes/s01.json, then: python3 -I tools/build.py episodes/$NAME"
