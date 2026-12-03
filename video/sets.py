"""The places, kept very plain.

Design rules (from the reference video):
- the default canvas is pure white;
- a place is two flat bands of one colour family and at most one simple shape, with no outlines;
- only things the characters touch get an outline, so the eye goes to the actors.
Coordinates are screen pixels on a 1920x1080 frame; captions live in the bottom 120 px.
"""
import math
import random

import skia

from engine.ink import INK, WHITE, cel, cubic, fill, line, merged, oval, poly, quad, rrect, shape, smooth
from video.stage import H, W, moved, words

B = 7  # outline of touchable things
EDGE = "#3E3450"
FLOOR = 830

# (wall, floor, quiet shape, deep) for each chapter
PAL = {
    "hook": ("#FFE9B5", "#F4CD7E", "#FFF5DA", "#B9792A"),
    "wait": ("#3F4A86", "#313A6C", "#505C9C", "#1D244B"),
    "write": ("#DCD0FF", "#BCA9F0", "#EDE6FF", "#5B46A3"),
    "wedding": ("#FFD9E6", "#F7B6CD", "#FFEAF1", "#B8436F"),
    "hobby": ("#D3F0D6", "#A6DBAE", "#E8F8EA", "#33804C"),
    "romance": ("#FFD8C7", "#F2AD93", "#FFE9DF", "#A84A33"),
    "kiss": ("#533A72", "#3F2A59", "#644987", "#22123A"),
    "truth": ("#CBEDE9", "#9DD7D0", "#E3F6F4", "#2C7873"),
    "end": ("#46337A", "#34255E", "#58438F", "#1F1340"),
}


# ------------------------------------------------------------------ helpers
def box(c, x0, y0, x1, y1, colour, r=14, width=B, outline=EDGE):
    p = rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, r)
    shape(c, p, colour, width, outline)
    return p


def rect(c, x0, y0, x1, y1, colour, alpha=1.0):
    fill(c, rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 0), colour, alpha)


def block(c, x0, y0, x1, y1, colour, r=24, alpha=1.0):
    """A flat shape with no outline, for quiet background things."""
    fill(c, rrect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, r), colour, alpha)


def seg(c, x0, y0, x1, y1, colour=EDGE, width=B, alpha=1.0):
    line(c, poly([(x0, y0), (x1, y1)], False), colour, width, alpha)


def soft_shadow(c, x, y, rx, ry=20, alpha=0.12):
    fill(c, oval(x, y, rx, ry), "#231838", alpha)


def glow(c, x, y, r, colour, alpha=0.5):
    """A flat halo: two rings, no gradients."""
    fill(c, oval(x, y, r, r), colour, alpha * 0.35)
    fill(c, oval(x, y, r * 0.62, r * 0.62), colour, alpha * 0.45)


def studio(c, tint="#FFFFFF"):
    """The white canvas."""
    rect(c, -300, -300, W + 300, H + 300, tint)


def room(c, key, floor=FLOOR):
    wall, ground_, _, _ = PAL[key]
    rect(c, -300, -300, W + 300, floor, wall)
    rect(c, -300, floor, W + 300, H + 300, ground_)


# ------------------------------------------------------------------ places
def kitchen(c, key="hook", window=True):
    room(c, key)
    if window:
        quiet = PAL[key][2]
        block(c, 170, 170, 520, 500, quiet, 30)
        seg(c, 345, 170, 345, 500, PAL[key][0], 18)
        seg(c, 170, 335, 520, 335, PAL[key][0], 18)


def bathroom(c, key="wait"):
    room(c, key)
    block(c, 220, 160, 540, 600, PAL[key][2], 150)


def bedroom(c, key="write", moon=True):
    room(c, key)
    if moon:
        quiet = PAL[key][2]
        block(c, 150, 130, 470, 450, quiet, 40)
        fill(c, oval(330, 270, 62, 62), "#FFE9A3")
        fill(c, oval(358, 248, 54, 54), quiet)


def office(c, key="wedding", windows=True):
    room(c, key)
    if windows:
        for x in (220, 1340):
            block(c, x, 170, x + 360, 450, PAL[key][2], 26)


