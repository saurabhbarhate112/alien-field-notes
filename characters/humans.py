"""The humans: big silly shapes, one ridiculous feature each, googly eyes. They never speak aloud.

Origin is between the feet. Kevin is about 1250 units tall.
"""
import math

from engine import face
from engine.ink import (INK, WHITE, cel, cubic, fill, line, merged, noodle, oval, poly, quad, rrect, shape, smooth,
                        taper)

# hand position and elbow control, from the shoulder; +x points away from the body
ARMS = {
    "down": ((66, 250), (112, 90)),
    "phone": ((-70, 120), (130, 170)),
    "wave": ((190, -190), (200, 90)),
    "up": ((165, -300), (250, -20)),
    "belly": ((-60, 170), (170, 130)),
    "hair": ((-10, -250), (260, -60)),
    "point": ((240, -10), (110, 60)),
    "hold": ((-55, 90), (150, 120)),
    "thumb": ((110, -40), (150, 150)),
    "chin": ((-82, -116), (70, 110)),
    "fold": ((-176, 92), (96, 150)),
    "mouth": ((-108, -176), (120, 40)),
    "reach": ((40, 20), (110, 90)),
    "out": ((215, 55), (110, 110)),
}
POSES = {"stand": ("down", "down"), "phone": ("phone", "phone"), "wave": ("down", "wave"), "up": ("up", "up"),
         "laugh": ("belly", "belly"), "hair": ("down", "hair"), "point": ("down", "point"),
         "hold": ("hold", "hold"), "thumb": ("down", "thumb"), "chin": ("chin", "chin"), "fold": ("fold", "fold"),
         "mouth": ("down", "mouth"), "reach": ("reach", "reach"), "give": ("down", "out"), "offer": ("out", "out"),
         "carry": ("reach", "out")}
FRONT = {"phone", "belly", "hair", "hold", "thumb", "chin", "fold", "mouth", "reach", "out"}

# Per-shot extras, set by human(): outfit, skin tint and how far the face is turned (-1 left .. 1 right).
STYLE = {}
TINTS = {"pale": ("#EEF1F5", "#CBD3E0"), "red": ("#F07A6C", "#D4564C"), "purple": ("#B28AD8", "#8E66B8"),
         "green": ("#B9D98C", "#97BC68")}


def skin_of(skin, shade):
    return TINTS.get(STYLE.get("tint"), (skin, shade))


# ---------------------------------------------------------------- face parts
def googly(c, x, y, rx, ry, pupil, look=(0.0, 0.0), width=18):
    shape(c, oval(x, y, rx, ry), WHITE, width)
    px, py = x + look[0] * rx * 0.4, y + look[1] * ry * 0.4 + ry * 0.08
    fill(c, oval(px, py, pupil, pupil * 1.08), INK)
    fill(c, oval(px + pupil * 0.34, py - pupil * 0.34, pupil * 0.32, pupil * 0.32), WHITE)


def eyes(c, expr, spots, look):
    for n, (x, y, rx, ry) in enumerate(spots):
        if expr in ("happy", "laugh"):
            line(c, quad((x - rx * 0.75, y + 8), (x, y - ry * 0.75), (x + rx * 0.75, y + 8)), INK, 22)
        elif expr == "love":
            face.heart(c, x, y, rx * 0.95, "#FF3F73", 15)
        elif expr in ("cry", "sleep", "kiss"):
            line(c, quad((x - rx * 0.75, y - 10), (x, y + ry * 0.55), (x + rx * 0.75, y - 10)), INK, 22)
        elif expr == "wince":
            d = 1 if n == 0 else -1
            line(c, poly([(x - d * rx * 0.6, y - ry * 0.5), (x + d * rx * 0.4, y), (x - d * rx * 0.6, y + ry * 0.5)], False), INK, 24)
        elif expr == "angry":
            googly(c, x, y, rx * 0.92, ry * 0.62, rx * 0.22, (0.5 if n == 0 else -0.5, 0.1))
            d = 1 if n == 0 else -1
            line(c, poly([(x - d * rx * 1.15, y - ry * 0.95), (x + d * rx * 0.95, y - ry * 0.3)], False), INK, 34)
        elif expr == "shock":
            googly(c, x, y, rx * 1.18, ry * 1.18, rx * 0.16, look)
        elif expr == "blank":
            googly(c, x, y, rx, ry, rx * 0.17, look)
        else:  # slightly different directions make a face look silly
            drift = (0.35, 0.1) if n == 0 else (-0.1, -0.05)
            aim = (look[0] + drift[0], look[1] + drift[1]) if look == (0.0, 0.0) else look
            googly(c, x, y, rx, ry, rx * 0.34, aim)


