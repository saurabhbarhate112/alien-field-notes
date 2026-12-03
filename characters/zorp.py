"""Zorp, the chosen alien. Head, brain dome and face are fixed; only the outfit changes.

Origin is between the feet. Hats perch on top of the glass dome so the brain is always visible.
"""
import random

import skia

from characters.concepts import ARMS, POSES, ground, hand, props, zigzags
from characters.humans import soup
from engine import face
from engine.ink import (INK, LINE, WHITE, cel, cubic, fill, font, line, merged, noodle, oval, poly, quad,
                        rrect, shape, smooth, text)

SKIN, SKIN_SHADE = "#55DBCB", "#30B4AD"
SHOULDERS = ((-168, -362), (168, -362))
# hand offset and elbow control from the shoulder; +x points away from the body
ZORP_ARMS = ARMS | {
    "hip": dict(h=(98, 158), e=(196, 20), hand="mitten"),
    "side": dict(h=(215, -30), e=(105, 40), hand="point_side"),
    "forward": dict(h=(8, 92), e=(185, 10), hand="forward", front=True),
    "face": dict(h=(-118, -148), e=(130, 20), hand="open", front=True),
    "chin": dict(h=(-76, -2), e=(95, 170), hand="mitten", front=True),
    "hold": dict(h=(14, 128), e=(135, 100), hand="mitten", front=True),
    "salute": dict(h=(66, -228), e=(215, -40), hand="open", front=True),
    "wave": dict(h=(190, -200), e=(185, 40), hand="open"),
    "shrug": dict(h=(190, 52), e=(75, 150), hand="open"),
    "cheer": dict(h=(165, -238), e=(220, -10), hand="mitten"),
    "whisper": dict(h=(-34, -66), e=(165, 40), hand="open", front=True),
}
# (left arm, right arm). These are the show's whole gesture vocabulary.
ZORP_POSES = POSES | {
    "hips": ("hip", "hip"), "point_side": ("hip", "side"), "point_viewer": ("hip", "forward"),
    "facepalm": ("down", "face"), "think": ("hip", "chin"), "hold": ("hold", "hold"),
    "salute": ("down", "salute"), "wave": ("hip", "wave"), "shrug": ("shrug", "shrug"),
    "cheer": ("cheer", "cheer"), "whisper": ("hip", "whisper"),
}


# ---------------------------------------------------------------- shared garment pieces
def torso(c, base, shade, bottom=-130, hem=230):
    body = smooth([(0, -428), (136, -416), (192, -350), (212, -262), (hem, bottom - 24), (0, bottom),
                   (-hem, bottom - 24), (-212, -262), (-192, -350), (-136, -416)])
    cel(c, body, base, shade, (-44, -28))
    return body


def legs(c, colour, shoe, top=-200, thick=74, stripe=None):
    for s in (-1, 1):
        noodle(c, (s * 72, top), (s * 82, (top - 30) / 2), (s * 84, -38), thick, colour)
        merged(c, [("path", oval(s * 108, -28, 72, 38))], shoe)
        if stripe:
            line(c, quad((s * 62, -26), (s * 110, -2), (s * 162, -34)), stripe, 14)


def lapels(c, colour, bottom=-262, top_half=92):
    for s in (-1, 1):
        shape(c, poly([(s * top_half, -424), (s * 158, -392), (s * 114, -354), (s * 136, -326), (0, bottom)]), colour, 15)


def buttons(c, x, ys, colour="#2A2438"):
    for y in ys:
        shape(c, oval(x, y, 15, 15), colour, 9)


def heart(c, x, y, s, colour):
    p = skia.Path()
    p.moveTo(x, y + s)
    p.cubicTo(x - s * 1.6, y - s * 0.1, x - s * 0.7, y - s * 1.3, x, y - s * 0.4)
    p.cubicTo(x + s * 0.7, y - s * 1.3, x + s * 1.6, y - s * 0.1, x, y + s)
    p.close()
    fill(c, p, colour)


