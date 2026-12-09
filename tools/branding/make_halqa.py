"""Halqa, the SeenSaid mascot: a CT ring with one eye (seen) and a speech bubble (said).

Draws a 32x32 pixel sprite, then writes the SVG masters, PNGs, GIF, favicons and the banner
into assets/. Colours come only from branding/tokens.json. Needs Pillow 10.1 or newer.

Run: python tools/branding/make_halqa.py
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets"
TOKENS = json.loads((ROOT / "branding" / "tokens.json").read_text())["themes"]
N = 32
SCALE = 16

BODY, SHADOW, RIM, OUTLINE, BORE = "body", "shadow", "rim", "outline", "bore"
WHITE, IRIS, PUPIL, BUBBLE, BUBBLE_INK = "eyewhite", "iris", "pupil", "bubble", "bubble_ink"


def palette(theme: str) -> dict:
    t = TOKENS[theme]
    if theme == "dark":
        return {BODY: t["ring"], SHADOW: t["ring-shadow"], RIM: t["ring-rim"], OUTLINE: t["outline"], BORE: t["viewer"],
                WHITE: t["ink"], IRIS: t["signal"], PUPIL: t["on-signal"], BUBBLE: t["omitted"], BUBBLE_INK: t["on-signal"]}
    return {BODY: t["ring"], SHADOW: t["ring-shadow"], RIM: t["ring-rim"], OUTLINE: t["secondary"], BORE: t["viewer"],
            WHITE: t["surface"], IRIS: t["signal"], PUPIL: t["viewer"], BUBBLE: t["omitted"], BUBBLE_INK: t["on-signal"]}


class Sprite:
    def __init__(self):
        self.g = [[None] * N for _ in range(N)]

    def px(self, x, y, role):
        if 0 <= x < N and 0 <= y < N:
            self.g[y][x] = role

    def disc(self, cx, cy, r, role):
        for y in range(N):
            for x in range(N):
                if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r:
                    self.px(x, y, role)

    def ellipse(self, cx, cy, rx, ry, role):
        for y in range(N):
            for x in range(N):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    self.px(x, y, role)

    def outline(self):
        out = [row[:] for row in self.g]
        for y in range(N):
            for x in range(N):
                if self.g[y][x] is None and any(
                    0 <= x + dx < N and 0 <= y + dy < N and self.g[y + dy][x + dx] is not None
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                ):
                    out[y][x] = OUTLINE
        self.g = out

    def shift_down(self, dy):
        for _ in range(dy):
            self.g = [[None] * N] + self.g[:-1]


def halqa(expression: str = "idle") -> Sprite:
    s = Sprite()
    cx, cy = 13.5, 18.5
    # ring: body, then a shadow on the lower right and a rim light on the upper left
    for y in range(N):
        for x in range(N):
            d = ((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2) ** .5
            dx, dy = x + .5 - cx, y + .5 - cy
            if 8.0 <= d <= 11.8:
                role = BODY
                if d >= 10.4 and dx + dy > 5:
                    role = SHADOW
                if d >= 10.4 and dx + dy < -5:
                    role = RIM
                s.px(x, y, role)
    s.disc(cx, cy, 8.0, BORE)
    # eye
    if expression == "blink":
        for x in range(9, 19):
            s.px(x, 19, WHITE)
    else:
        look = -2 if expression == "disagree" else 0
        s.ellipse(cx, cy, 5.5, 3.6, WHITE)
        s.disc(cx + look, cy, 2.4, IRIS)
        s.disc(cx + look, cy, 1.1, PUPIL)
    # speech bubble
    for y in range(1, 8):
        for x in range(20, 31):
            s.px(x, y, BUBBLE)
    for x, y in ((20, 1), (30, 1), (20, 7), (30, 7)):
        s.g[y][x] = None
    s.px(22, 8, BUBBLE)
    s.px(21, 9, BUBBLE)
    if expression == "agree":
        for x, y in ((22, 4), (23, 5), (24, 4), (25, 3), (26, 2)):
            s.px(x, y, BUBBLE_INK)
    elif expression == "disagree":
        for x, y in ((25, 2), (25, 3), (25, 4), (25, 6)):
            s.px(x, y, BUBBLE_INK)
    else:
        for x in (22, 25, 28):
            s.px(x, 4, BUBBLE_INK)
    s.outline()
    return s


def render(sprite: Sprite, pal: dict, scale: int = SCALE, bg: str | None = None, size: int | None = None) -> Image.Image:
    size = size or N * scale
    img = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    off = (size - N * scale) // 2
    for y in range(N):
        for x in range(N):
            role = sprite.g[y][x]
            if role:
                d.rectangle([off + x * scale, off + y * scale, off + (x + 1) * scale - 1, off + (y + 1) * scale - 1], fill=pal[role])
    return img


def svg(sprite: Sprite, pal: dict) -> str:
    rects = []
    for y in range(N):
        x = 0
        while x < N:
            role = sprite.g[y][x]
            if role is None:
                x += 1
                continue
            x2 = x
            while x2 + 1 < N and sprite.g[y][x2 + 1] == role:
                x2 += 1
            rects.append(f'<rect x="{x * SCALE}" y="{y * SCALE}" width="{(x2 - x + 1) * SCALE}" height="{SCALE}" fill="{pal[role]}"/>')
            x = x2 + 1
    size = N * SCALE
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
            f'shape-rendering="crispEdges" role="img" aria-label="Halqa, a CT ring with one eye and a speech bubble">'
            + "".join(rects) + "</svg>\n")


# 5x7 pixel font for the wordmark. Only the letters in "SeenSaid".
FONT = {
    "S": [".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
}


def wordmark(d: ImageDraw.ImageDraw, x: int, y: int, cell: int, parts: list[tuple[str, str]]) -> int:
    for text, colour in parts:
        for ch in text:
            for r, row in enumerate(FONT[ch]):
                for c, v in enumerate(row):
                    if v == "#":
                        d.rectangle([x + c * cell, y + r * cell, x + (c + 1) * cell - 1, y + (r + 1) * cell - 1], fill=colour)
            x += 6 * cell
    return x


def banner(pal_dark: dict) -> Image.Image:
    t = TOKENS["dark"]
    img = Image.new("RGB", (1280, 640), t["paper"])
    d = ImageDraw.Draw(img)
    mascot = render(halqa("idle"), pal_dark, scale=12)
    img.paste(mascot, (150, 128), mascot)
    wordmark(d, 620, 196, 12, [("Seen", t["ink"]), ("Said", t["omitted"])])
    font = ImageFont.load_default(size=30)
    for i, line in enumerate(("What the image shows, what the report says,", "and what the model says.")):
        d.text((620, 340 + i * 44), line, font=font, fill=t["secondary"])
    return img


def main():
    OUT.mkdir(exist_ok=True)
    dark, light = palette("dark"), palette("light")
    idle = halqa("idle")
    (OUT / "halqa.svg").write_text(svg(idle, dark))
    (OUT / "halqa-light.svg").write_text(svg(idle, light))
    render(idle, dark).save(OUT / "halqa.png")
    render(idle, dark, scale=12, bg=TOKENS["dark"]["paper"], size=512).save(OUT / "halqa-avatar.png")
    render(idle, dark, scale=1).save(OUT / "favicon-32.png")
    render(idle, dark, scale=2).save(OUT / "favicon-64.png")
    banner(dark).save(OUT / "banner.png")
    # idle animation: a one pixel bob, with a blink
    frames = []
    for expr, bob in (("idle", 0), ("idle", 0), ("idle", 1), ("idle", 1), ("blink", 1), ("idle", 0), ("idle", 0), ("idle", 0)):
        s = halqa(expr)
        s.shift_down(bob)
        frames.append(render(s, dark, scale=10, bg=TOKENS["dark"]["paper"]).convert("P", palette=Image.ADAPTIVE))
    frames[0].save(OUT / "halqa-idle.gif", save_all=True, append_images=frames[1:], duration=[400, 400, 400, 400, 120, 400, 400, 400], loop=0)
    # expression sheet
    sheet = Image.new("RGB", (4 * 256 + 5 * 24, 256 + 48), TOKENS["dark"]["paper"])
    for i, expr in enumerate(("idle", "blink", "agree", "disagree")):
        tile = render(halqa(expr), dark, scale=8)
        sheet.paste(tile, (24 + i * (256 + 24), 24), tile)
    sheet.save(OUT / "halqa-sheet.png")
    print("wrote", ", ".join(sorted(p.name for p in OUT.iterdir())))


if __name__ == "__main__":
    main()
