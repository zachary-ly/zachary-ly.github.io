#!/usr/bin/env python3
"""Draw the pixel-art background used for social cards (1200x630).

Output: assets/images/og-base.png  (Hugo overlays title, meta and the pixel avatar;
see layouts/_partials/og_image.html). Pure standard library, no Pillow needed.

    python3 scripts/make-og-base.py
"""
import pathlib
import struct
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/images/og-base.png"
W, H = 1200, 630

# Slot for the avatar (Hugo overlays a 192px pixel avatar at AVATAR_X, AVATAR_Y)
AVATAR_X, AVATAR_Y, AVATAR = 940, 300, 192
GROUND_Y = 540


def hexrgb(h):
    h = h.lstrip("#")
    return bytes(int(h[i:i + 2], 16) for i in (0, 2, 4))


INK, PANEL, HI, SH = map(hexrgb, ("#0b0a12", "#1c1a33", "#4a4775", "#12101f"))
DOT = hexrgb("#262441")
GOLD, GOLD_HI, GOLD_SH = map(hexrgb, ("#ffd166", "#fff6c8", "#b9864f"))
MINT, TEAL = hexrgb("#7fe3b2"), hexrgb("#2c8c84")
BRICK, MORTAR = hexrgb("#6b3f26"), hexrgb("#3a2216")
STAR, STAR_DIM = hexrgb("#f7edd3"), hexrgb("#6d6890")
ORANGE = hexrgb("#ff6a1f")

px = [bytearray(INK * W) for _ in range(H)]


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = px[y]
        for x in range(max(0, x0), min(W, x1)):
            row[x * 3:x * 3 + 3] = c


def frame(x0, y0, x1, y1, u, ink, hi, fill, sh):
    """6x6 9-slice frame (same structure as the CSS frames) scaled by u."""
    rect(x0 + u, y0, x1 - u, y1, ink)
    rect(x0, y0 + u, x1, y1 - u, ink)
    rect(x0 + u, y0 + u, x1 - u, y1 - u, sh)
    rect(x0 + u, y0 + u, x1 - 2 * u, y1 - 2 * u, hi)
    rect(x0 + 2 * u, y0 + 2 * u, x1 - 2 * u, y1 - 2 * u, fill)


# main panel
frame(18, 18, W - 18, H - 18, 6, INK, HI, PANEL, SH)

# dot grid inside the panel
for y in range(48, GROUND_Y - 6, 24):
    for x in range(48, W - 48, 24):
        rect(x, y, x + 3, y + 3, DOT)

# header rule (dashed) under the top label line
for x in range(60, W - 60, 18):
    rect(x, 92, x + 9, 95, HI)

# stars
for (x, y, big) in [(760, 130, True), (1080, 170, True), (860, 240, False), (700, 300, False), (1130, 110, False)]:
    rect(x, y, x + 6, y + 6, STAR if big else STAR_DIM)
    if big:
        for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0)):
            rect(x + dx, y + dy, x + dx + 6, y + dy + 6, STAR_DIM)

# avatar frame (gold) — the avatar itself is overlaid by Hugo
pad = 18
frame(AVATAR_X - pad, AVATAR_Y - pad, AVATAR_X + AVATAR + pad, AVATAR_Y + AVATAR + pad, 6,
      INK, GOLD_HI, GOLD, GOLD_SH)
rect(AVATAR_X, AVATAR_Y, AVATAR_X + AVATAR, AVATAR_Y + AVATAR, INK)

# ground: two rows of grass checker, then bricks
gx0, gx1 = 30, W - 30
for row in range(2):
    for i, x in enumerate(range(gx0, gx1, 12)):
        c = MINT if (i + row) % 2 == 0 else TEAL
        rect(x, GROUND_Y + row * 12, min(x + 12, gx1), GROUND_Y + row * 12 + 12, c)
by = GROUND_Y + 24
rect(gx0, by, gx1, H - 30, BRICK)
for r, y in enumerate(range(by, H - 30, 18)):
    rect(gx0, y + 15, gx1, y + 18, MORTAR)
    off = 0 if r % 2 == 0 else 24
    for x in range(gx0 + off, gx1, 48):
        rect(x, y, x + 3, y + 15, MORTAR)

# orange accent block before the eyebrow line
rect(60, 116, 72, 128, ORANGE)


def png(path):
    raw = b"".join(b"\x00" + bytes(r) for r in px)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


png(OUT)
print(f"{OUT.relative_to(ROOT)}  {OUT.stat().st_size / 1024:.0f} KB")