def tube(c, path, colour, width):
    line(c, path, INK, width + 16)
    line(c, path, colour, width)


# ---------------------------------------------------------------- outfits
# Each has: sleeve and glove colours, and layers drawn below the head, at the neck and on the dome.
def labcoat_body(c):
    legs(c, SKIN, SKIN, top=-140, thick=46)
    coat = smooth([(0, -428), (122, -418), (172, -368), (198, -250), (218, -128), (0, -106),
                   (-218, -128), (-198, -250), (-172, -368), (-122, -418)])
    cel(c, coat, "#FCFBFF", "#D6D8EE", (-40, -26))
    shape(c, poly([(-66, -428), (66, -428), (0, -292)]), SKIN, 14)
    for s in (-1, 1):
        shape(c, poly([(s * 66, -433), (s * 128, -396), (s * 94, -372), (s * 112, -348), (0, -286)]), "#FCFBFF", 14)
    line(c, poly([(0, -286), (0, -118)], False), INK, 12)
    buttons(c, 32, (-232, -170), INK)
    for x, colour in ((-118, "#F0414B"), (-84, "#3F7BE8")):
        shape(c, rrect(x, -262, 22, 68, 9), colour, 12)
    shape(c, rrect(-102, -214, 96, 80, 14), "#FCFBFF", 14)


def surgeon_body(c):
    legs(c, "#2F78C6", "#EAF0F8")
    torso(c, "#46A0EC", "#2C7CC9", -176, 214)
    shape(c, poly([(-74, -424), (74, -424), (0, -318)]), SKIN, 15)
    shape(c, rrect(-112, -250, 92, 72, 12), "#46A0EC", 13)
    shape(c, rrect(-128, -292, 18, 46, 8), "#FFD23F", 10)
    line(c, quad((-190, -196), (0, -174), (190, -196)), "#2C7CC9", 12)


def surgeon_neck(c):
    for s in (-1, 1):
        line(c, quad((s * 92, -352), (s * 170, -392), (s * 220, -462)), "#EAF6FF", 9)
    mask = smooth([(-98, -366), (0, -352), (98, -366), (88, -300), (0, -276), (-88, -300)])
    cel(c, mask, "#D8F0FD", "#AFD8F2", (-14, -18), 15)
    for y in (-338, -316):
        line(c, quad((-82, y - 6), (0, y + 8), (82, y - 6)), "#8FC2E4", 9)


def surgeon_hat(c):
    cap = smooth([(-168, -896), (-132, -985), (-30, -1032), (96, -1016), (160, -955), (170, -896),
                  (86, -928), (0, -938), (-86, -928)])
    cel(c, cap, "#7BDCB5", "#52BE95", (-24, -30))
    for x, y, s in ((-104, -962, 17), (-18, -992, 20), (70, -975, 16), (122, -932, 14), (22, -956, 12)):
        heart(c, x, y, s, "#FF5C86")
    line(c, quad((-162, -902), (0, -962), (166, -902)), INK, 12)


def professor_body(c):
    legs(c, "#5E4838", "#3A2A22")
    body = torso(c, "#A6845A", "#86673F", -160, 218)
    rng = random.Random(7)  # fixed seed: the tweed must not crawl between frames
    c.save()
    c.clipPath(body, skia.ClipOp.kIntersect, True)
    for _ in range(130):
        x, y = rng.uniform(-230, 230), rng.uniform(-420, -165)
        line(c, poly([(x, y), (x + 9, y - 9)], False), rng.choice(("#C9A97C", "#6F5233")), 6, 0.8)
    c.restore()
    line(c, body, INK, LINE)
    shape(c, poly([(-100, -424), (100, -424), (72, -166), (-72, -166)]), "#F0AE3C", 14)
    shape(c, poly([(-52, -424), (52, -424), (0, -288)]), WHITE, 12)
    lapels(c, "#A6845A", -236, 100)
    buttons(c, 0, (-205,), "#6F5233")


