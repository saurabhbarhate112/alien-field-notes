"""Smaller objects and the graphic cards: phones, notes, title cards, photos, food, little effects."""
import json
import math
import random
from functools import lru_cache

import skia

from characters import props as P
from engine import face
from engine.ink import (INK, WHITE, cel, cubic, fill, line, merged, oval, paint, poly, quad, rrect, shape, smooth, text,
                        font)
from video import sets
from video.cues import ROOT
from video.sets import EDGE, box, seg, soft_shadow
from video.stage import H, W, alien, ease_back, ease_out, moved, popped, width_of, words


# ------------------------------------------------------------------ chat and phones
def chat_bubble(c, x, y, message, mine=False, size=52, maxw=620):
    """A bubble anchored by its outer edge (right edge if mine). Wraps long text. Returns its height."""
    f = font("segoeuib.ttf", size)
    rows, row = [], ""
    for w in message.split():
        trial = f"{row} {w}".strip()
        if f.measureText(trial) > maxw and row:
            rows.append(row)
            row = w
        else:
            row = trial
    rows.append(row)
    width = max(f.measureText(r) for r in rows) + 70
    height = len(rows) * size * 1.25 + 46
    left = x - width if mine else x
    colour, ink = ("#4C8DFF", WHITE) if mine else ("#ECEEF5", INK)
    shape(c, rrect(left + width / 2, y + height / 2, width, height, min(46, height / 2)), colour, 8, EDGE)
    for i, r in enumerate(rows):
        text(c, r, left + 35, y + 30 + size * 0.8 + i * size * 1.25, f, ink, "left")
    return height


def phone_screen(c, messages, typing="", name="JESS", clock="23:41", scroll=0.0, x=960, y=40, w=700, h=1100, hands=False):
    """A phone close up. messages: (text, mine). typing is what sits in the text box."""
    box(c, x - w / 2, y, x + w / 2, y + h, "#3B3F55", 92, 12, INK)
    screen = box(c, x - w / 2 + 28, y + 30, x + w / 2 - 28, y + h - 30, "#FFFFFF", 66, 6)
    c.save()
    c.clipPath(screen)
    box(c, x - w / 2 + 28, y + 30, x + w / 2 - 28, y + 200, "#F1EAFB", 0, 0)
    seg(c, x - w / 2 + 28, y + 200, x + w / 2 - 28, y + 200, "#D5CBE8", 6)
    words(c, clock, x - w / 2 + 130, y + 90, 36, INK, None, 0)
    box(c, x + w / 2 - 170, y + 62, x + w / 2 - 96, y + 96, "#3FD07A", 8, 5)
    shape(c, oval(x - 120, y + 148, 40, 40), "#AB8DEB" if name == "JESS" else "#FF8FB1", 6, EDGE)
    words(c, name[0], x - 120, y + 164, 44, WHITE, None, 0)
    words(c, name, x - 62, y + 166, 52, INK, None, 0, "left")
    row = y + 240 - scroll
    for message, mine in messages:
        row += chat_bubble(c, x + w / 2 - 70 if mine else x - w / 2 + 70, row, message, mine, 46, 480) + 28
    box(c, x - w / 2 + 28, y + 820, x + w / 2 - 28, y + h, "#F1EAFB", 0, 0)
    field = box(c, x - w / 2 + 60, y + 850, x + w / 2 - 180, y + 940, "#FFFFFF", 45, 6)
    c.save()
    c.clipPath(field)
    f = font("segoeuib.ttf", 40)
    shown = typing
    while shown and f.measureText(shown) > w - 340:
        shown = shown[1:]
    text(c, shown, x - w / 2 + 100, y + 910, f, INK, "left")
    caret = x - w / 2 + 102 + f.measureText(shown)
    seg(c, caret, y + 874, caret, y + 918, "#4C8DFF", 6)
    c.restore()
    shape(c, oval(x + w / 2 - 112, y + 895, 46, 46), "#4C8DFF", 7, EDGE)
    shape(c, poly([(x + w / 2 - 130, y + 874), (x + w / 2 - 84, y + 895), (x + w / 2 - 130, y + 916), (x + w / 2 - 120, y + 895)]), WHITE, 0)
    c.restore()
    if hands:
        for s in (-1, 1):
            hx = x + s * (w / 2 + 14)
            merged(c, [("stroke", poly([(hx + s * 190, 1200), (hx + s * 30, 930)], False), 190), ("path", oval(hx + s * 16, 880, 92, 120))], "#F9C9A3", 14)
            merged(c, [("stroke", poly([(hx + s * 10, 880), (hx - s * 74, 800)], False), 78)], "#F9C9A3", 14)