def tears(c, spots):
    """Two streams running down the cheeks and splashing."""
    for s, (x, y, rx, ry) in zip((-1, 1), spots):
        stream = cubic((x + s * rx * 0.2, y + ry * 0.35), (x + s * rx * 1.5, y + ry * 0.5),
                       (x + s * rx * 2.1, y + ry * 2.2), (x + s * rx * 2.0, y + ry * 4.2))
        line(c, stream, INK, 48)
        line(c, stream, "#6FD3FF", 26)
        for dx, dy, r in ((1.6, 5.3, 22), (2.8, 4.9, 18), (3.0, 5.9, 14)):
            shape(c, oval(x + s * rx * dx, y + ry * dy, r, r * 1.25), "#6FD3FF", 12)


def mouth(c, expr, x, y, w, teeth=None):
    if expr == "kiss":
        for dy, rx, ry in ((-17, 40, 24), (19, 36, 22)):
            shape(c, oval(x + STYLE.get("turn", 0) * 30, y + dy, rx, ry), "#E8506E", 17)
        return
    kind = {"angry": "frown", "sleep": "smile", "wince": "wobble", "neutral": "smile", "happy": "smile", "laugh": "grin", "shock": "gasp", "blank": "flat",
            "love": "grin", "sad": "frown", "sweat": "wobble", "cry": "wail"}[expr]
    if kind == "wail":
        p = smooth([(x - w * 0.5, y + 4), (x, y - w * 0.2), (x + w * 0.5, y + 4), (x + w * 0.34, y + w * 0.5),
                    (x, y + w * 0.58), (x - w * 0.34, y + w * 0.5)])
        shape(c, p, "#5A1830", 18)
        fill(c, oval(x, y + w * 0.42, w * 0.24, w * 0.12), "#FF7B8E")
        return
    face.mouth(c, x, y, w * (1.35 if kind == "grin" else 1.0), kind, 21)
    if teeth == "buck" and kind in ("smile", "flat", "wobble", "grin"):
        top = y + {"smile": w * 0.17, "flat": w * 0.04, "wobble": -w * 0.02, "grin": -w * 0.06}[kind]
        for dx in (-23, 23):
            shape(c, rrect(x + dx, top + 30, 44, 58, 10), WHITE, 13)
    if teeth == "gap" and kind in ("smile", "grin"):
        for dx in (-30, 30):
            shape(c, rrect(x + dx, y + (w * 0.14 if kind == "smile" else w * 0.02), 40, 36, 8), WHITE, 11)


def blush(c, x, y):
    for s in (-1, 1):
        face.blush(c, s * x, y, 40, 22)


def sweat(c, x, y):
    shape(c, smooth([(x, y - 52), (x + 34, y + 14), (x, y + 46), (x - 34, y + 14)]), "#9EDDFF", 14)


# ---------------------------------------------------------------- body parts
def legs(c, top, spread_top, spread_foot, colour, thick, shoe, shoe_rx, shoe_ry, stripe=None, sock=None):
    for s in (-1, 1):
        noodle(c, (s * spread_top, top), (s * (spread_top + 12), top / 2), (s * spread_foot, -shoe_ry), thick, colour, 20)
        if sock:
            for i in range(3):
                line(c, poly([(s * spread_foot - thick / 2, -shoe_ry * 2 - 14 - i * 24),
                              (s * spread_foot + thick / 2, -shoe_ry * 2 - 14 - i * 24)], False), sock, 12)
        merged(c, [("path", oval(s * (spread_foot + shoe_rx * 0.35), -shoe_ry * 0.8, shoe_rx, shoe_ry))], shoe, 21)
        if stripe:
            x = s * (spread_foot + shoe_rx * 0.35)
            line(c, quad((x - shoe_rx * 0.7, -shoe_ry * 0.55), (x, -shoe_ry * 0.05), (x + shoe_rx * 0.7, -shoe_ry * 0.55)), stripe, 18)
            for dx in (-28, 4, 36):
                line(c, poly([(x + dx - 12, -shoe_ry * 1.45), (x + dx + 8, -shoe_ry * 1.1)], False), INK, 11)