def professor_neck(c):
    for s in (-1, 1):
        shape(c, poly([(0, -374), (s * 86, -406), (s * 90, -340)]), "#E8404D", 15)
    shape(c, rrect(0, -374, 42, 40, 13), "#C42B3C", 15)


def professor_hat(c):
    band = smooth([(-138, -916), (-110, -962), (0, -978), (110, -962), (138, -916), (0, -938)])
    cel(c, band, "#3A3558", "#292542", (-16, -20))
    board = poly([(-212, -990), (-8, -1058), (212, -994), (4, -928)])
    cel(c, board, "#453F68", "#312C4F", (-20, -22))
    tube(c, cubic((0, -992), (80, -1000), (150, -996), (176, -962)), "#FFD23F", 9)
    tube(c, poly([(176, -962), (184, -892)], False), "#FFD23F", 9)
    shape(c, poly([(170, -902), (200, -902), (212, -836), (160, -836)]), "#FFD23F", 13)
    shape(c, oval(0, -992, 20, 13), "#FFD23F", 11)


def explorer_body(c):
    legs(c, SKIN, "#7A5233", top=-170, thick=56)
    for s in (-1, 1):
        shape(c, poly([(s * 4, -228), (s * 150, -228), (s * 132, -112), (s * 34, -112)]), "#9A8452", 18)
    torso(c, "#E0CA92", "#C2AA6E", -182, 210)
    for s in (-1, 1):
        vest = poly([(s * 62, -420), (s * 148, -408), (s * 200, -340), (s * 208, -204), (s * 44, -192)])
        cel(c, vest, "#8C9C5C", "#71804A", (-14, -16), 17)
        for y in (-292, -228):
            shape(c, rrect(s * 134, y, 82, 50, 10), "#9FB06C", 12)
            line(c, poly([(s * 96, y - 12), (s * 172, y - 12)], False), INK, 9)
            fill(c, oval(s * 134, y - 4, 8, 8), "#5C4326")
    line(c, poly([(0, -420), (0, -190)], False), INK, 10)


def explorer_neck(c):
    shape(c, poly([(-118, -408), (118, -408), (0, -318)]), "#EE6A45", 16)
    for s in (-1, 1):
        tube(c, quad((s * 140, -404), (s * 110, -320), (s * 56, -292)), "#5C4326", 12)
    shape(c, rrect(0, -270, 60, 34, 10), "#3B3F55", 14)
    for s in (-1, 1):
        shape(c, rrect(s * 52, -262, 76, 96, 24), "#4A4F6A", 16)
        shape(c, oval(s * 52, -222, 34, 28), "#9FE3FF", 13)
        fill(c, oval(s * 52 - 10, -232, 9, 7), WHITE)


def explorer_hat(c):
    crown = smooth([(-132, -930), (-108, -1018), (0, -1062), (108, -1018), (132, -930), (0, -950)])
    brim = oval(0, -928, 224, 40)
    cel(c, brim, "#E8D6A2", "#C9B276", (-18, -14))
    cel(c, crown, "#E8D6A2", "#C9B276", (-26, -26))
    line(c, quad((-128, -952), (0, -976), (128, -952)), "#7A5233", 30)
    shape(c, oval(0, -1058, 24, 14), "#C9B276", 11)


def hoodie_back(c):
    hood = smooth([(-252, -428), (-282, -540), (-232, -604), (0, -590), (232, -604), (282, -540),
                   (252, -428), (150, -372), (-150, -372)])
    cel(c, hood, "#DD5148", "#B93C37", (-22, -24))


def hoodie_body(c):
    legs(c, "#4E74C2", "#F4F5FA", stripe="#F0414B")
    torso(c, "#FA7263", "#DA4C42", -168, 224)
    shape(c, poly([(-118, -262), (118, -262), (158, -192), (-158, -192)]), "#FA7263", 14)
    line(c, quad((-196, -184), (0, -164), (196, -184)), "#C2403A", 13)
    text(c, "100% HUMAN", 0, -274, font("ARLRDBD.TTF", 44), WHITE)


