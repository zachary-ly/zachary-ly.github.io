#!/usr/bin/env python3
"""Subset the Fusion Pixel 12px (zh_hans) font for this site.

Outputs
  static/fonts/fusion-pixel-12px-zh_hans-subset.woff2   web font (headings / UI)
  assets/fonts/fusion-pixel-12px-zh_hans-subset.ttf     used by Hugo to draw social cards

Character set
  ASCII + common punctuation/symbols + GB2312 level-1 hanzi (3755 most common)
  + every character found in content/, layouts/, hugo.yaml, data/, i18n and the CSS.
  Re-run after writing posts with rare characters in titles/headings:

    pip install fonttools brotli
    python3 scripts/subset-fonts.py

The upstream font (SIL OFL 1.1) is downloaded once into .cache/ (git-ignored).
"""
import io
import pathlib
import subprocess
import sys
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "fonts"
VERSION = "2026.11.10"
_RELEASE = f"https://github.com/TakWolf/fusion-pixel-font/releases/download/{VERSION}/"
# CFF (otf) outlines render crisper in browsers; the TrueType build is needed by Hugo's image text filter.
SOURCES = {
    "otf": (_RELEASE + f"fusion-pixel-font-12px-proportional-otf.woff2-v{VERSION}.zip",
            "fusion-pixel-12px-proportional-zh_hans.otf.woff2"),
    "ttf": (_RELEASE + f"fusion-pixel-font-12px-proportional-ttf.woff2-v{VERSION}.zip",
            "fusion-pixel-12px-proportional-zh_hans.ttf.woff2"),
}
WEB_OUT = ROOT / "static/fonts/fusion-pixel-12px-zh_hans-subset.woff2"
TTF_OUT = ROOT / "assets/fonts/fusion-pixel-12px-zh_hans-subset.ttf"

SCAN = [
    ("content", "*"),
    ("layouts", "*"),
    ("data", "*"),
    ("assets/css", "*.css"),
    (".", "hugo.yaml"),
    ("themes/PaperMod/i18n", "zh*.yaml"),
]

EXTRA = (
    "▶▸◀◂★☆■□●○◆◇»«·…—–‘’“”、。，．：；！？（）《》〈〉【】「」『』〔〕"
    "←↑→↓↗↘↙↖×÷±≈≠≤≥°℃％＃＆＊＋－／＜＝＞＠＼＾＿｀｜～￥"
    "①②③④⑤⑥⑦⑧⑨⑩０１２３４５６７８９"
)


def source_font(kind: str) -> pathlib.Path:
    url, name = SOURCES[kind]
    src = CACHE / name
    if src.exists():
        return src
    CACHE.mkdir(parents=True, exist_ok=True)
    print(f"downloading {url}")
    with urllib.request.urlopen(url) as r:
        data = r.read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        member = next(n for n in z.namelist() if n.endswith(name))
        src.write_bytes(z.read(member))
        lic = next((n for n in z.namelist() if n.endswith("OFL.txt")), None)
        if lic:
            (CACHE / "OFL.txt").write_bytes(z.read(lic))
    return src


def charset() -> str:
    chars = set(chr(c) for c in range(0x20, 0x7F))
    chars.update(EXTRA)
    # GB2312 level-1: rows 0xB0-0xD7
    for hi in range(0xB0, 0xD8):
        for lo in range(0xA1, 0xFF):
            try:
                chars.add(bytes([hi, lo]).decode("gb2312"))
            except UnicodeDecodeError:
                pass
    for base, pattern in SCAN:
        for f in (ROOT / base).rglob(pattern) if base != "." else (ROOT / base).glob(pattern):
            if f.is_file() and f.suffix in {".md", ".html", ".yaml", ".yml", ".toml", ".json", ".css", ".org"}:
                chars.update(ch for ch in f.read_text(encoding="utf-8", errors="ignore") if ord(ch) >= 0x20)
    return "".join(sorted(chars))


def main() -> int:
    text = charset()
    text_file = CACHE / "charset.txt"
    CACHE.mkdir(parents=True, exist_ok=True)
    text_file.write_text(text, encoding="utf-8")
    opts = [f"--text-file={text_file}", "--layout-features=*", "--no-hinting", "--desubroutinize"]
    WEB_OUT.parent.mkdir(parents=True, exist_ok=True)
    TTF_OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pyftsubset", str(source_font("otf")), *opts, "--flavor=woff2",
                    f"--output-file={WEB_OUT}"], check=True)
    # --flavor must be explicit: pyftsubset otherwise keeps the woff2 input flavour
    subprocess.run(["pyftsubset", str(source_font("ttf")), *opts, "--flavor=",
                    f"--output-file={TTF_OUT}"], check=True)
    print(f"{len(text)} chars")
    for p in (WEB_OUT, TTF_OUT):
        print(f"{p.relative_to(ROOT)}  {p.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