def arms(c, pose, shoulder, sleeve, skin, front, thick=56, hand=40):
    hands = []
    for side, kind in zip((-1, 1), POSES[pose]):
        sx, sy = side * shoulder[0], shoulder[1]
        (hx, hy), (ex, ey) = ARMS[kind]
        h = (sx + side * hx, sy + hy)
        hands.append(h)
        if (kind in FRONT) != front:
            continue
        noodle(c, (sx, sy), (sx + side * ex, sy + ey), h, thick, sleeve, 20)
        parts = [("path", oval(h[0], h[1], hand, hand))]
        if kind == "thumb":
            parts.append(("stroke", poly([(h[0], h[1] - 20), (h[0] + side * 6, h[1] - hand * 1.9)], False), hand * 0.75))
        merged(c, parts, skin, 20)
    return hands


def phone(c, x, y, tilt=0.0, colour="#3B3F55"):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    shape(c, rrect(0, 0, 108, 176, 22), colour, 17)
    fill(c, rrect(0, -2, 80, 134, 10), "#BDE9FF")
    fill(c, oval(0, 74, 9, 9), "#9AA6C0")
    c.restore()


def holding(c, pose, hands, skin):
    if pose != "phone":
        return
    phone(c, 0, hands[0][1] - 26)
    for s, h in zip((-1, 1), hands):
        merged(c, [("path", oval(s * 56, h[1] + 4, 36, 36))], skin, 18)


def ground(c, w):
    fill(c, oval(0, 4, w, 30), "#2A1E4A", 0.12)


# ---------------------------------------------------------------- KEVIN: giant ears, giant nose, giant shoes
def kevin(c, pose, expr, look):
    skin, shade = skin_of("#F9C9A3", "#E9A981")
    top = "#F5B431"
    wear = STYLE.get("wear")
    top, top_shade = {"wedding": ("#2F3350", "#22253C"), "pajamas": ("#7FC4F0", "#5AA6D8"),
                      "towel": (skin, shade), "shirt": ("#EEF0FA", "#CDD2E8")}.get(wear, (top, "#D8961F"))
    hair, hair_shade = "#8A5330", "#6B3E22"
    sh = (128, -572)
    ground(c, 280)
    arms(c, pose, sh, top, skin, front=False, thick=70, hand=36)
    legs(c, -330, 52, 76, "#45598F", 40, "#F4F5FA", 118, 60, stripe="#F0414B", sock="#F0414B")
    noodle(c, (0, -630), (8, -672), (0, -724), 56, skin, 20)  # a very long neck
    hoodie = smooth([(0, -648), (118, -632), (168, -556), (196, -390), (210, -296), (0, -268),
                     (-210, -296), (-196, -390), (-168, -556), (-118, -632)])
    cel(c, hoodie, top, top_shade, (-34, -24), 22)
    if wear is None:
        shape(c, poly([(-100, -420), (100, -420), (138, -342), (-138, -342)]), top, 14)
        for s in (-1, 1):
            line(c, quad((s * 34, -632), (s * 52, -570), (s * 40, -500)), WHITE, 14)
            shape(c, rrect(s * 40, -494, 22, 34, 8), WHITE, 11)
    elif wear == "wedding":
        shape(c, poly([(-70, -638), (70, -638), (0, -420)]), WHITE, 14)
        for s in (-1, 1):
            shape(c, poly([(0, -604), (s * 70, -638), (s * 72, -570)]), "#E8404D", 15)
        shape(c, oval(0, -604, 20, 18), "#C42B3C", 13)
        shape(c, oval(104, -520, 30, 30), "#FF8FB1", 13)
    elif wear == "pajamas":
        line(c, poly([(0, -630), (0, -282)], False), INK, 11)
        for x, y in ((-120, -520), (-70, -420), (90, -500), (130, -380), (-130, -350), (60, -340), (40, -580)):
            fill(c, oval(x, y, 17, 17), WHITE)
    elif wear == "towel":
        towel = smooth([(-200, -420), (0, -398), (200, -420), (216, -292), (0, -266), (-216, -292)])
        cel(c, towel, "#FF8FA8", "#E46C88", (-26, -18), 20)
        line(c, poly([(60, -404), (96, -286)], False), WHITE, 22)
    elif wear == "shirt":
        shape(c, poly([(-26, -628), (26, -628), (42, -440), (0, -400), (-42, -440)]), "#4E74C2", 14)

    turn = STYLE.get("turn", 0)
    for s in (-1, 1):  # the ears
        cel(c, oval(s * 236, -912, 72, 84), skin, shade, (-12, -14), 22)
        line(c, quad((s * 216, -950), (s * 276, -920), (s * 230, -866)), shade, 18)
    head = smooth([(0, -1122), (158, -1098), (228, -980), (200, -842), (114, -730), (0, -700),
                   (-114, -730), (-200, -842), (-228, -980), (-158, -1098)])
    cel(c, head, skin, shade, (-30, -34), 23)
    curl = ((16, -1120), (20, -1290), (230, -1300), (160, -1180))
    merged(c, taper(*curl, 44, 15), hair, 20)  # one enormous cowlick
    mop = smooth([(-206, -996), (-190, -1086), (-100, -1142), (26, -1152), (146, -1116), (214, -1010),
                  (140, -1062), (66, -1034), (-14, -1072), (-92, -1032), (-146, -1060)])
    cel(c, mop, hair, hair_shade, (-14, -22), 21)

    c.save()  # the face slides across the head when he turns to someone
    c.translate(turn * 54, 0)
    spots = ((-76, -950, 62, 74), (80, -960, 70, 84))
    eyes(c, expr, spots, look)
    if expr not in ("love", "angry", "wince"):
        for s, tilt in ((-1, 14), (1, -26 if expr in ("shock", "love") else -8)):
            y = -1048 if s < 0 else -1062
            line(c, quad((s * 38, y + tilt * (s < 0)), (s * 84, y - 22), (s * 132, y - tilt * (s < 0))), hair_shade, 30)
    mouth(c, expr, 0, -764, 128, "buck")
    if STYLE.get("specs"):  # red frames, so they read as glasses and not as part of the eyes
        line(c, quad((-14, -958), (2, -984), (18, -962)), INK, 30)
        line(c, quad((-14, -958), (2, -984), (18, -962)), "#E8404D", 13)
        for s_, (x, y, rx, ry) in zip((-1, 1), spots):
            frame = rrect(x + s_ * 6, y, rx * 2 + 52, ry * 2 + 34, 44)
            line(c, frame, INK, 30)
            line(c, frame, "#E8404D", 13)
    cel(c, oval(0, -862, 58, 66), "#F5A184", "#E07D62", (-12, -14), 20)  # the nose
    fill(c, oval(-20, -884, 14, 18), WHITE, 0.6)
    if expr in ("love", "happy", "laugh"):
        blush(c, 146, -836)
    if expr == "sweat":
        sweat(c, 214, -1080)
    if expr == "cry":
        tears(c, spots)
    c.restore()
    if STYLE.get("band"):
        line(c, quad((-206, -1046), (0, -1100), (206, -1046)), INK, 74)
        line(c, quad((-206, -1046), (0, -1100), (206, -1046)), "#F0414B", 46)
    holding(c, pose, arms(c, pose, sh, top, skin, front=True, thick=70, hand=36), skin)