def elevator_doors(c, x=960, key="truth"):
    deep = PAL[key][3]
    block(c, x - 330, 220, x + 330, FLOOR, deep, 20)
    for x0 in (x - 305, x + 8):
        block(c, x0, 250, x0 + 297, FLOOR, PAL[key][2], 8)


def park(c, key="hobby", t=0.0):
    rect(c, -300, -300, W + 300, H + 300, "#CDEBFF")
    fill(c, oval(1640, 190, 80, 80), "#FFE27A")
    fill(c, smooth([(-300, 800), (360, 640), (960, 750), (1560, 630), (2300, 760), (2300, 1200), (-300, 1200)]), PAL[key][1])
    rect(c, -300, FLOOR, W + 300, H + 300, "#8CCB95")


def street(c, night=False, key="hobby"):
    sky, houses, ground_ = ("#2B2E5E", "#3D417A", "#1F2147") if night else ("#CDEBFF", "#A9D3F0", "#C7CAD9")
    rect(c, -300, -300, W + 300, H + 300, sky)
    for x, h in ((60, 330), (520, 420), (1240, 300), (1620, 400)):
        fill(c, poly([(x, FLOOR), (x, FLOOR - h), (x + 150, FLOOR - h - 110), (x + 300, FLOOR - h), (x + 300, FLOOR)]), houses)
    rect(c, -300, FLOOR, W + 300, H + 300, ground_)
    if night:
        fill(c, oval(1000, 170, 62, 62), "#FFF1B8")


def rain(c, t, n=60):
    rng = random.Random(11)
    for _ in range(n):
        x, y = rng.uniform(-100, W + 100), rng.uniform(0, H)
        y = (y + t * 1100) % (H + 100) - 50
        seg(c, x, y, x - 12, y + 44, "#BFE3FF", 6, 0.8)


def hallway(c, key="kiss", door=True, alarm=False, pulled=False, door_x=330):
    room(c, key)
    if door:
        block(c, door_x - 180, 190, door_x + 180, FLOOR, PAL[key][2], 20)
        fill(c, oval(door_x + 128, 520, 20, 20), "#FFD23F")
    if alarm:
        pull_station(c, 1640, 480, pulled)


def dining(c, key="romance", lights=True):
    if lights:
        room(c, key)
    else:
        room(c, "kiss")


def living_room(c, key="truth"):
    room(c, key)
    block(c, 220, 180, 460, 460, PAL[key][2], 26)


def alien_world(c, t=0.0):
    rect(c, -300, -300, W + 300, H + 300, "#46337A")
    rng = random.Random(5)
    for i in range(22):
        r = rng.uniform(3, 6)
        fill(c, oval(rng.uniform(0, W), rng.uniform(0, 600), r, r), "#FFF3B0", 0.45 + 0.55 * abs(math.sin(t * 1.7 + i)))
    fill(c, oval(260, 210, 100, 100), "#FFB86B")
    fill(c, smooth([(-300, 900), (420, 800), (980, 880), (1560, 790), (2300, 890), (2300, 1200), (-300, 1200)]), "#3FA89A")


def dream(c, key="wedding"):
    rect(c, -300, -300, W + 300, H + 300, PAL[key][0])
    for x, y, r in ((0, 0, 210), (250, -50, 150), (1920, 0, 220), (1670, -60, 150), (0, 1080, 230), (290, 1140, 170),
                    (1920, 1080, 240), (1620, 1140, 180)):
        fill(c, oval(x, y, r, r), WHITE)


def hideout(c):
    """Zorp's attic, reduced to a colour and a pinboard."""
    rect(c, -300, -300, W + 300, H + 300, "#4B3C80")
    block(c, 130, 200, 520, 520, "#5C4C94", 24)
    for x, y in ((220, 290), (330, 400), (430, 280)):
        block(c, x - 46, y - 50, x + 46, y + 56, "#D9D2F5", 8)
        fill(c, oval(x, y - 8, 22, 22), "#8F7FC4")


def paper(c):
    """A page of Zorp's notes: white, a few ruled lines."""
    studio(c)
    for y in (330, 450, 570, 690, 810):
        seg(c, 420, y + 26, 1500, y + 26, "#DCE8F5", 5)


