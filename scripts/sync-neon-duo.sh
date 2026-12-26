#!/usr/bin/env bash
# Copy the "霓虹搭档" Pygame pair-programming tutorial into static/learn/neon-duo/,
# where Hugo publishes it unchanged at /learn/neon-duo/ (entry: /learn/neon-duo/tutorial/).
#
#   scripts/sync-neon-duo.sh [path/to/pygamedemo]
#
# Only what the tutorial pages link to is copied: tutorial/*.html, the lesson .py files,
# the zips they link, and the ../assets files and ../game.mp4 they reference, keeping the
# project layout so the pages' relative links work. Run again after the tutorial changes,
# then commit static/learn/.
set -euo pipefail

SRC="${1:-/Volumes/data/code/python/pygame/pygamedemo}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/static/learn/neon-duo"

[ -f "$SRC/tutorial/index.html" ] || { echo "no tutorial/index.html in $SRC" >&2; exit 1; }

python3 -I - "$SRC" "$DEST" <<'EOF'
import html, pathlib, re, shutil, sys

src, dest = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
tut = src / "tutorial"
ref = re.compile(r'''(?:src|href)\s*=\s*["']([^"'#?]+)|url\(\s*["']?([^"')#?]+)''')

files = set()
for page in sorted(tut.glob("*.html")):
    files.add(page)
    for m in ref.finditer(page.read_text(encoding="utf-8")):
        link = html.unescape(m.group(1) or m.group(2)).strip()
        if not link or re.match(r"^[a-z][a-z0-9+.-]*:|^/", link, re.I):
            continue                       # external, data:, mailto:, site-absolute
        p = (tut / link).resolve()
        if p.is_file() and p.is_relative_to(src):
            files.add(p)
        elif not p.exists():
            print(f"  missing: {page.name} -> {link}", file=sys.stderr)
files |= set(tut.glob("lesson*.py"))      # reference code, linked from every lesson

if dest.exists():
    shutil.rmtree(dest)
for f in sorted(files):
    out = dest / f.relative_to(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, out)

# A way back to the blog, above the tutorial.
index = dest / "tutorial" / "index.html"
s = index.read_text(encoding="utf-8")
if 'class="home-back"' not in s:
    link = ('\n<a class="home-back" href="/projects/neon-duo/" style="display:block;padding:10px 16px;'
            'background:#071426;color:#22d3e6;font:bold 13px monospace;letter-spacing:2px;'
            'text-decoration:none;border-bottom:1px solid #27445f">← OXIDE ARCADE</a>')
    s, n = re.subn(r"(<body[^>]*>)", r"\1" + link.replace("\\", "\\\\"), s, count=1)
    assert n == 1, "tutorial index has no <body>"
    index.write_text(s, encoding="utf-8")

# /learn/neon-duo/ itself forwards to the tutorial.
(dest / "index.html").write_text(
    '<!doctype html><meta charset="utf-8"><title>霓虹搭档</title>'
    '<meta http-equiv="refresh" content="0; url=tutorial/">'
    '<link rel="canonical" href="tutorial/"><a href="tutorial/">霓虹搭档 · Pygame 教程</a>\n',
    encoding="utf-8")
print(f"  {len(files)} files")
EOF

echo "synced to ${DEST#$ROOT/} ($(du -sh "$DEST" | cut -f1))"