# ---------------------------------------------------------------- JESS: cloud hair, giant glasses, donuts
def donut(c, x, y, r):
    shape(c, oval(x, y, r, r), "#E8A85C", 17)
    shape(c, smooth([(x - r * 0.9, y - 4), (x - r * 0.4, y - r * 0.86), (x + r * 0.46, y - r * 0.82),
                     (x + r * 0.9, y), (x + r * 0.55, y + r * 0.34), (x + r * 0.2, y + r * 0.14),
                     (x - r * 0.24, y + r * 0.46), (x - r * 0.62, y + r * 0.14)]), "#FF84B4", 10)
    shape(c, oval(x, y, r * 0.3, r * 0.3), "#FFFFFF", 12)
    for dx, dy, colour in ((-0.5, -0.36, "#7FE3FF"), (0.1, -0.62, "#FFE35C"), (0.55, -0.24, "#7CF29A"), (-0.1, -0.5, WHITE)):
        line(c, poly([(x + dx * r, y + dy * r), (x + dx * r + 12, y + dy * r + 6)], False), colour, 10)


def jess(c, pose, expr, look):
    skin, shade = skin_of("#BD7B50", "#9E5F39")
    wear = STYLE.get("wear")
    top, top_shade = {"wedding": ("#FFFFFF", "#DCE0F2"), "blanket": ("#6FB8E8", "#4C97CC"),
                      "run": ("#4FD0B0", "#34AC8E")}.get(wear, ("#AB8DEB", "#8C6DCC"))
    hair = "#33223A"
    turn = STYLE.get("turn", 0)
    sh = (112, -508)
    ground(c, 250)
    puffs = ((-190, -1070, 150), (-40, -1150, 175), (130, -1130, 165), (255, -1010, 140), (-285, -930, 128),
             (290, -865, 112), (-295, -805, 100), (0, -990, 200))
    merged(c, [("path", oval(x, y, r, r)) for x, y, r in puffs], hair, 22)
    for x, y, r in puffs[:6]:
        line(c, quad((x - r * 0.5, y - r * 0.2), (x - r * 0.1, y - r * 0.72), (x + r * 0.42, y - r * 0.4)), "#5A4063", 17)
    c.save()  # a pencil she forgot in there
    c.translate(238, -1168)
    c.rotate(38)
    shape(c, rrect(0, 0, 44, 200, 8), "#FFD23F", 16)
    shape(c, poly([(-22, 100), (22, 100), (0, 144)]), "#F2C9A0", 14)
    shape(c, rrect(0, -112, 44, 34, 10), "#FF7B8E", 15)
    c.restore()

    arms(c, pose, sh, top, skin, front=False, thick=50, hand=34)
    legs(c, -290, 50, 66, "#3E365C", 38, "#FFD23F" if wear != "wedding" else "#FFFFFF", 82, 70)
    jumper = smooth([(0, -566), (106, -550), (156, -470), (178, -330), (170, -256), (0, -236),
                     (-170, -256), (-178, -330), (-156, -470), (-106, -550)])
    if wear == "wedding":
        gown = smooth([(0, -566), (106, -550), (156, -430), (240, -150), (0, -96), (-240, -150), (-156, -430), (-106, -550)])
        cel(c, gown, top, top_shade, (-34, -22), 22)
        for x, y in ((-90, -320), (60, -250), (-10, -400), (130, -170), (-160, -170)):
            face.heart(c, x, y, 18, "#FFB3C8", 0)
    elif wear == "blanket":
        wrap = smooth([(0, -590), (150, -556), (214, -430), (236, -150), (0, -120), (-236, -150), (-214, -430), (-150, -556)])
        cel(c, wrap, top, top_shade, (-34, -22), 22)
        line(c, quad((-150, -540), (20, -420), (60, -140)), INK, 18)
    else:
        cel(c, jumper, top, top_shade, (-30, -22), 22)
    cat = smooth([(-72, -420), (-62, -478), (-26, -442), (26, -442), (62, -478), (72, -420), (50, -358), (0, -340), (-50, -358)])
    if wear is None:
        shape(c, cat, "#FFF3E0", 14)
        for s in (-1, 1):
            fill(c, oval(s * 28, -402, 10, 13), INK)
        face.mouth(c, 0, -376, 44, "cat", 12)

    head = oval(0, -770, 198, 188)
    cel(c, head, skin, shade, (-28, -32), 23)
    fringe = smooth([(-190, -842), (-142, -952), (-20, -984), (130, -950), (192, -838), (118, -884), (60, -860),
                     (0, -902), (-72, -866), (-122, -892)])
    shape(c, fringe, hair, 20)
    for s in (-1, 1):
        donut(c, s * 220, -702, 56)
    if wear == "wedding":
        veil = smooth([(-210, -960), (0, -1040), (210, -960), (300, -640), (230, -620), (150, -900), (0, -940),
                       (-150, -900), (-230, -620), (-300, -640)])
        fill(c, veil, "#FFFFFF", 0.8)
        line(c, veil, INK, 16)
        for x in (-80, 0, 80):
            shape(c, oval(x, -990 + abs(x) * 0.25, 30, 30), "#FF8FB1", 13)

    c.save()
    c.translate(turn * 48, 0)
    spots = ((-96, -790, 66, 70), (96, -790, 66, 70))
    eyes(c, expr, spots, look)
    for s in (-1, 1):  # the glasses
        lens = oval(s * 100, -790, 102, 100)
        line(c, lens, INK, 40)
        line(c, lens, "#3F66C9", 18)
        line(c, quad((s * 100 - 62, -836), (s * 100 - 34, -872), (s * 100 + 2, -874)), WHITE, 12, 0.85)
    line(c, quad((-8, -806), (0, -822), (8, -806)), INK, 28)
    fill(c, oval(0, -716, 20, 15), shade)
    mouth(c, expr, 0, -668, 116, "gap")
    if STYLE.get("plaster"):
        for a in (24, -24):
            shape(c, rrect(4, -716, 92, 28, 10, a), "#F2C9A0", 11)
    if expr in ("love", "happy", "laugh"):
        blush(c, 150, -696)
    if expr == "sweat":
        sweat(c, 204, -934)
    if expr == "cry":
        tears(c, spots)
    c.restore()
    if STYLE.get("band"):
        line(c, quad((-196, -900), (0, -990), (196, -900)), INK, 66)
        line(c, quad((-196, -900), (0, -990), (196, -900)), "#F0414B", 40)
    holding(c, pose, arms(c, pose, sh, top, skin, front=True, thick=50, hand=34), skin)