def hoodie_neck(c):
    line(c, cubic((-140, -408), (-70, -356), (70, -356), (140, -408)), INK, 50)
    line(c, cubic((-140, -408), (-70, -356), (70, -356), (140, -408)), "#FF8B7C", 24)
    for s in (-1, 1):
        tube(c, quad((s * 56, -378), (s * 66, -352), (s * 62, -338)), "#FFF2E4", 10)
        shape(c, rrect(s * 62, -330, 18, 30, 7), "#C9D2E3", 9)


def hoodie_hat(c):
    cap = smooth([(-166, -898), (-128, -992), (0, -1034), (128, -992), (166, -898), (0, -932)])
    cel(c, cap, "#46568C", "#34406B", (-24, -28))
    line(c, quad((-158, -908), (0, -958), (158, -908)), INK, 66)
    line(c, quad((-158, -908), (0, -958), (158, -908)), "#5C6EAC", 40)
    for x in range(-120, 121, 40):
        y = -933 + abs(x) ** 2 / 560
        line(c, poly([(x, y - 12), (x, y + 12)], False), "#46568C", 8)
    merged(c, [("path", oval(x, y, 24, 24)) for x, y in ((-18, -1044), (18, -1046), (0, -1066))], "#FFF2E4", 16)


def suit_body(c):
    legs(c, "#35436E", "#231F30")
    torso(c, "#43548A", "#2F3C66", -160, 218)
    shape(c, poly([(-92, -424), (92, -424), (0, -226)]), WHITE, 13)
    shape(c, poly([(-24, -390), (24, -390), (42, -262), (0, -222), (-42, -262)]), "#E8404D", 13)
    lapels(c, "#43548A", -222)
    buttons(c, 0, (-192,), "#FFD23F")
    shape(c, poly([(98, -296), (124, -338), (160, -296)]), "#FFD23F", 12)
    line(c, poly([(90, -294), (170, -294)], False), INK, 14)


def suit_neck(c):
    shape(c, poly([(-30, -402), (30, -402), (22, -372), (-22, -372)]), "#C42B3C", 12)
    for s in (-1, 1):
        shape(c, poly([(s * 6, -404), (s * 96, -420), (s * 66, -364)]), WHITE, 13)


def suit_extra(c):
    tube(c, cubic((-134, -404), (-176, -300), (-150, -270), (-120, -250)), "#FFB52E", 9)
    shape(c, rrect(-120, -212, 112, 84, 12), WHITE, 13)
    fill(c, rrect(-120, -237, 112, 32, 8), "#F0414B")
    text(c, "VISITOR", -120, -227, font("ARLRDBD.TTF", 24), WHITE)
    text(c, "(human)", -120, -188, font("segoeprb.ttf", 24), INK)


def zorp_mom_body(c):
    legs(c, SKIN, "#FF9FC4", top=-140, thick=46)
    torso(c, "#FF8FB4", "#E4709A", -118, 224)
    apron = smooth([(-96, -372), (96, -372), (120, -296), (170, -130), (0, -106), (-170, -130), (-120, -296)])
    cel(c, apron, "#FFF6E6", "#F0DFC0", (-22, -18), 18)
    for x, y in ((-84, -300), (62, -262), (-30, -196), (104, -168), (-112, -160), (14, -330)):
        heart(c, x, y, 18, "#FF5C86")


def zorp_mom_neck(c):
    for i in range(-4, 5):
        shape(c, oval(i * 36, -392 + 44 - abs(i) ** 2 * 3.2, 19, 19), WHITE, 11)


