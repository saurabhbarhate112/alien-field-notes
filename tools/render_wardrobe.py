"""Zorp's outfit options: one overview grid, and a pose sheet per outfit."""
import sys
from pathlib import Path

import skia

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from characters.zorp import OUTFITS, zorp  # noqa: E402
from engine.ink import INK, WHITE, fill, font, oval, rrect, text  # noqa: E402

OUT = ROOT / "out" / "wardrobe"
TINTS = ("#EAF4FF", "#E9FBF3", "#FFF4E2", "#F3F6E4", "#FFEDEA", "#EEF0FA")


def save(surface, name):
    OUT.mkdir(parents=True, exist_ok=True)
    surface.makeImageSnapshot().save(str(OUT / name), skia.kPNG)
    print("wrote", OUT / name)


def place(c, x, y, scale, **kw):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    zorp(c, **kw)
    c.restore()


def grid():
    s = skia.Surface(1920, 1080)
    c = s.getCanvas()
    c.clear(skia.ColorWHITE)
    for i, (key, o) in enumerate(OUTFITS.items()):
        x, y = 15 + (i % 3) * 635, 15 + (i // 3) * 532
        fill(c, rrect(x + 310, y + 258, 620, 516, 30), TINTS[i])
        place(c, x + 310, y + 436, 0.368, outfit=key)
        fill(c, oval(x + 52, y + 52, 32, 32), INK)
        text(c, "ABCDEF"[i], x + 52, y + 66, font("ARLRDBD.TTF", 40), WHITE)
        text(c, o["name"], x + 310, y + 475, font("ARLRDBD.TTF", 32), INK)
        text(c, o["note"], x + 310, y + 505, font("segoeuib.ttf", 21), "#5B5368")
    save(s, "zorp_outfits.png")


def detail(i, key):
    o = OUTFITS[key]
    s = skia.Surface(1920, 1080)
    c = s.getCanvas()
    c.clear(skia.ColorWHITE)
    fill(c, rrect(960, 540, 1920, 1080, 0), TINTS[i])
    fill(c, oval(92, 92, 46, 46), INK)
    text(c, "ABCDEF"[i], 92, 112, font("ARLRDBD.TTF", 56), WHITE)
    text(c, f"ZORP, {o['name']}", 162, 114, font("ARLRDBD.TTF", 64), INK, "left")
    place(c, 450, 1030, 0.80, outfit=key)
    for k, (pose, expr, label) in enumerate((("evidence", "proud", "presenting evidence"),
                                             ("notes", "confused", "field notes"),
                                             ("panic", "shock", "theory exploded"),
                                             ("stand", "worried", "completely wrong"))):
        x, y = 900 + (k % 2) * 500, 170 + (k // 2) * 450
        fill(c, rrect(x + 240, y + 217, 480, 434, 28), WHITE)
        place(c, x + 230, y + 384, 0.33, outfit=key, pose=pose, expr=expr)
        text(c, label, x + 240, y + 418, font("segoeuib.ttf", 24), "#5B5368")
    save(s, f"{'ABCDEF'[i]}_{key}.png")


if __name__ == "__main__":
    grid()
    for index, name in enumerate(OUTFITS):
        detail(index, name)