# ---------------------------------------------------------------- MOM: curlers, apron, fluffy slippers
def mom(c, pose, expr, look):
    skin, shade, top = "#F6C3A0", "#E4A37D", "#58B8A6"
    sh = (170, -500)
    ground(c, 300)
    arms(c, pose, sh, top, skin, front=False, thick=62)
    legs(c, -230, 74, 90, skin, 44, "#FF9FC4", 96, 52)
    for s in (-1, 1):
        merged(c, [("path", oval(s * 122 + dx, -80, 26, 26)) for dx in (-30, 0, 30)], "#FFD5E6", 14)
    body = smooth([(0, -588), (140, -566), (222, -462), (262, -300), (222, -200), (0, -172),
                   (-222, -200), (-262, -300), (-222, -462), (-140, -566)])
    cel(c, body, top, "#3F9686", (-38, -28), 23)
    apron = smooth([(-92, -500), (92, -500), (112, -420), (168, -240), (0, -208), (-168, -240), (-112, -420)])
    cel(c, apron, "#FFF6E6", "#F0DFC0", (-22, -18), 18)
    for x, y in ((-70, -420), (54, -382), (-40, -300), (96, -278), (-110, -262), (20, -252), (40, -462)):
        for k in range(5):
            a = math.radians(72 * k)
            fill(c, oval(x + 15 * math.cos(a), y + 15 * math.sin(a), 11, 11), "#FF7B8E")
        fill(c, oval(x, y, 8, 8), "#FFD23F")

    merged(c, [("path", oval(x, y, r, r)) for x, y, r in ((-150, -790, 80), (150, -790, 80), (-110, -870, 84), (110, -870, 84), (0, -895, 92))], "#7B5A4C", 21)
    head = oval(0, -735, 176, 168)
    cel(c, head, skin, shade, (-26, -30), 23)
    for x, y, a in ((-132, -892, -34), (-52, -936, -10), (44, -938, 12), (128, -896, 32)):  # curlers
        roller = rrect(x, y, 96, 62, 28, a)
        shape(c, roller, "#FF7FB0", 17)
        c.save()
        c.clipPath(roller)
        for dx in (-22, 8, 38):
            line(c, poly([(x + dx - 14, y - 44), (x + dx + 6, y + 44)], False), "#FFD0E2", 11)
        c.restore()

    spots = ((-66, -756, 46, 50), (66, -756, 46, 50))
    eyes(c, expr, spots, look)
    for s in (-1, 1):  # half-moon glasses, to see better into your business
        p = quad((s * 20, -724), (s * 66, -664), (s * 122, -724))
        p.lineTo(s * 20, -724)
        line(c, p, INK, 17)
    shape(c, oval(0, -694, 30, 24), "#EE9C82", 14)
    mouth(c, expr, 0, -634, 104)
    blush(c, 128, -684)
    hands = arms(c, pose, sh, top, skin, front=True, thick=62)
    if pose == "hold":
        soup(c, 0, -396)
        for s, h in zip((-1, 1), hands):
            merged(c, [("path", oval(s * 158, -400, 40, 40))], skin, 19)