# ------------------------------------------------------------------ words on screen: one thing at a time
def label(c, x, y, string, size=96, colour=INK, sub=None):
    """Plain bold capitals, no box. An optional small grey line under them."""
    words(c, string, x, y, size, colour, None, 0)
    if sub:
        words(c, sub, x, y + size * 0.72, size * 0.46, "#9A94A6", None, 0)


def bubble_word(c, string, x, y, size, face_colour, edge):
    """Fat rounded lettering for chapter cards."""
    f = font("ariblk.ttf", size)
    left = x - f.measureText(string) / 2
    outline = paint(edge, 1.0, size * 0.3)
    c.drawString(string, left, y, f, outline)
    inner = paint(face_colour)
    inner.setStyle(skia.Paint.kStrokeAndFill_Style)
    inner.setStrokeWidth(size * 0.055)
    inner.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawString(string, left, y, f, inner)


def arrow(c, x0, y0, x1, y1, colour=INK, width=14, bend=0.0):
    mx, my = (x0 + x1) / 2 - (y1 - y0) * bend, (y0 + y1) / 2 + (x1 - x0) * bend
    line(c, quad((x0, y0), (mx, my), (x1, y1)), colour, width)
    a = math.atan2(y1 - my, x1 - mx)
    for s in (-1, 1):
        line(c, poly([(x1, y1), (x1 - 40 * math.cos(a + s * 0.5), y1 - 40 * math.sin(a + s * 0.5))], False), colour, width)


def cross_out(c, x0, y, x1, colour="#E8404D"):
    line(c, cubic((x0, y + 8), (x0 + (x1 - x0) * 0.3, y - 18), (x0 + (x1 - x0) * 0.7, y + 18), (x1, y - 10)), colour, 18)


def notebook(c, x, y, rows, size=72, w=620, h=620, rot=-2.0):
    """Zorp's notebook page. rows: (text, colour or None)."""
    with moved(c, x, y, rot=rot):
        box(c, -w / 2, -h / 2, w / 2, h / 2, "#FFFDF3", 18, 9, INK)
        for k in range(6):
            shape(c, oval(-w / 2 + 70 + k * (w - 140) / 5, -h / 2, 13, 24), "#CBD4E6", 7, INK)
        top = -(len(rows) - 1) * size * 0.75 + size * 0.35
        for i, (row, tone) in enumerate(rows):
            words(c, row, 0, top + i * size * 1.5, size, tone or INK, None, 0)


# ------------------------------------------------------------------ chapter cards
CARDS = {  # field, icon tone, letter fill, letter edge
    "title": ("#FF8DAB", "#F5709A", "#FFFFFF", "#7A1F40"),
    "wait": ("#8696F2", "#6F7FE0", "#FFF3B8", "#262B6E"),
    "write": ("#BCA2F7", "#A687EA", "#FFFFFF", "#3B287C"),
    "wedding": ("#FFA6C4", "#F288AE", "#FFFFFF", "#8A2450"),
    "hobby": ("#93DB9F", "#76C685", "#FFFFFF", "#1C5A30"),
    "romance": ("#FFA58C", "#EF8870", "#FFF1D0", "#7B2614"),
    "kiss": ("#7D59AB", "#6C479C", "#FFD3E3", "#260F42"),
}