def zorp_mom_extra(c):
    for s in (-1, 1):  # lashes and half-moon glasses
        for dx, dy in ((46, -56), (68, -34), (18, -68)):
            line(c, poly([(s * (86 + dx * 0.7), -516 + dy * 0.82), (s * (86 + dx), -516 + dy * 1.14)], False), INK, 15)
        rim = quad((s * 22, -486), (s * 86, -398), (s * 150, -486))
        rim.lineTo(s * 22, -486)
        line(c, rim, "#8E2B43", 17)


def zorp_mom_hat(c):
    for x, y, a in ((-150, -916, -38), (-60, -978, -12), (54, -980, 14), (146, -918, 40)):
        shape(c, rrect(x, y, 106, 68, 30, a), "#FF7FB0", 18)
        line(c, poly([(x - 22, y - 22), (x + 18, y + 24)], False), "#FFD0E2", 13)


MOM = dict(name="ZORP'S MOM", sleeve="#FF8FB4", glove=SKIN, body=zorp_mom_body, neck=zorp_mom_neck,
           extra=zorp_mom_extra, hat=zorp_mom_hat)


OUTFITS = {
    "labcoat": dict(name="LAB COAT", note="His everyday look", sleeve="#FCFBFF", glove=SKIN,
                    body=labcoat_body),
    "surgeon": dict(name="SURGEON", note="Scrubs, heart-print cap, lilac gloves", sleeve=SKIN, glove="#CBB8FF",
                    short="#46A0EC", body=surgeon_body, neck=surgeon_neck, hat=surgeon_hat),
    "professor": dict(name="PROFESSOR", note="Tweed, bow tie, graduation cap", sleeve="#A6845A", glove=SKIN,
                      patch="#6F4F30", body=professor_body, neck=professor_neck, hat=professor_hat),
    "explorer": dict(name="FIELD RESEARCHER", note="Observes humans in the wild", sleeve="#E0CA92", glove=SKIN,
                     body=explorer_body, neck=explorer_neck, hat=explorer_hat),
    "hoodie": dict(name="UNDERCOVER TEEN", note="Totally blending in", sleeve="#FA7263", glove=SKIN,
                   back=hoodie_back, body=hoodie_body, neck=hoodie_neck, hat=hoodie_hat),
    "suit": dict(name="OFFICE HUMAN", note="Suit, tie, visitor badge", sleeve="#43548A", glove=SKIN,
                 body=suit_body, neck=suit_neck, extra=suit_extra),
}


# ---------------------------------------------------------------- hands and held props
def zorp_hand(c, x, y, kind, side, skin, r=40):
    if kind == "point_side":
        merged(c, [("path", oval(x, y, r, r)),
                   ("stroke", poly([(x, y - 8), (x + side * r * 2.2, y - 14)], False), r * 0.72),
                   ("stroke", poly([(x - side * 6, y - r * 0.5), (x - side * 10, y - r * 1.2)], False), r * 0.6)], skin)
    elif kind == "forward":  # pointing at the viewer: a near, oversized fist with the fingertip end-on
        big = r * 2.15
        shape(c, rrect(x, y + big * 0.12, big * 2.05, big * 1.8, big * 0.8), skin, 24)
        for k in (-1, 0, 1):  # three curled fingers along the bottom
            shape(c, rrect(x + k * big * 0.56, y + big * 0.72, big * 0.56, big * 0.74, big * 0.28), skin, 18)
        shape(c, rrect(x - side * big * 0.92, y - big * 0.2, big * 0.52, big * 0.98, big * 0.26), skin, 18)
        tip = oval(x + side * big * 0.1, y - big * 0.28, big * 0.6, big * 0.64)
        fill(c, oval(x + side * big * 0.1, y - big * 0.12, big * 0.7, big * 0.7), "#30B4AD", 0.55)
        shape(c, tip, skin, 24)
        shape(c, rrect(x + side * big * 0.1, y - big * 0.4, big * 0.6, big * 0.54, big * 0.24), "#C8F7F0", 13)
    else:
        hand(c, x, y, kind, side, skin, r)