def soup(c, x, y):
    for dx in (-60, 10, 74):
        steam = quad((x + dx, y - 92), (x + dx - 46, y - 146), (x + dx + 8, y - 200))
        line(c, steam, "#AFC4D8", 22)
    for s in (-1, 1):
        line(c, oval(x + s * 162, y + 4, 34, 24), INK, 38)
    shape(c, rrect(x, y + 12, 300, 156, 46), "#E8574F", 21)
    shape(c, rrect(x, y - 66, 330, 40, 18), "#C7413B", 18)
    shape(c, oval(x, y - 96, 36, 22), "#FFD23F", 15)
    face.heart(c, x, y + 22, 38, "#FFF3E0", 12)


# ---------------------------------------------------------------- THE LADY: tower hair, cat sunglasses, no coat
def stranger(c, pose, expr, look):
    skin, shade, dress = "#EDB692", "#D9986F", "#FF6F7D"
    hair, hair_shade = "#F08A3C", "#CF6A22"
    sh = (104, -690)
    ground(c, 230)
    arms(c, pose, sh, skin, skin, front=False, thick=36, hand=32)
    legs(c, -440, 42, 56, skin, 30, "#3B3456", 66, 34)
    noodle(c, (0, -736), (-6, -782), (0, -830), 46, skin, 19)
    frock = smooth([(0, -754), (96, -738), (122, -660), (92, -560), (212, -420), (0, -392),
                    (-212, -420), (-92, -560), (-122, -660), (-96, -738)])
    cel(c, frock, dress, "#E04C60", (-28, -22), 22)
    c.save()
    c.clipPath(frock)
    for x, y in ((-60, -700), (44, -652), (-20, -590), (-110, -470), (10, -450), (112, -486), (60, -540), (-150, -430)):
        fill(c, oval(x, y, 19, 19), WHITE)
    c.restore()
    line(c, frock, INK, 22)

    tower = smooth([(-150, -900), (-196, -1060), (-150, -1200), (-190, -1310), (-92, -1420), (52, -1440),
                    (168, -1360), (140, -1230), (200, -1100), (150, -900), (0, -966)])
    cel(c, tower, hair, hair_shade, (-30, -26), 23)
    for a, b, d in (((-150, -1190), (0, -1130), (150, -1226)), ((-130, -1060), (10, -1010), (170, -1100)),
                    ((-140, -1310), (0, -1260), (130, -1350))):
        line(c, quad(a, b, d), hair_shade, 20)
    for s in (-1, 1):
        shape(c, poly([(104, -1384), (104 + s * 74, -1424), (104 + s * 74, -1338)]), "#7FD6FF", 15)
    shape(c, oval(104, -1382, 24, 24), "#47B6E8", 13)
    head = oval(0, -886, 136, 150)
    cel(c, head, skin, shade, (-22, -26), 23)
    shape(c, smooth([(-136, -930), (-70, -1024), (70, -1022), (136, -926), (40, -982), (-50, -980)]), hair, 19)
    for s in (-1, 1):
        lens = smooth([(s * 14, -928), (s * 80, -946), (s * 168, -978), (s * 140, -874), (s * 72, -856), (s * 20, -880)])
        shape(c, lens, "#2E2A44", 19)
        line(c, poly([(s * 50, -920), (s * 86, -932)], False), WHITE, 13, 0.85)
    line(c, quad((-16, -912), (0, -928), (16, -912)), INK, 17)
    shape(c, smooth([(-52, -800), (-18, -822), (0, -806), (18, -822), (52, -800), (0, -762)]), "#D6204E", 13)
    for s in (-1, 1):
        shape(c, oval(s * 138, -842, 22, 22), "#FFD23F", 13)
    hands = arms(c, pose, sh, skin, skin, front=True, thick=36, hand=32)
    bag_x, bag_y = sh[0] + 76, sh[1] + 296
    if pose in ("stand",):
        line(c, quad((bag_x - 50, bag_y - 6), (bag_x - 4, bag_y - 96), (bag_x + 42, bag_y - 6)), INK, 24)
        shape(c, rrect(bag_x, bag_y + 44, 150, 108, 26), "#7E5BD6", 18)
    return hands


