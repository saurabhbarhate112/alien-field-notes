"""Render one character sheet per alien concept, plus a side-by-side line-up."""
import sys
from pathlib import Path

import skia

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from characters.concepts import CONCEPTS  # noqa: E402
from engine.ink import INK, WHITE, fill, font, line, oval, rrect, text  # noqa: E402

OUT = ROOT / "out" / "concepts"


def surface(w=1920, h=1080):
    s = skia.Surface(w, h)
    return s, s.getCanvas()


def save(s, name):
    OUT.mkdir(parents=True, exist_ok=True)
    s.makeImageSnapshot().save(str(OUT / name), skia.kPNG)
    print("wrote", OUT / name)


def place(c, concept, x, y, scale, **kw):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    concept["draw"](c, **kw)
    c.restore()


def card(c, x, y, w, h):
    r = rrect(x + w / 2, y + h / 2, w, h, 28)
    fill(c, r, WHITE)
    return r


def head_crop(c, concept, x, y, w, h, expr):
    r = card(c, x, y, w, h)
    hx, hy, size = concept["head"]
    k = (w - 14) / size
    picture = h - 50  # the strip below is reserved for the label
    c.save()
    c.clipPath(r, skia.ClipOp.kIntersect, True)
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, picture), skia.ClipOp.kIntersect, True)
    place(c, concept, x + w / 2 - hx * k, y + picture * 0.52 - hy * k, k, pose="stand", expr=expr,
          disguise=concept["key"] != "pibble")
    c.restore()


def sheet(i, concept):
    s, c = surface()
    c.clear(skia.ColorWHITE)
    fill(c, rrect(960, 540, 1920, 1080, 0), concept["tint"])
    fill(c, oval(92, 92, 46, 46), concept["accent"])
    text(c, str(i), 92, 112, font("ARLRDBD.TTF", 56), WHITE)
    text(c, concept["name"], 162, 119, font("ARLRDBD.TTF", 82), INK, "left")
    text(c, concept["tag"], 52, 180, font("segoeuib.ttf", 27), "#5B5368", "left")

    place(c, concept, 440, 1030, 0.76, pose="theory", expr="smug")

    for k, (expr, label) in enumerate((("smug", "has a theory"), ("shock", "theory exploded"),
                                       ("confused", "what is that"), ("proud", "nailed it"))):
        x = 878 + k * 254
        head_crop(c, concept, x, 214, 240, 268, expr)
        text(c, label, x + 120, 466, font("segoeuib.ttf", 22), "#5B5368")

    for k, (pose, expr, label) in enumerate((("evidence", "proud", "presenting evidence"),
                                             ("notes", "confused", "field notes"),
                                             ("panic", "shock", "a human noticed him"))):
        x = 878 + k * 339
        card(c, x, 500, 324, 360)
        place(c, concept, x + 162, 812, 0.28, pose=pose, expr=expr)
        text(c, label, x + 162, 846, font("segoeuib.ttf", 22), "#5B5368")

    card(c, 878, 878, 1002, 172)
    text(c, "RUNNING GAG", 908, 920, font("ARLRDBD.TTF", 28), concept["accent"], "left")
    f = font("segoeuib.ttf", 23)
    rows = wrap(concept["gag"].replace("\n", " "), f, 940)
    for k, row in enumerate(rows):
        text(c, row, 908, 960 + k * 34, f, INK, "left")
    save(s, f"{i}_{concept['key']}.png")


def wrap(string, f, width):
    rows, row = [], ""
    for word in string.split():
        trial = f"{row} {word}".strip()
        if f.measureText(trial) > width and row:
            rows.append(row)
            row = word
        else:
            row = trial
    return rows + [row]


def lineup():
    s, c = surface()
    c.clear(skia.ColorWHITE)
    text(c, "PICK YOUR ALIEN", 960, 135, font("ARLRDBD.TTF", 82), INK)
    for k, concept in enumerate(CONCEPTS):
        x = 202 + k * 379
        fill(c, rrect(x, 625, 360, 840, 34), concept["tint"])
        scale, shift = {"norm": (0.40, -20), "fizz": (0.325, -6), "zorp": (0.43, -8),
                        "gary": (0.37, -24), "pibble": (0.33, 12)}[concept["key"]]
        place(c, concept, x + shift, 730, scale, pose="theory", expr="smug")
        fill(c, oval(x, 800, 36, 36), concept["accent"])
        text(c, str(k + 1), x, 815, font("ARLRDBD.TTF", 44), WHITE)
        text(c, concept["name"], x, 890, font("ARLRDBD.TTF", 48), INK)
        f = font("segoeuib.ttf", 22)
        for n, row in enumerate(wrap(concept["tag"], f, 320)):
            text(c, row, x, 934 + n * 31, f, "#5B5368")
    save(s, "0_lineup.png")


if __name__ == "__main__":
    for index, item in enumerate(CONCEPTS, 1):
        sheet(index, item)
    lineup()