def icon(c, kind, tone, bg):
    """A simple one-tone picture about 220 wide, centred on the origin."""
    def solid(path):
        fill(c, path, tone)

    def stroke(path, width, colour=tone):
        line(c, path, colour, width)

    if kind == "phone":
        solid(rrect(0, 0, 140, 240, 34))
        fill(c, rrect(0, -8, 108, 176, 14), bg)
        fill(c, oval(0, 99, 11, 11), bg)
    elif kind == "clock":
        solid(oval(0, 0, 112, 112))
        fill(c, oval(0, 0, 84, 84), bg)
        stroke(poly([(0, -54), (0, 0), (40, 20)], False), 20)
    elif kind == "dots":
        solid(rrect(0, -14, 240, 150, 66))
        solid(poly([(-70, 40), (-96, 104), (-22, 56)]))
        for dx in (-58, 0, 58):
            fill(c, oval(dx, -14, 20, 20), bg)
    elif kind == "mail":
        solid(rrect(0, 0, 230, 160, 20))
        stroke(poly([(-100, -62), (0, 18), (100, -62)], False), 18, bg)
    elif kind == "heart":
        face.heart(c, 0, 6, 105, tone, 0)
    elif kind == "pencil":
        c.save()
        c.rotate(40)
        solid(rrect(0, -18, 74, 200, 12))
        solid(poly([(-37, 94), (37, 94), (0, 150)]))
        stroke(poly([(-37, -70), (37, -70)], False), 16, bg)
        c.restore()
    elif kind == "ball":
        solid(smooth([(-96, -20), (-50, -90), (30, -78), (96, -30), (80, 56), (10, 96), (-70, 70)]))
        for pts in (((-56, -28), (4, 8), (-20, 56)), ((20, -50), (36, 6), (74, 20))):
            stroke(poly(list(pts), False), 14, bg)
    elif kind == "rings":
        for dx in (-48, 48):
            stroke(oval(dx, 16, 76, 76), 30)
        solid(poly([(-80, -78), (-48, -112), (-16, -78), (-48, -52)]))
    elif kind == "cake":
        solid(rrect(0, 56, 220, 96, 20))
        solid(rrect(0, -30, 150, 82, 20))
        for dx in (-70, -24, 24, 70):
            fill(c, oval(dx, 12, 20, 24), tone)
        solid(rrect(0, -92, 18, 52, 8))
        solid(oval(0, -134, 17, 24))
    elif kind == "flower":
        for k in range(6):
            a = math.radians(60 * k)
            solid(oval(62 * math.cos(a), 62 * math.sin(a), 48, 48))
        fill(c, oval(0, 0, 36, 36), bg)
    elif kind == "shoe":
        solid(smooth([(-120, 46), (-114, -50), (-46, -58), (0, -6), (100, 6), (122, 46), (0, 62)]))
        stroke(poly([(-112, 32), (112, 32)], False), 16, bg)
        for k in range(3):
            stroke(poly([(-40 + k * 30, -22 + k * 11), (-18 + k * 30, -44 + k * 14)], False), 12, bg)
    elif kind == "tree":
        solid(rrect(0, 64, 40, 120, 14))
        for x, y, r in ((-52, -10, 64), (52, -10, 64), (0, -62, 74)):
            solid(oval(x, y, r, r))
    elif kind == "drop":
        solid(smooth([(0, -120), (68, 20), (0, 96), (-68, 20)]))
        fill(c, oval(-22, 30, 13, 24, 20), bg)
    elif kind == "candle":
        solid(rrect(0, 50, 72, 150, 14))
        solid(rrect(0, 128, 150, 28, 12))
        solid(smooth([(0, -28), (-32, -66), (0, -128), (32, -66)]))
    elif kind == "slice":
        solid(poly([(-96, -70), (96, -70), (0, 120)]))
        stroke(quad((-104, -78), (0, -122), (104, -78)), 36)
        for x, y in ((-36, -36), (32, -26), (0, 34)):
            fill(c, oval(x, y, 19, 19), bg)
    elif kind == "lips":
        solid(smooth([(-118, 0), (-60, -56), (-18, -66), (0, -44), (18, -66), (60, -56), (118, 0), (52, 62), (-52, 62)]))
        stroke(quad((-96, 2), (0, 28), (96, 2)), 14, bg)
    elif kind == "mint":
        solid(oval(0, 0, 100, 100))
        for k in range(6):
            wedge = skia.Path()
            wedge.moveTo(0, 0)
            wedge.arcTo(skia.Rect.MakeLTRB(-80, -80, 80, 80), k * 60, 28, False)
            wedge.close()
            fill(c, wedge, bg)
    elif kind == "glasses":
        for dx in (-62, 62):
            stroke(oval(dx, 0, 52, 52), 24)
        stroke(quad((-14, -10), (0, -30), (14, -10)), 18)
    elif kind == "bell":
        solid(smooth([(-96, 60), (-66, 30), (-58, -50), (0, -96), (58, -50), (66, 30), (96, 60), (0, 70)]))
        solid(oval(0, 90, 26, 26))
        solid(oval(0, -104, 18, 18))
    else:
        raise ValueError(kind)