def diploma(c, x, y):
    shape(c, rrect(x, y, 330, 224, 18), "#FFF1CE", 18)
    line(c, rrect(x, y, 292, 188, 10), "#E0A93C", 9)
    text(c, "DOKTOR", x, y - 16, font("ARLRDBD.TTF", 56), INK)
    text(c, "of Humans (real)", x, y + 22, font("segoeprb.ttf", 28), INK)
    line(c, quad((x - 110, y + 62), (x - 70, y + 38), (x - 22, y + 62)), "#3F7BE8", 8)
    for dx in (-18, 18):
        shape(c, poly([(x + 96 + dx, y + 72), (x + 86 + dx * 2.2, y + 124), (x + 104 + dx, y + 112)]), "#E8404D", 9)
    shape(c, oval(x + 96, y + 70, 30, 30), "#E8404D", 11)


def camcorder(c, x, y):
    shape(c, rrect(x, y, 270, 158, 28), "#4A4F6A", 18)
    shape(c, rrect(x - 64, y - 100, 90, 46, 14), "#383C54", 15)
    shape(c, oval(x + 42, y, 66, 66), "#2B2E42", 16)
    shape(c, oval(x + 42, y, 40, 40), "#7FD6FF", 11)
    fill(c, oval(x + 28, y - 16, 12, 10), WHITE)
    fill(c, oval(x - 88, y - 38, 15, 15), "#FF3B4E")
    text(c, "REC", x - 70, y + 6, font("ARLRDBD.TTF", 28), WHITE)


def sign(c, x, y):
    shape(c, rrect(x, y, 380, 196, 22), "#FFF6D8", 20)
    text(c, "ALIEN", x, y - 12, font("ARLRDBD.TTF", 76), "#E8404D")
    text(c, "HERE", x, y + 66, font("ARLRDBD.TTF", 76), "#E8404D")


def soup_pot(c, x, y):
    c.save()
    c.translate(x, y)
    c.scale(0.92, 0.92)
    soup(c, 0, 0)
    c.restore()


PROPS = {"diploma": (diploma, (0, -214)), "camcorder": (camcorder, (0, -262)), "sign": (sign, (0, -258)),
         "soup": (soup_pot, (0, -226))}


# ---------------------------------------------------------------- the character
def arm_layer(c, pose, outfit, front):
    hands = []
    for side, kind, (sx, sy) in zip((-1, 1), ZORP_POSES[pose], SHOULDERS):
        a = ZORP_ARMS[kind]
        h = (sx + side * a["h"][0], sy + a["h"][1])
        e = (sx + side * a["e"][0], sy + a["e"][1])
        hands.append(h)
        if a.get("front", False) != front:
            continue

        def along(t):
            return tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2
                         for p0, p1, p2 in zip((sx, sy), e, h))

        noodle(c, (sx, sy), e, h, 54, outfit["sleeve"])
        if "short" in outfit:  # short sleeve over a bare arm
            (ax, ay), (bx, by) = along(0.18), along(0.28)
            length = max(1e-6, ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5)
            nx, ny = -(by - ay) / length, (bx - ax) / length
            shape(c, poly([(sx + nx * 34, sy + ny * 34), (bx + nx * 36, by + ny * 36),
                           (bx - nx * 36, by - ny * 36), (sx - nx * 34, sy - ny * 34)]), outfit["short"], 18)
        if "patch" in outfit:
            px, py = along(0.56)
            shape(c, oval(px, py, 27, 27), outfit["patch"], 9)
            line(c, oval(px, py, 15, 15), "#C9A97C", 5)
        zorp_hand(c, h[0], h[1], a["hand"], side, outfit["glove"])
    return hands