def chalkboard(c):
    rect(c, -300, -300, W + 300, H + 300, "#2F5D54")


# ------------------------------------------------------------------ things the characters touch
def table(c, x, top, w=760, colour="#D79A5B", legs_to=1010):
    for s in (-1, 1):
        box(c, x + s * (w / 2 - 70) - 20, top, x + s * (w / 2 - 70) + 20, legs_to, "#B87C43", 10)
    box(c, x - w / 2, top, x + w / 2, top + 42, colour, 18, 8)


def chair_back(c, x, seat, colour="#B87C43"):
    for s in (-1, 1):
        box(c, x + s * 120 - 18, seat - 300, x + s * 120 + 18, 1000, colour, 14)
    box(c, x - 150, seat - 320, x + 150, seat - 240, colour, 24)


def desk(c, x, top, w=620):
    box(c, x - w / 2 + 30, top + 40, x - w / 2 + 70, 1010, "#AEB6CE", 8)
    box(c, x + w / 2 - 70, top + 40, x + w / 2 - 30, 1010, "#AEB6CE", 8)
    box(c, x - w / 2, top, x + w / 2, top + 40, "#D5DAEA", 12, 8)


def monitor(c, x, bottom, s=1.0):
    with moved(c, x, bottom, scale=s):
        box(c, -18, -50, 18, 0, "#7E86A3", 6)
        box(c, -70, -10, 70, 6, "#7E86A3", 8)
        box(c, -150, -250, 150, -46, "#4A4F6A", 16)
        block(c, -130, -230, 130, -66, "#BDE3FF", 8)