SLOTS = ((290, 215, -12), (960, 165, 6), (1630, 225, 11), (300, 850, 9), (960, 905, -7), (1620, 840, -10))


def chapter_card(c, b, key, rows, icons, number=None, accent=None):
    """One flat colour, six small pictures about the subject, fat lettering. accent: (row index, colour)."""
    field, tone, face_colour, edge = CARDS[key]
    sets.rect(c, -300, -300, W + 300, H + 300, field)
    for i, ((x, y, rot), kind) in enumerate(zip(SLOTS, icons)):
        if number and i == 1:  # the chapter number takes the top middle
            continue
        bob = math.sin(b.t * 2.2 + i * 1.7) * 7
        popped(c, x, y + bob, b.t - 0.04 * i, icon, kind, tone, field, rot=rot)
    # each row fills the width on its own, so a short row is bigger than a long one
    sizes = [min(215, 1000 * 1500 / font("ariblk.ttf", 1000).measureText(row)) for row in rows]
    heights = [size * 1.12 for size in sizes]
    top = 545 - sum(heights) / 2 + (45 if number else 0)
    if number:
        popped(c, 960, top - 34, b.t - 0.05, bubble_word, f"#{number}", 0, 0, 100, face_colour, edge)
    y = top
    for i, (row, size, height) in enumerate(zip(rows, sizes, heights)):
        colour = accent[1] if accent and accent[0] == i else face_colour
        popped(c, 960, y + height * 0.8, b.t - 0.08 - 0.1 * i, bubble_word, row, 0, 0, size, colour, edge)
        y += height


# ------------------------------------------------------------------ photographs
@lru_cache(maxsize=None)
def photo_image(name):
    return skia.Image.open(str(ROOT / "assets" / "photos" / f"{name}.jpg"))


@lru_cache(maxsize=None)
def credits():
    return json.loads((ROOT / "assets" / "photos" / "photos.json").read_text(encoding="utf-8"))


def photo_credit(c, name):
    info = credits()[name]
    author = info["author"].split(" from ")[0].split(";")[0][:40]
    words(c, f"photo: {author} / Wikimedia Commons, {info['licence']}", 34, 46, 24, "#A8A2B4", None, 0, "left")


def specimen(c, b, name, text_, crop=(0.0, 0.0, 1.0, 1.0), w=900, h=640, x=700, y=450, credit=True):
    """A real photograph on the white canvas with a bold label under it. crop is in fractions of the photo."""
    img = photo_image(name)
    iw, ih = img.width(), img.height()
    sx0, sy0, sx1, sy1 = crop[0] * iw, crop[1] * ih, crop[2] * iw, crop[3] * ih
    want = w / h  # trim the crop to the frame's shape
    cw, ch = sx1 - sx0, sy1 - sy0
    if cw / ch > want:
        sx0, cw = sx0 + (cw - ch * want) / 2, ch * want
    else:
        sy0, ch = sy0 + (ch - cw / want) / 2, cw / want
    with moved(c, x, y, scale=0.88 + 0.12 * ease_back(b.t / 0.2)):
        c.drawImageRect(img, skia.Rect.MakeXYWH(sx0, sy0, cw, ch), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h),
                        skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        words(c, text_, 0, h / 2 + 106, 88, INK, None, 0)
    if credit:
        photo_credit(c, name)


def say(c, x, y, message, tail=-1, size=60, maxw=760):
    """A speech bubble centred at (x, y): white, ink edge. tail -1 points down-left, 1 down-right."""
    f = font("segoeuib.ttf", size)
    rows, row = [], ""
    for w_ in message.split():
        trial = f"{row} {w_}".strip()
        if f.measureText(trial) > maxw and row:
            rows.append(row)
            row = w_
        else:
            row = trial
    rows.append(row)
    width = max(f.measureText(r) for r in rows) + 90
    height = len(rows) * size * 1.2 + 56
    tip = poly([(x + tail * width * 0.18, y + height / 2 - 12), (x + tail * width * 0.34, y + height / 2 + 56),
                (x + tail * width * 0.31, y + height / 2 - 12)])
    line(c, tip, INK, 18)
    shape(c, rrect(x, y, width, height, min(60, height / 2)), "#FFFFFF", 9)
    fill(c, tip, "#FFFFFF")
    for i, r in enumerate(rows):
        text(c, r, x, y - height / 2 + 28 + size * 0.86 + i * size * 1.2, f, INK)