# ---------------------------------------------------------------- friends and passers-by
def tall(c, pose, expr, look):
    skin, shade, top = "#E8B48C", "#D29469", "#7FB35A"
    sh = (82, -846)
    ground(c, 200)
    arms(c, pose, sh, top, skin, front=False, thick=36, hand=30)
    legs(c, -600, 34, 52, "#5B5470", 32, "#8A5A34", 86, 34)
    shirt = smooth([(0, -900), (82, -884), (98, -800), (86, -600), (0, -582), (-86, -600), (-98, -800), (-82, -884)])
    cel(c, shirt, top, "#628F41", (-22, -18), 21)
    shape(c, poly([(-22, -884), (22, -884), (36, -700), (0, -660), (-36, -700)]), "#F0414B", 14)
    noodle(c, (0, -890), (10, -930), (0, -968), 44, skin, 19)
    head = smooth([(0, -1250), (84, -1218), (110, -1100), (96, -990), (0, -940), (-96, -990), (-110, -1100), (-84, -1218)])
    cel(c, head, skin, shade, (-20, -24), 22)
    shape(c, rrect(0, -1250, 150, 28, 12), "#2E2A44", 16)  # a hat far too small
    shape(c, rrect(0, -1296, 82, 76, 20), "#2E2A44", 16)
    fill(c, rrect(0, -1270, 82, 18, 4), "#FFD23F")
    eyes(c, expr, ((-40, -1132, 34, 40), (40, -1132, 34, 40)), look)
    mouth(c, expr, 0, -992, 70)
    shape(c, smooth([(-18, -1110), (18, -1110), (46, -1038), (28, -1012), (-28, -1012), (-46, -1038)]), "#DE9670", 17)
    return arms(c, pose, sh, top, skin, front=True, thick=36, hand=30)