def stapler(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        box(c, -90, 6, 90, 34, "#3B3F55", 10, 8, INK)
        shape(c, smooth([(-92, -34), (40, -40), (96, -16), (84, 6), (-92, 0)]), "#F0414B", 9)
        seg(c, -66, -22, 30, -26, "#FF8A90", 9)


def running_shoes(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        soft_shadow(c, 0, 2, 150, 16)
        for dx, colour in ((-74, "#4FD0B0"), (72, "#3FBA9C")):
            shape(c, smooth([(dx - 70, -6), (dx - 66, -66), (dx - 24, -70), (dx + 4, -38), (dx + 66, -30), (dx + 76, -6), (dx, 2)]), colour, 9)
            seg(c, dx - 66, -12, dx + 70, -12, WHITE, 10)


def toast(c, x, y, s=1.0, curl=0.0, plate=True):
    with moved(c, x, y, scale=s):
        if plate:
            shape(c, oval(0, 8, 150, 34), "#FFFFFF", 8, EDGE)
        lift = curl * 46
        body = smooth([(-82, 0 - lift), (-88, -96), (-96, -132 - lift * 0.4), (-40, -158), (0, -146), (40, -158),
                       (96, -132 - lift * 0.4), (88, -96), (82, 0 - lift), (0, 8)])
        shape(c, body, "#B9833F" if curl else "#E9AE5C", 9)
        shape(c, smooth([(-62, -14 - lift * 0.8), (-68, -118), (0, -128), (68, -118), (62, -14 - lift * 0.8), (0, -6)]),
              "#D3A767" if curl else "#FFD99A", 0)
        if not curl:
            box(c, -22, -92, 26, -62, "#FFE87A", 8, 5)


def wall_clock(c, x, y, hour_deg, minute_deg, r=104):
    shape(c, oval(x, y, r, r), "#FFFFFF", 10, EDGE)
    for k in range(4):
        a = math.radians(k * 90)
        seg(c, x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72, x + math.cos(a) * r * 0.86, y + math.sin(a) * r * 0.86, EDGE, 8)
    for deg, length, width in ((hour_deg, 0.46, 13), (minute_deg, 0.72, 9)):
        a = math.radians(deg - 90)
        seg(c, x, y, x + math.cos(a) * r * length, y + math.sin(a) * r * length, INK, width)
    fill(c, oval(x, y, 10, 10), "#F0414B")


def smoke(c, x, y, t, s=1.0, colour="#8E8A9C", n=4):
    for i in range(n):
        phase = (t * 0.55 + i / n) % 1.0
        r = (30 + phase * 70) * s
        fill(c, oval(x + math.sin(phase * 7 + i) * 40 * s, y - phase * 320 * s, r, r * 0.86), colour, 0.7 * (1 - phase))


def steam(c, x, y, t, s=1.0):
    for dx in (-40, 40):
        wob = math.sin(t * 5 + dx) * 14
        line(c, cubic((x + dx * s, y), (x + (dx - 40 + wob) * s, y - 46 * s), (x + (dx + 36) * s, y - 84 * s), (x + (dx + wob) * s, y - 132 * s)), "#BFD2E6", 16 * s)


def flame(c, x, y, t, s=1.0):
    lean = math.sin(t * 13 + x) * 6
    glow(c, x, y - 30 * s, 90 * s, "#FFC864", 0.55)
    shape(c, smooth([(x, y), (x - 18 * s, y - 22 * s), (x + lean, y - 70 * s), (x + 18 * s, y - 22 * s)]), "#FF9A2E", 6 * s)
    fill(c, oval(x + lean * 0.3, y - 20 * s, 8 * s, 15 * s), "#FFEC7A")


def candle(c, x, y, t, h=130, s=1.0):
    """Origin at the base."""
    box(c, x - 40 * s, y - 14 * s, x + 40 * s, y + 6 * s, "#E8B64C", 8, 6)
    box(c, x - 20 * s, y - h * s, x + 20 * s, y - 10 * s, "#FFF3D6", 8, 6)
    seg(c, x, y - h * s, x, y - (h + 14) * s, INK, 5)
    flame(c, x, y - (h + 8) * s, t, s)


def pan(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        seg(c, 90, -10, 240, -40, INK, 34)
        shape(c, oval(0, 0, 124, 34), "#4A4F6A", 9)
        fill(c, oval(0, -6, 94, 20), "#2B2E42")


def stove(c, x, top):
    box(c, x - 210, top, x + 210, 1010, "#EDEFF7", 14, 8)
    box(c, x - 170, top + 100, x + 170, top + 300, "#4A4F6A", 18)


def lamp(c, x, y, on=True):
    """Origin at the base of the lamp."""
    if on:
        glow(c, x, y - 200, 220, "#FFD98A", 0.4)
    box(c, x - 60, y - 24, x + 60, y, "#6F5BA8", 10)
    seg(c, x, y - 24, x, y - 160, "#6F5BA8", 18)
    shape(c, poly([(x - 66, y - 270), (x + 66, y - 270), (x + 108, y - 150), (x - 108, y - 150)]), "#FFCF6B" if on else "#C9B8A0", 8)


def headboard(c, x=960):
    box(c, x - 560, 470, x + 560, 900, "#8E6A9E", 80, 9)
    for dx in (-260, 260):
        box(c, x + dx - 190, 640, x + dx + 190, 790, "#FFF8EC", 60, 8)


def blanket(c, x=960, top=760, colour="#5FA8E0", lump=0.0, lump_w=420):
    """The duvet across the bed; lump raises it where somebody hides."""
    path = skia.Path()
    path.moveTo(x - 640, top + 40)
    path.cubicTo(x - 420, top - 10, x - lump_w, top - lump * 1.3, x, top - lump * 1.34)
    path.cubicTo(x + lump_w, top - lump * 1.3, x + 420, top - 10, x + 640, top + 40)
    path.lineTo(x + 680, 1120)
    path.lineTo(x - 680, 1120)
    path.close()
    cel(c, path, colour, "#4488C4", (-40, -22), 11)


def sofa(c, x, back_only=False, front_only=False, colour="#58B8A6", dark="#3F9686"):
    if not front_only:
        box(c, x - 520, 470, x + 520, 830, colour, 90, 10, INK)
    if not back_only:
        box(c, x - 540, 790, x + 540, 960, colour, 60, 10, INK)
        for dx in (-560, 560):
            box(c, x + dx - 76, 660, x + dx + 76, 980, dark, 70, 10, INK)


def pull_station(c, x, y, pulled=False, s=1.0):
    with moved(c, x, y, scale=s):
        box(c, -74, -104, 74, 104, "#E8404D", 14, 9, INK)
        words(c, "FIRE", 0, -52, 40, WHITE, None, 0)
        box(c, -52, -30, 52, 78, "#A82430", 8, 5)
        drop = 34 if pulled else 0
        box(c, -44, -22 + drop, 44, 12 + drop, "#FFFFFF", 6, 6, INK)
        words(c, "PULL", 0, 5 + drop, 26, "#E8404D", None, 0)


def houseplant(c, x, y, s=1.0, pot="#E8764F"):
    """Origin at the bottom of the pot."""
    with moved(c, x, y, scale=s):
        soft_shadow(c, 0, 4, 100, 16)
        for tip, lean, colour in (((-120, -250), -60, "#4FAE72"), ((120, -270), 60, "#4FAE72"), ((-60, -340), -10, "#6BC784"),
                                  ((66, -352), 22, "#6BC784"), ((0, -300), 0, "#3F9862")):
            leaf = skia.Path()
            leaf.moveTo(0, -110)
            leaf.quadTo(lean - 50, (tip[1] - 110) / 2, tip[0], tip[1])
            leaf.quadTo(lean + 56, (tip[1] - 90) / 2, 0, -110)
            shape(c, leaf, colour, 7, EDGE)
        shape(c, poly([(-76, -124), (76, -124), (56, 0), (-56, 0)]), pot, 8, EDGE)
        box(c, -90, -146, 90, -112, pot, 10, 8)


def tree(c, x, y, s=1.0):
    """Origin at the foot of the trunk."""
    with moved(c, x, y, scale=s):
        soft_shadow(c, 0, 8, 220, 28)
        shape(c, smooth([(-96, 4), (-58, -80), (-52, -420), (52, -420), (60, -80), (100, 4), (0, -6)]), "#A9713F", 10)
        crown = [(-210, -520, 160), (0, -660, 220), (220, -520, 160), (-110, -440, 150), (120, -440, 150), (0, -500, 190)]
        merged(c, [("path", oval(cx, cy, r, r * 0.88)) for cx, cy, r in crown], "#4FAE72", 14)


def bird(c, x, y, s=1.0, hop=0):
    with moved(c, x, y - hop * 16, scale=s):
        shape(c, oval(0, -30, 46, 36), "#FF8A5C", 9)
        shape(c, oval(26, -62, 28, 26), "#FF8A5C", 8)
        shape(c, poly([(50, -66), (80, -58), (50, -50)]), "#FFD23F", 7)
        fill(c, oval(32, -68, 6, 7), INK)
        for dx in (-12, 14):
            seg(c, dx, 2, dx, 16 + hop * 6, INK, 6)


def mailbox(c, x, y):
    box(c, x - 14, y - 190, x + 14, y, "#8A5330", 6)
    shape(c, smooth([(x - 84, y - 190), (x - 82, y - 278), (x - 30, y - 312), (x + 60, y - 296), (x + 92, y - 240), (x + 88, y - 190)]), "#4C8DD6", 9)
    box(c, x + 74, y - 360, x + 94, y - 250, "#E8404D", 4, 6)
    box(c, x + 74, y - 360, x + 136, y - 322, "#E8404D", 4, 6)


def car(c, x, y, s=1.0, bounce=0):
    with moved(c, x, y - bounce, scale=s):
        soft_shadow(c, 0, 6 + bounce, 300, 30)
        shape(c, smooth([(-190, -190), (-130, -330), (110, -338), (200, -196), (0, -188)]), "#FF6F7D", 11)
        shape(c, smooth([(-150, -202), (-110, -300), (-16, -306), (-16, -200)]), "#BDE9FF", 8)
        shape(c, smooth([(14, -200), (14, -306), (96, -306), (160, -202)]), "#BDE9FF", 8)
        box(c, -300, -220, 300, -66, "#FF6F7D", 62, 11, INK)
        shape(c, oval(284, -156, 20, 28), "#FFF3A0", 7)
        for wx in (-180, 180):
            shape(c, oval(wx, -66, 74, 74), "#2B2E42", 10)
            shape(c, oval(wx, -66, 30, 30), "#CBD4E6", 8)