# ------------------------------------------------------------------ food and gifts
def flower(c, x, y, r, colour):
    for k in range(6):
        a = math.radians(60 * k)
        shape(c, oval(x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a), r * 0.52, r * 0.52), colour, 7)
    shape(c, oval(x, y, r * 0.38, r * 0.38), "#FFD23F", 7)


def bouquet(c, x, y, s=1.0):
    """Origin where the hand holds it."""
    with moved(c, x, y, scale=s):
        heads = ((-120, -220, "#FF5C7A"), (0, -280, "#FF8FB1"), (118, -226, "#FF5C7A"), (-64, -170, "#FFFFFF"), (66, -168, "#C88CF0"), (0, -200, "#FF5C7A"))
        for hx, hy, _ in heads:
            line(c, quad((0, 10), (hx * 0.3, hy * 0.4), (hx, hy)), "#3F9862", 16)
        for hx, hy, colour in heads:
            flower(c, hx, hy, 66, colour)
        shape(c, poly([(-128, -140), (128, -140), (34, 70), (-34, 70)]), "#7FD6FF", 10)
        shape(c, rrect(0, 10, 96, 34, 10), "#FF5C86", 8)


def pizza(c, x, y, s=1.0, bite=False):
    with moved(c, x, y, scale=s):
        shape(c, oval(0, 0, 220, 82), "#E9A94E", 10)
        shape(c, oval(0, -6, 184, 62), "#E8574F", 7)
        shape(c, oval(0, -8, 168, 54), "#FFD97A", 0)
        for dx, dy in ((-100, -14), (-30, 10), (40, -30), (104, 4), (-60, -40), (20, -2), (74, -6)):
            shape(c, oval(dx, dy, 28, 14), "#D8433B", 6)


def pizza_box(c, x, y, s=1.0, open_=False):
    with moved(c, x, y, scale=s):
        box(c, -200, -52, 200, 20, "#E8D2A8", 10, 9, INK)
        box(c, -210, -86, 210, -48, "#F2DFB8", 8, 8, INK)
        words(c, "PIZZA", 0, 6, 54, "#E8404D", None, 0)


