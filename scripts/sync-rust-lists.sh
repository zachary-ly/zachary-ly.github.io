#!/usr/bin/env bash
# Copy the "用链表学 Rust" interactive course into static/learn/rust-lists/,
# where Hugo publishes it unchanged at /learn/rust-lists/.
#
#   scripts/sync-rust-lists.sh [path/to/rust-lists]
#
# Run again whenever the course gains a chapter, then commit static/learn/.
set -euo pipefail

SRC="${1:-$HOME/Documents/Codex/2026-12-16/papermorph-users-liwei-agents-skills-papermorph/outputs/rust-lists}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/static/learn/rust-lists"

[ -f "$SRC/index.html" ] || { echo "no index.html in $SRC" >&2; exit 1; }
mkdir -p "$DEST"

# The unpacked lab folders are only the sources of lab*.zip, which is what the page links to.
rsync -a --delete \
  --exclude '/lab*/' --exclude 'target/' --exclude '.DS_Store' \
  "$SRC/" "$DEST/"

# audio/*/offline.js inlines every clip as base64 for file:// viewing and does nothing
# over http(s); a stub keeps the <script> tag working and saves ~2 MB per visit.
find "$DEST" -path '*/audio/*/offline.js' -print0 | while IFS= read -r -d '' f; do
  printf '// offline clips are only needed for file:// viewing; stubbed by scripts/sync-rust-lists.sh\n' > "$f"
done

# A way back to the blog, above the course header.
python3 -I - "$DEST/index.html" <<'EOF'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text()
mark = 'class="lw-back"'
if mark not in s:
    link = ('<a class="lw-back" href="/projects/rust-lists/" '
            'style="display:inline-block;margin-bottom:14px;font:bold 14px monospace;letter-spacing:2px">'
            '← LW NOTES</a>\n')
    assert '<header>' in s, "course index has no <header>"
    s = s.replace('<header>', link + '<header>', 1)
    p.write_text(s)
EOF

echo "synced to ${DEST#$ROOT/} ($(du -sh "$DEST" | cut -f1))"