def brain(c, state):
    if state == "love":  # the infection: his brain turns into a heart
        face.heart(c, 0, -756, 128, "#FF4F86", 18)
        line(c, quad((-92, -800), (-66, -846), (-30, -826)), "#FF9DBB", 18)
        return
    colour = "#CFA6B8" if state == "droop" else "#FF8DB2"
    drop = 38 if state == "droop" else 0
    lobes = [(-88, -742, 64), (-34, -798, 72), (48, -800, 70), (104, -742, 60), (36, -718, 68), (-40, -712, 62)]
    merged(c, [("path", oval(x, y + drop, r, r * (0.8 if drop else 0.94))) for x, y, r in lobes], colour, 16)
    for a, b, d in (((-128, -752), (-86, -800), (-52, -756)), ((-54, -820), (-8, -846), (-14, -790)),
                    ((24, -836), (40, -786), (82, -806)), ((-76, -702), (-30, -750), (6, -712)),
                    ((52, -700), (60, -756), (120, -734))):
        line(c, quad((a[0], a[1] + drop), (b[0], b[1] + drop), (d[0], d[1] + drop)), "#D9557F", 13)


def head(c, expr, state):
    face_shape = smooth([(0, -662), (170, -650), (234, -576), (226, -476), (132, -414), (0, -398),
                         (-132, -414), (-226, -476), (-234, -576), (-170, -650)])
    cel(c, face_shape, SKIN, SKIN_SHADE)

    dome = skia.Path()
    dome.moveTo(-206, -630)
    dome.cubicTo(-258, -856, -142, -978, 0, -978)
    dome.cubicTo(142, -978, 258, -856, 206, -630)
    dome.close()
    fill(c, dome, "#CDEFFF", 0.75)
    brain(c, state)
    line(c, dome, INK, LINE)
    line(c, cubic((-182, -700), (-206, -820), (-150, -912), (-60, -944)), WHITE, 22, 0.9)
    line(c, poly([(168, -706), (174, -740)], False), WHITE, 18, 0.9)
    shape(c, rrect(0, -648, 446, 42, 20), "#CBD4E6")
    for x in (-160, -54, 54, 160):
        fill(c, oval(x, -648, 10, 10), "#6E7791")

    face.blush(c, -166, -474, 40, 22)
    face.blush(c, 166, -474, 40, 22)
    p = face.PRESETS[expr]
    for s in (-1, 1):
        face.eye(c, s * 86, -516, 60, 62, p["eyes"], SKIN, s)
    face.brows(c, -90, 90, -568, 74, p["brows"])
    face.mouth(c, 0, -436, 96, p["mouth"])


BRAIN_FOR = {"proud": "idea", "shock": "zap", "confused": "question", "worried": "droop",
             "doomed": "droop", "love": "love"}


def zorp(c, pose="theory", expr="smug", outfit="labcoat", mind=None, prop=None):
    """mind overrides the brain state that would normally follow the expression."""
    o = outfit if isinstance(outfit, dict) else OUTFITS[outfit]
    state = mind or BRAIN_FOR.get(expr, "on")
    ground(c, 290)
    if "back" in o:
        o["back"](c)
    arm_layer(c, pose, o, front=False)
    o["body"](c)
    head(c, expr, state)
    if "neck" in o:
        o["neck"](c)
    if "extra" in o:
        o["extra"](c)
    if "hat" in o:
        o["hat"](c)
    if state == "zap":
        zigzags(c, [(232, -842, 1), (-232, -842, -1)])
    if state == "love":
        for x, y, r in ((-282, -812, 34), (278, -900, 46), (306, -736, 24)):
            face.heart(c, x, y, r, "#FF4F86", 12)
    if state in ("question", "idea"):
        shape(c, oval(244, -884, 70, 70), "#FFE55C")
        text(c, "?" if state == "question" else "!", 244, -847, font("ARLRDBD.TTF", 104), INK)
    if prop:  # held things go under the hands that grip them
        draw, (x, y) = PROPS[prop]
        draw(c, x, y)
    hands = arm_layer(c, pose, o, front=True)
    props(c, pose, hands, o["glove"])