def dip(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        shape(c, poly([(-52, -64), (52, -64), (38, 10), (-38, 10)]), "#FFFFFF", 8)
        shape(c, oval(0, -66, 52, 16), "#FFE9A8", 7)
        words(c, "GARLIC", 0, -22, 22, INK, None, 0)


def plate(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        shape(c, oval(0, 0, 250, 60), "#FFFFFF", 9)
        line(c, oval(0, -2, 196, 42), "#9FB6E8", 8)


def burnt_chicken(c, x, y, s=1.0, t=0.0):
    with moved(c, x, y, scale=s):
        for sx in (-1, 1):
            merged(c, [("stroke", quad((sx * 100, -50), (sx * 170, -90), (sx * 196, -130)), 44), ("path", oval(sx * 200, -140, 28, 24))], "#2E2830", 10)
        shape(c, smooth([(-150, -10), (-130, -104), (-40, -150), (70, -140), (146, -84), (140, -6), (0, 12)]), "#2E2830", 10)
        for dx, dy in ((-80, -90), (6, -116), (70, -76), (-24, -40), (96, -34)):
            seg(c, dx, dy, dx + 26, dy + 16, "#5A4E55", 10)
        sets.smoke(c, -30, -150, t, 0.5)
        sets.smoke(c, 60, -140, t + 0.7, 0.4)


def mint(c, x, y, r=44, rot=0.0):
    with moved(c, x, y, rot=rot):
        shape(c, oval(0, 0, r, r), "#FFFFFF", 8)
        for k in range(6):
            wedge = skia.Path()
            wedge.moveTo(0, 0)
            wedge.arcTo(skia.Rect.MakeLTRB(-r * 0.86, -r * 0.86, r * 0.86, r * 0.86), k * 60, 26, False)
            wedge.close()
            fill(c, wedge, "#E8404D")


# ------------------------------------------------------------------ little effects
def hearts(c, x, y, t, n=5, spread=240, rise=300, r=34):
    for i in range(n):
        phase = (t * 0.5 + i / n) % 1.0
        face.heart(c, x + math.sin(i * 2.4 + phase * 4) * spread * 0.5, y - phase * rise, r * (0.6 + 0.5 * math.sin(phase * 3.1)), "#FF4F86", 7)


def stars(c, x, y, t, n=6, radius=150):
    for i in range(n):
        a = i / n * math.tau + t * 3
        px, py = x + math.cos(a) * radius, y + math.sin(a) * radius * 0.45
        pts = []
        for k in range(10):
            r = 34 if k % 2 == 0 else 15
            q = math.radians(36 * k - 90)
            pts.append((px + r * math.cos(q), py + r * math.sin(q)))
        shape(c, poly(pts), "#FFE55C", 7)


def impact(c, x, y, s=1.0, word=None):
    pts = []
    for k in range(22):
        r = (230 if k % 2 == 0 else 130) * s * (1 + 0.14 * ((k * 7) % 3))
        a = math.radians(k * 360 / 22)
        pts.append((x + r * math.cos(a), y + r * math.sin(a) * 0.72))
    shape(c, poly(pts), "#FFE55C", 12)
    if word:
        words(c, word, x, y + 34 * s, 110 * s, "#E8404D", INK, 0.22, rot=-6)


def zzz(c, x, y, t, s=1.0):
    for i in range(3):
        phase = (t * 0.45 + i / 3) % 1.0
        words(c, "z", x + phase * 130 * s, y - phase * 220 * s, (46 + phase * 60) * s, "#FFFFFF", INK, 0.2)


def motion_lines(c, x, y, n=5, length=190, gap=62, direction=-1, colour=INK):
    rng = random.Random(int(x) + int(y))
    for i in range(n):
        yy = y + (i - n / 2) * gap
        offset = rng.uniform(0, 70)
        seg(c, x + direction * offset, yy, x + direction * (offset + length), yy, colour, 12)


def sweat_drops(c, x, y, t):
    for i, (dx, dy) in enumerate(((-150, 0), (160, -30), (-110, -110), (130, 70))):
        phase = (t * 1.4 + i * 0.27) % 1.0
        px, py = x + dx * (1 + phase * 0.4), y + dy + phase * 90
        shape(c, smooth([(px, py - 30), (px + 17, py + 6), (px, py + 24), (px - 17, py + 6)]), "#9EDDFF", 7)


def ghost(c, x, y, t, s=1.0):
    bob = math.sin(t * 6) * 8
    with moved(c, x, y + bob, scale=s):
        shape(c, smooth([(-60, 60), (-66, -30), (-34, -90), (34, -90), (66, -30), (60, 60), (30, 40), (0, 66), (-30, 40)]), "#F4F8FF", 9)
        for sx in (-1, 1):
            fill(c, oval(sx * 22, -34, 10, 14), INK)
        fill(c, oval(0, 2, 13, 18), INK)


def cloud_frame(c, x, y, rx, ry, colour="#FFFFFF"):
    """A thought cloud. Returns the clip path of its inside."""
    puffs = [("path", oval(x + rx * 0.82 * math.cos(a), y + ry * 0.78 * math.sin(a), rx * 0.3, ry * 0.34))
             for a in [math.radians(k * 30) for k in range(12)]]
    puffs.append(("path", oval(x, y, rx * 0.86, ry * 0.86)))
    merged(c, puffs, colour, 14)
    return oval(x, y, rx * 0.94, ry * 0.9)


def thermometer(c, x, y, s=1.0, level=0.9):
    with moved(c, x, y, scale=s):
        merged(c, [("path", rrect(0, -160, 66, 340, 33)), ("path", oval(0, 26, 62, 62))], "#FFFFFF", 12)
        fill(c, oval(0, 26, 42, 42), "#E8404D")
        h = 280 * level
        fill(c, rrect(0, 10 - h / 2, 30, h, 15), "#E8404D")
        for k in range(6):
            seg(c, 14, -300 + k * 46, 32, -300 + k * 46, INK, 7)


def brain_meter(c, b, percent, before=None, label="KEVIN'S BRAIN", y=560, drop_at=0.35):
    """The progress bar. The number falls (or fills) with a shake."""
    value = percent
    if before is not None:
        k = ease_out((b.t - drop_at) / 0.5)
        value = round(before + (percent - before) * k)
    shaking = before is not None and 0 <= b.t - drop_at < 0.55
    ox = math.sin(b.t * 70) * 16 if shaking else 0
    with moved(c, 960 + ox, y, scale=1.3):
        P.battery(c, -14, 0, value, label)
