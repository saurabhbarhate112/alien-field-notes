"""Zorp's character bible sheets, rendered from the same rigs the video will use."""
import sys
from pathlib import Path

import skia

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from characters import props as P  # noqa: E402
from characters.humans import goat, human, soup  # noqa: E402
from characters.zorp import MOM, zorp  # noqa: E402
from engine.ink import INK, WHITE, fill, font, line, oval, poly, rrect, text  # noqa: E402

OUT = ROOT / "out" / "bible"
ZORP_VS_HUMAN = 0.72  # Zorp is drawn this much smaller than people sharing a scene
GREY, PAGE = "#5B5368", "#EEF6F6"


def page(title, w=1920, h=1080):
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.clear(skia.ColorWHITE)
    fill(c, rrect(w / 2, h / 2, w, h, 0), PAGE)
    text(c, title, 50, 90, font("ARLRDBD.TTF", 56), INK, "left")
    return s, c


def save(s, name):
    OUT.mkdir(parents=True, exist_ok=True)
    s.makeImageSnapshot().save(str(OUT / name), skia.kPNG)
    print("wrote", OUT / name)


def at(c, x, y, scale, draw, *args, **kw):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    draw(c, *args, **kw)
    c.restore()


def tile(c, x, y, w, h, label):
    r = rrect(x + w / 2, y + h / 2, w, h, 24)
    fill(c, r, WHITE)
    text(c, label, x + w / 2, y + h - 18, font("segoeuib.ttf", 23), GREY)
    return r


def clipped(c, x, y, w, h, scale, ox, oy, draw, **kw):
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h), skia.ClipOp.kIntersect, True)
    at(c, ox, oy, scale, draw, **kw)
    c.restore()