def bald(c, pose, expr, look):
    skin, shade, top = "#C99670", "#AC7A55", "#4C8DD6"
    sh = (150, -346)
    ground(c, 260)
    arms(c, pose, sh, top, skin, front=False, thick=52, hand=36)
    legs(c, -130, 66, 80, "#4A4560", 54, "#3A3F52", 82, 36)
    body = smooth([(0, -420), (130, -400), (200, -300), (210, -150), (0, -108), (-210, -150), (-200, -300), (-130, -400)])
    cel(c, body, top, "#376FB3", (-30, -22), 22)
    for s in (-1, 1):
        cel(c, oval(s * 224, -600, 46, 56), skin, shade, (-8, -10), 20)
    head = oval(0, -600, 232, 218)
    cel(c, head, skin, shade, (-32, -36), 23)
    fill(c, oval(-96, -752, 56, 28, -32), WHITE, 0.55)  # very shiny
    line(c, quad((6, -816), (-30, -912), (58, -922)), INK, 17)  # exactly one hair
    eyes(c, expr, ((-74, -636, 54, 58), (74, -636, 54, 58)), look)
    for s in (-1, 1):
        line(c, quad((s * 30, -722), (s * 76, -770), (s * 140, -716)), INK, 34)
    mouth(c, expr, 0, -490, 130)
    shape(c, oval(0, -556, 40, 34), "#BC8460", 17)
    return arms(c, pose, sh, top, skin, front=True, thick=52, hand=36)


CAST = {"kevin": kevin, "jess": jess, "mom": mom, "stranger": stranger, "tall": tall, "bald": bald}


def human(c, who="kevin", pose="stand", expr="neutral", look=(0.0, 0.0), **style):
    """style: wear=..., tint=..., turn=-1..1, band=True, plaster=True, specs=True."""
    STYLE.clear()
    STYLE.update(style)
    try:
        CAST[who](c, pose, expr, look)
    finally:
        STYLE.clear()


# ---------------------------------------------------------------- the goats
def goat(c, sock=True):
    """Origin between the hooves; about 560 wide. One of Jess's secret goats."""
    ground(c, 250)
    for x in (-140, -62, 52, 128):
        merged(c, [("path", rrect(x, -80, 50, 130, 20))], "#F4EEDF", 20)
        shape(c, rrect(x, -22, 60, 40, 14), "#5C4630", 16)
    merged(c, [("path", smooth([(-208, -250), (-262, -330), (-232, -338), (-180, -268)]))], "#F4EEDF", 20)
    cel(c, oval(-20, -200, 214, 130), "#FFF9EC", "#E2D8C2", (-32, -30), 22)
    merged(c, [("stroke", poly([(110, -250), (168, -356)], False), 96)], "#FFF9EC", 20)
    for s, tip in ((-1, (66, -560)), (1, (256, -566))):
        merged(c, taper((150 + s * 34, -450), (150 + s * 40, -540), (150 + s * 60, -570), tip, 26, 8), "#C9A978", 18)
        ear = smooth([(168 + s * 70, -452), (168 + s * 160, -462), (168 + s * 196, -412), (168 + s * 108, -398)])
        cel(c, ear, "#FFF1DE", "#E2CDB0", (-8, -8), 19)
    head = smooth([(166, -480), (258, -446), (268, -356), (232, -262), (166, -238), (102, -262), (68, -356), (76, -446)])
    cel(c, head, "#FFF9EC", "#E2D8C2", (-20, -22), 22)
    for s in (-1, 1):  # goat eyes: sideways pupils, one looking elsewhere
        x, y = 166 + s * 56, -398 - (8 if s > 0 else 0)
        shape(c, oval(x, y, 42, 44), "#FFD84A", 17)
        fill(c, rrect(x + (8 if s < 0 else -2), y + (6 if s < 0 else -8), 48, 18, 9), INK)
    cel(c, oval(166, -292, 84, 58), "#F7C7B8", "#E4A795", (-12, -12), 19)
    for s in (-1, 1):
        fill(c, oval(166 + s * 30, -310, 11, 14), INK)
    line(c, quad((122, -272), (166, -244), (214, -276)), INK, 15)
    shape(c, poly([(132, -238), (176, -240), (150, -170)]), "#E2D8C2", 16)
    if sock:
        shape(c, smooth([(196, -272), (262, -262), (272, -176), (318, -140), (296, -102), (224, -140), (214, -222)]), "#6FC3FF", 17)
        for y in (-240, -210):
            line(c, poly([(210, y), (264, y + 6)], False), WHITE, 13)