def model_sheet():
    s, c = page("ZORP: MODEL SHEET")
    ground_y, k = 1010, 0.82
    fill(c, rrect(560, 580, 1060, 920, 30), WHITE)
    at(c, 500, ground_y, k, zorp, pose="stand", expr="neutral")
    marks = ((-978, "top of dome"), (-648, "rim"), (-398, "chin"), (-106, "coat hem"), (0, "floor"))
    for units, label in marks:
        y = ground_y + units * k
        for x in range(190, 800, 26):
            line(c, poly([(x, y), (x + 12, y)], False), "#9AA6C0", 4)
        text(c, label, 60, y + 8, font("segoeuib.ttf", 22), GREY, "left")
    for (a, _), (b, _), label in zip(marks, marks[1:], ("dome + brain 34%", "face 25%", "coat 30%", "legs 11%")):
        y = ground_y + (a + b) / 2 * k
        text(c, label, 820, y + 10, font("ARLRDBD.TTF", 30), INK, "left")

    fill(c, rrect(1500, 320, 780, 400, 30), WHITE)
    text(c, "PALETTE", 1140, 165, font("ARLRDBD.TTF", 32), INK, "left")
    colours = (("skin", "#55DBCB"), ("skin shade", "#30B4AD"), ("brain", "#FF8DB2"), ("brain folds", "#D9557F"),
               ("dome glass", "#CDEFFF"), ("rim", "#CBD4E6"), ("coat", "#FCFBFF"), ("coat shade", "#D6D8EE"),
               ("outline", "#1B1420"), ("blush", "#FF5C7A"), ("red pen", "#F0414B"), ("blue pen", "#3F7BE8"))
    for i, (name, hex_) in enumerate(colours):
        x, y = 1175 + (i % 4) * 190, 225 + (i // 4) * 100
        line(c, oval(x, y, 32, 32), INK, 10)
        fill(c, oval(x, y, 31, 31), hex_)
        text(c, name, x + 46, y - 2, font("segoeuib.ttf", 20), INK, "left")
        text(c, hex_, x + 46, y + 24, font("segoeuib.ttf", 19), GREY, "left")

    fill(c, rrect(1500, 790, 780, 500, 30), WHITE)
    text(c, "SIZE ON SCREEN", 1140, 585, font("ARLRDBD.TTF", 32), INK, "left")
    base, hk = 960, 0.30
    at(c, 1206, base, 0.27, human, "kevin", "stand", "neutral")
    at(c, 1412, base, 0.27, human, "jess", "stand", "happy")
    at(c, 1612, base, hk * ZORP_VS_HUMAN, zorp, pose="stand", expr="smug")
    at(c, 1786, base, hk * 0.8, P.pancake_dog, 0, 0)
    for x, name in ((1206, "Kevin"), (1412, "Jess"), (1612, "Zorp"), (1786, "Pancake")):
        text(c, name, x, 1012, font("segoeuib.ttf", 23), GREY)
    save(s, "1_model_sheet.png")


EXPRESSIONS = (("neutral", "listening"), ("smug", "has a theory"), ("proud", "nailed it"), ("shock", "theory exploded"),
               ("confused", "what is that"), ("worried", "evidence disagrees"), ("deadpan", "judging you"),
               ("sly", "knows something"), ("determined", "takes action"), ("doomed", "completely beaten"),
               ("love", "infected (ending only)"))
MINDS = (("on", "at rest"), ("idea", "discovery"), ("question", "new human behaviour"), ("zap", "overload"),
         ("droop", "he was wrong"), ("love", "infected"))


def expression_sheet():
    s, c = page("ZORP: FACES AND BRAIN", 1920, 1220)
    for i, (expr, use) in enumerate(EXPRESSIONS):
        x, y = 30 + (i % 6) * 312, 125 + (i // 6) * 372
        tile(c, x, y, 300, 358, f"{expr}: {use}" if expr != "love" else use)
        clipped(c, x, y, 300, 312, 0.37, x + 150, y + 160 + 668 * 0.37, zorp, pose="stand", expr=expr,
                mind="on" if expr != "love" else "love")
    x, y = 30 + 5 * 312, 125 + 372
    fill(c, rrect(x + 150, y + 179, 300, 358, 24), INK)
    for n, row in enumerate(("NO LIP SYNC.", "The mouth only", "changes when", "the pose does.")):
        text(c, row, x + 150, y + 118 + n * 52, font("ARLRDBD.TTF", 33), WHITE)
    text(c, "THE BRAIN ALWAYS TELLS THE TRUTH", 50, 912, font("ARLRDBD.TTF", 34), INK, "left")
    for i, (mind, use) in enumerate(MINDS):
        x = 30 + i * 312
        tile(c, x, 932, 300, 268, use)
        clipped(c, x, 932, 300, 224, 0.31, x + 138, 932 + 130 + 800 * 0.31, zorp, pose="stand", expr="neutral",
                mind=mind)
    save(s, "2_faces_and_brain.png")


GESTURES = (("theory", "smug", None, "the theory"), ("evidence", "proud", None, "present evidence"),
            ("notes", "confused", None, "field notes"), ("panic", "shock", None, "panic"),
            ("stand", "deadpan", None, "flat stare"), ("hips", "proud", None, "hands on hips"),
            ("point_side", "determined", None, "point at it"), ("point_viewer", "deadpan", None, "you, human"),
            ("facepalm", "worried", None, "facepalm"), ("think", "sly", None, "hmm"),
            ("shrug", "confused", None, "shrug"), ("whisper", "sly", None, "secret aside"),
            ("cheer", "proud", None, "victory"), ("salute", "determined", None, "salute to Delululand"),
            ("wave", "proud", None, "sign off"), ("hold", "proud", "diploma", "diploma"),
            ("hold", "love", "camcorder", "has it on video"), ("hold", "proud", "sign", "invisible, see?"))


def gesture_sheet():
    s, c = page("ZORP: GESTURES", 1920, 1330)
    for i, (pose, expr, prop, label) in enumerate(GESTURES):
        x, y = 30 + (i % 6) * 312, 125 + (i // 6) * 398
        tile(c, x, y, 300, 386, label)
        if prop == "camcorder":
            expr = "proud"
        at(c, x + 150, y + 340, 0.268, zorp, pose=pose, expr=expr, prop=prop, mind="on" if prop == "sign" else None)
    save(s, "3_gestures.png")


def panel(c, x, y, w, h, title):
    fill(c, rrect(x + w / 2, y + h / 2, w, h, 28), WHITE)
    text(c, title, x + 28, y + 50, font("ARLRDBD.TTF", 30), INK, "left")


def cast_sheet():
    s, c = page("THE CAST", 1920, 1660)
    panel(c, 30, 120, 920, 560, "KEVIN: has the crush")
    for i, (pose, expr) in enumerate((("stand", "neutral"), ("phone", "love"), ("up", "cry"))):
        at(c, 196 + i * 294, 650, 0.36, human, "kevin", pose, expr)
    panel(c, 970, 120, 920, 560, "JESS: the crush, with secret goats")
    for i, (pose, expr) in enumerate((("stand", "happy"), ("up", "shock"), ("hair", "love"))):
        at(c, 1124 + i * 304, 650, 0.34, human, "jess", pose, expr)

    panel(c, 30, 700, 1860, 540, "EVERYONE ELSE")
    for x, who, pose, expr, scale, label in (
            (240, "mom", "hold", "happy", 0.40, "Kevin's mom, with soup"),
            (560, "mom", "thumb", "neutral", 0.40, "helping with the photo"),
            (880, "stranger", "stand", "happy", 0.30, "the lady (no coat)"),
            (1200, "tall", "stand", "blank", 0.32, "friend one"),
            (1560, "bald", "laugh", "laugh", 0.42, "friend two")):
        at(c, x, 1190, scale, human, who, pose, expr)
        text(c, label, x, 1224, font("segoeuib.ttf", 22), GREY)

    panel(c, 30, 1260, 1860, 380, "SPECIAL GUESTS")
    at(c, 430, 1596, 0.285, zorp, pose="hold", expr="smug", outfit=MOM, prop="soup", mind="on")
    at(c, 800, 1586, 0.50, goat)
    at(c, 1240, 1586, 0.46, goat, sock=False)
    at(c, 1650, 1584, 0.72, P.pancake_dog, 0, 0)
    for x, label in ((430, "Zorp's mom"), (800, "secret goat"), (1240, "another secret goat"), (1650, "Pancake (imaginary)")):
        text(c, label, x, 1626, font("segoeuib.ttf", 22), GREY)
    save(s, "4_cast.png")


def props_sheet():
    s, c = page("RECURRING THINGS", 1920, 1080)
    panel(c, 30, 130, 600, 920, "BRAIN BATTERY: progress bar")
    for percent, y, label in ((100, 330, "KEVIN'S BRAIN"), (45, 520, ""), (1, 710, "")):
        at(c, 318, y, 0.62, P.battery, 0, 0, percent, label)

    panel(c, 650, 130, 620, 450, "HIS OWN CAMERA")
    c.save()
    c.translate(680, 210)
    c.scale(0.56, 0.56)
    fill(c, rrect(500, 300, 1000, 600, 30), "#CFEFF0")
    c.clipRect(skia.Rect.MakeXYWH(0, 0, 1000, 600), skia.ClipOp.kIntersect, True)
    at(c, 500, 706, 0.6, zorp, pose="stand", expr="proud", mind="on")
    P.rec_frame(c, 1000, 600)
    c.restore()

    panel(c, 1290, 130, 600, 450, "THE GIFT: a very big rock")
    at(c, 1590, 540, 0.58, P.rock, 0, 0)

    panel(c, 650, 600, 620, 450, "THE WAR ROOM")
    at(c, 960, 850, 0.66, P.string_board, 0, 0)

    panel(c, 1290, 600, 600, 450, "MOM, AND HOW HUMANS TALK")
    at(c, 1590, 740, 0.7, P.mom_message, 0, 0)
    at(c, 1520, 870, 0.62, P.bubble, 0, 0, "lol that's funny")
    at(c, 1720, 970, 0.62, P.bubble, 0, 0, "haha", True)
    save(s, "5_props.png")


if __name__ == "__main__":
    model_sheet()
    expression_sheet()
    gesture_sheet()
    cast_sheet()
    props_sheet()
