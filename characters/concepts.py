"""Five alien concepts as parametric rigs. Origin is between the feet; a character is about 1000 units tall."""
import skia

from engine import face
from engine.ink import (INK, LINE, WHITE, cel, cubic, fill, font, gloss, line, merged, noodle, oval,
                        poly, quad, rrect, shape, smooth, taper, text)

# hand offset and elbow control, both relative to the shoulder; +x always points away from the body
ARMS = {
    "hip": dict(h=(52, 178), e=(180, 30), hand="mitten"),
    "up": dict(h=(165, -215), e=(205, 40), hand="point_up"),
    "present": dict(h=(215, -45), e=(100, 105), hand="open"),
    "down": dict(h=(80, 190), e=(125, 60), hand="mitten"),
    "panic": dict(h=(150, -255), e=(215, -25), hand="open"),
    "clip": dict(h=(30, 130), e=(160, 130), hand="mitten", front=True),
    "write": dict(h=(105, -60), e=(150, 125), hand="mitten"),
    "hold_mask": dict(h=(-225, 235), e=(60, 245), hand="mitten", front=True),
}
POSES = {
    "theory": ("hip", "up"),
    "evidence": ("down", "present"),
    "notes": ("clip", "write"),
    "panic": ("panic", "panic"),
    "stand": ("down", "down"),
    "cover": ("hold_mask", "panic"),
}
# Dr. Fizz's head is far wider than his body, so raised hands go out to the side instead of up.
FIZZ_ARMS = ARMS | {
    "hip": dict(h=(96, 158), e=(200, 20), hand="mitten"),
    "up": dict(h=(232, -12), e=(130, 150), hand="point_up"),
    "present": dict(h=(268, 32), e=(130, 150), hand="open"),
    "panic": dict(h=(238, -28), e=(150, 135), hand="open"),
    "write": dict(h=(205, 5), e=(120, 140), hand="mitten"),
}


# ---------------------------------------------------------------- shared parts
def ground(c, w=300):
    fill(c, oval(0, 4, w, 34), "#2A1E4A", 0.12)


def hand(c, x, y, kind, side, skin, r):
    parts = [("path", oval(x, y, r, r * 0.96))]
    if kind == "mitten":
        parts.append(("stroke", poly([(x - side * r * 0.35, y - r * 0.35), (x - side * r * 0.8, y - r * 1.05)], False), r * 0.7))
    elif kind == "point_up":
        parts.append(("stroke", poly([(x + side * r * 0.1, y - r * 0.3), (x + side * r * 0.2, y - r * 2.05)], False), r * 0.74))
    elif kind == "open":
        for dx, dy in ((0.35, -1.7), (1.25, -1.25), (1.7, -0.35)):
            parts.append(("stroke", poly([(x, y), (x + side * r * dx, y + r * dy)], False), r * 0.62))
    merged(c, parts, skin)


def arms(c, pose, shoulders, sleeve, skin, front, thick=44, r=40, spec=ARMS):
    """Draw whichever arms of the pose belong to this layer. Returns the two hand positions."""
    hands = []
    for side, kind, (sx, sy) in zip((-1, 1), POSES[pose], shoulders):
        a = spec[kind]
        h = (sx + side * a["h"][0], sy + a["h"][1])
        hands.append(h)
        if a.get("front", False) == front:
            noodle(c, (sx, sy), (sx + side * a["e"][0], sy + a["e"][1]), h, thick, sleeve)
            hand(c, h[0], h[1], a["hand"], side, skin, r)
    return hands


def clipboard(c, x, y):
    c.save()
    c.translate(x, y)
    c.rotate(-8)
    shape(c, rrect(40, -10, 180, 225, 22), "#C18B52")
    shape(c, rrect(40, 4, 146, 184, 8), WHITE, 10)
    shape(c, rrect(40, -118, 86, 40, 12), "#AEB7C8", 14)
    line(c, oval(18, -48, 20, 20), INK, 8)  # his field sketch of a "human"
    line(c, poly([(18, -28), (18, 14), (2, 42)], False), INK, 8)
    line(c, poly([(18, 14), (34, 42)], False), INK, 8)
    line(c, poly([(-8, -12), (18, -2), (44, -24)], False), INK, 8)
    f = font("segoeprb.ttf", 62)
    text(c, "?!", 76, -4, f, "#E5484D")
    for i, w in enumerate((100, 80)):
        line(c, poly([(-14, 60 + i * 24), (-14 + w, 58 + i * 24)], False), "#8890A6", 8)
    c.restore()


def pencil(c, x, y):
    c.save()
    c.translate(x, y)
    c.rotate(38)
    shape(c, rrect(0, -48, 32, 130, 6), "#FFD23F", 14)
    shape(c, poly([(-16, 17), (16, 17), (0, 52)]), "#F2C9A0", 14)
    fill(c, poly([(-7, 36), (7, 36), (0, 52)]), INK)
    shape(c, rrect(0, -116, 32, 26, 8), "#FF7B8E", 14)
    c.restore()


def props(c, pose, hands, skin, r=40):
    if pose != "notes":
        return
    (lx, ly), (rx, ry) = hands
    clipboard(c, lx - 10, ly - 20)
    hand(c, lx - 55, ly + 20, "mitten", -1, skin, r * 0.9)
    pencil(c, rx, ry - 6)
    hand(c, rx, ry + 8, "mitten", 1, skin, r * 0.85)


def legs(c, x_top, y_top, x_foot, skin, shoe=None, thick=46):
    for s in (-1, 1):
        noodle(c, (s * x_top, y_top), (s * (x_top + 6), (y_top - 30) / 2), (s * x_foot, -34), thick, skin)
        merged(c, [("path", oval(s * (x_foot + 24), -24, 66, 34))], shoe or skin)


def zigzags(c, spots, hex_="#FFC933"):
    for x, y, s in spots:
        p = poly([(x, y), (x + 26 * s, y - 30), (x + 18 * s, y - 36), (x + 52 * s, y - 70)], False)
        line(c, p, INK, 30)
        line(c, p, hex_, 14)


# ---------------------------------------------------------------- 1. NORM
def norm(c, pose="theory", expr="smug", disguise=True):
    skin, shade, light = "#A88FF8", "#8668DE", "#CDBDFF"
    sh = ((-232, -405), (232, -405))
    ground(c, 290)
    arms(c, pose, sh, skin, skin, front=False)
    legs(c, 90, -190, 108, skin)
    state = {"proud": "idea", "shock": "zap", "confused": "question", "worried": "droop"}.get(expr, "on")

    tip = (212, -822) if state == "droop" else (60, -940)
    ctrl = (130, -935) if state == "droop" else (-30, -895)
    noodle(c, (6, -786), ctrl, tip, 22, skin, 18)
    if state == "idea":
        for ang in range(-170, 11, 36):
            from engine.ink import polar
            line(c, poly([polar(*tip, 86, ang), polar(*tip, 128, ang)], False), "#FFB52E", 18)
    bulb = oval(tip[0], tip[1], 62, 62)
    cel(c, bulb, "#C8C2A8" if state == "droop" else "#FFE55C", "#A8A18A" if state == "droop" else "#FFC02E", (-18, -20))
    gloss(c, tip[0] - 24, tip[1] - 26, 16, 10)
    if state in ("question", "idea"):
        text(c, "?" if state == "question" else "!", tip[0], tip[1] + 34, font("ARLRDBD.TTF", 100), INK)
    if state == "zap":
        zigzags(c, [(tip[0] + 74, tip[1] + 6, 1), (tip[0] - 74, tip[1] + 6, -1)])

    body = smooth([(0, -800), (150, -778), (242, -690), (268, -560), (248, -420), (238, -318), (188, -186),
                   (0, -138), (-190, -188), (-244, -330), (-250, -430), (-268, -566), (-240, -696), (-150, -778)])
    cel(c, body, skin, shade)
    gloss(c, -170, -708, 40, 20, -48, 0.55)
    for x, y, r in ((178, -712, 19), (214, -668, 11), (158, -744, 9)):
        fill(c, oval(x, y, r, r), light)

    face.blush(c, -182, -476)
    face.blush(c, 182, -476)
    p = face.PRESETS[expr]
    for s in (-1, 1):
        face.eye(c, s * 92, -578, 78, 92, p["eyes"], skin, s)
    face.brows(c, -96, 96, -690, 92, p["brows"])
    face.mouth(c, 0, -440, 118, p["mouth"])

    if disguise:
        c.save()
        c.translate(0, -285)
        c.rotate(-7)
        card = rrect(0, 0, 278, 180, 22)
        shape(c, card, WHITE, 16)
        c.save()
        c.clipPath(card, skia.ClipOp.kIntersect, True)
        fill(c, rrect(0, -62, 300, 74, 0), "#F0414B")
        c.restore()
        line(c, card, INK, 16)
        text(c, "HELLO", 0, -48, font("ARLRDBD.TTF", 46), WHITE)
        text(c, "i am a", 0, -29, font("segoeuib.ttf", 21), WHITE)
        text(c, "HUMAN", 0, 56, font("segoeprb.ttf", 62), INK)
        c.restore()

    hands = arms(c, pose, sh, skin, skin, front=True)
    props(c, pose, hands, skin)


# ---------------------------------------------------------------- 2. DR. FIZZ
def fizz(c, pose="theory", expr="smug", disguise=True):
    skin, shade = "#FFA3BD", "#F27B9C"
    coat, coat_shade = "#FCFBFF", "#D6D8EE"
    sh = ((-150, -378), (150, -378))
    ground(c, 270)
    merged(c, taper((110, -190), (330, -90), (430, -250), (335, -345), 56, 16), skin)
    arms(c, pose, sh, coat, skin, front=False, thick=52, spec=FIZZ_ARMS)
    legs(c, 74, -130, 86, skin, thick=44)

    lift = {"proud": -55, "shock": -70, "worried": 110, "confused": 20}.get(expr, 0)
    fronds = [((250, -760), (355, -830), (400, -850 + lift * 0.6), (440, -925 + lift)),
              ((285, -668), (390, -690), (445, -700 + lift * 0.6), (525, -700 + lift)),
              ((268, -580), (360, -560), (420, -520 + lift * 0.6), (488, -490 + lift))]
    for s in (-1, 1):
        for pts in fronds:
            p0, c1, c2, p1 = [(s * x, y) for x, y in pts]
            parts = taper(p0, c1, c2, p1, 40, 25)
            for t in (0.45, 0.68, 0.9):
                from engine.ink import bez
                x, y = bez(p0, c1, c2, p1, t)
                for off in (-30, 30):
                    parts.append(("path", oval(x + s * 6, y + off, 21, 21)))
            merged(c, parts, "#FF4F8B")
            line(c, cubic(p0, c1, c2, (p1[0] - s * 14, p1[1] + 6)), "#FF8FB5", 15)

    body = smooth([(0, -452), (122, -438), (172, -376), (198, -250), (218, -128), (0, -106),
                   (-218, -128), (-198, -250), (-172, -376), (-122, -438)])
    cel(c, body, coat, coat_shade, (-40, -26))
    chest = poly([(-66, -440), (66, -440), (0, -292)])
    shape(c, chest, skin, 14)
    for s in (-1, 1):
        shape(c, poly([(s * 66, -445), (s * 128, -400), (s * 94, -374), (s * 112, -348), (0, -286)]), coat, 14)
    line(c, poly([(0, -286), (0, -118)], False), INK, 12)
    for y in (-232, -170):
        fill(c, oval(32, y, 15, 15), INK)
    for x, hex_ in ((-118, "#F0414B"), (-84, "#3F7BE8")):
        shape(c, rrect(x, -270, 22, 74, 9), hex_, 12)
    shape(c, rrect(-102, -218, 96, 82, 14), coat, 14)

    head = smooth([(0, -852), (188, -836), (308, -744), (340, -622), (302, -502), (182, -434), (0, -414),
                   (-182, -434), (-302, -502), (-340, -622), (-308, -744), (-188, -836)])
    cel(c, head, skin, shade, (-40, -42))
    gloss(c, -228, -764, 52, 25, -38, 0.55)

    face.blush(c, -232, -532, 52, 30, "#FF3E72")
    face.blush(c, 232, -532, 52, 30, "#FF3E72")
    p = face.PRESETS[expr]
    for s in (-1, 1):
        face.eye(c, s * 150, -628, 54, 66, p["eyes"], skin, s)
    face.brows(c, -150, 150, -722, 74, p["brows"])
    face.mouth(c, 0, -532, 150, "cat" if p["mouth"] == "smile" else p["mouth"])
    for s in (-1, 1):
        fill(c, oval(s * 30, -590, 6, 8), "#B8486A")

    if disguise:
        slipped = expr in ("shock", "worried")
        c.save()
        if slipped:
            c.translate(105, -6)
            c.rotate(24, 0, -850)
        wig = smooth([(-182, -806), (-150, -884), (-52, -930), (70, -934), (166, -888), (196, -812),
                      (128, -806), (70, -846), (22, -800), (-34, -838), (-96, -792), (-128, -826)])
        cel(c, wig, "#8A5530", "#6B3F22", (-18, -28))
        line(c, quad((-52, -920), (-70, -872), (-96, -846)), "#F0C9A0", 11)
        for a, b, d in (((-30, -906), (52, -924), (130, -854)), ((-16, -880), (46, -884), (96, -842))):
            line(c, quad(a, b, d), "#B7793F", 12)
        c.restore()

    hands = arms(c, pose, sh, coat, skin, front=True, thick=52, spec=FIZZ_ARMS)
    props(c, pose, hands, skin)


# ---------------------------------------------------------------- 3. ZORP
def zorp(c, pose="theory", expr="smug", disguise=True):
    skin, shade = "#55DBCB", "#30B4AD"
    coat, coat_shade, coat_light = "#E3AE60", "#C28A3F", "#F0C57E"
    sleeve = coat if disguise else skin
    sh = ((-168, -362), (168, -362))
    ground(c, 290)
    arms(c, pose, sh, sleeve, skin, front=False, thick=54)
    legs(c, 70, -110, 80, skin, "#5A3D2B", 46)

    if disguise:
        body = smooth([(0, -428), (136, -416), (192, -348), (214, -216), (248, -104), (0, -78),
                       (-248, -104), (-214, -216), (-192, -348), (-136, -416)])
        cel(c, body, coat, coat_shade, (-44, -28))
        line(c, poly([(0, -330), (0, -82)], False), INK, 12)
        shape(c, rrect(0, -232, 402, 46, 18), "#8A5A2B", 16)
        shape(c, rrect(0, -232, 78, 62, 14), "#FFD23F", 14)
        shape(c, rrect(0, -232, 34, 26, 6), "#8A5A2B", 10)
        for x in (-52, 52):
            for y in (-306, -162):
                shape(c, oval(x, y, 19, 19), "#6E4522", 10)
    else:
        cel(c, oval(0, -260, 160, 185), skin, shade)

    head = smooth([(0, -662), (170, -650), (234, -576), (226, -476), (132, -414), (0, -398),
                   (-132, -414), (-226, -476), (-234, -576), (-170, -650)])
    cel(c, head, skin, shade)
    if disguise:
        for s in (-1, 1):
            cel(c, poly([(s * 190, -452), (s * 150, -318), (s * 20, -372), (s * 96, -404)]), coat_light, coat, (-8, -14))

    dome = skia.Path()
    dome.moveTo(-206, -630)
    dome.cubicTo(-258, -856, -142, -978, 0, -978)
    dome.cubicTo(142, -978, 258, -856, 206, -630)
    dome.close()
    fill(c, dome, "#CDEFFF", 0.75)
    state = {"proud": "idea", "shock": "zap", "confused": "question", "worried": "droop"}.get(expr, "on")
    brain = "#CFA6B8" if state == "droop" else "#FF8DB2"
    drop = 38 if state == "droop" else 0
    lobes = [(-88, -742, 64), (-34, -798, 72), (48, -800, 70), (104, -742, 60), (36, -718, 68), (-40, -712, 62)]
    merged(c, [("path", oval(x, y + drop, r, r * (0.8 if drop else 0.94))) for x, y, r in lobes], brain, 16)
    for a, b, d in (((-128, -752), (-86, -800), (-52, -756)), ((-54, -820), (-8, -846), (-14, -790)),
                    ((24, -836), (40, -786), (82, -806)), ((-76, -702), (-30, -750), (6, -712)),
                    ((52, -700), (60, -756), (120, -734))):
        line(c, quad((a[0], a[1] + drop), (b[0], b[1] + drop), (d[0], d[1] + drop)), "#D9557F", 13)
    line(c, dome, INK, LINE)
    line(c, cubic((-182, -700), (-206, -820), (-150, -912), (-60, -944)), WHITE, 22, 0.9)
    line(c, poly([(168, -706), (174, -740)], False), WHITE, 18, 0.9)
    if state == "zap":
        zigzags(c, [(216, -860, 1), (-216, -860, -1), (150, -960, 1)])
    if state in ("question", "idea"):
        shape(c, oval(150, -945, 70, 70), "#FFE55C")
        text(c, "?" if state == "question" else "!", 150, -908, font("ARLRDBD.TTF", 104), INK)
    shape(c, rrect(0, -648, 446, 42, 20), "#CBD4E6")
    for x in (-160, -54, 54, 160):
        fill(c, oval(x, -648, 10, 10), "#6E7791")

    face.blush(c, -166, -478, 40, 22)
    face.blush(c, 166, -478, 40, 22)
    p = face.PRESETS[expr]
    for s in (-1, 1):
        face.eye(c, s * 86, -516, 60, 62, p["eyes"], skin, s)
    face.brows(c, -90, 90, -568, 74, p["brows"])
    face.mouth(c, 0, -436, 96, p["mouth"])

    hands = arms(c, pose, sh, sleeve, skin, front=True, thick=54)
    props(c, pose, hands, skin)


# ---------------------------------------------------------------- 4. GARY
def gary(c, pose="theory", expr="smug", disguise=True):
    skin, shade, light = "#FFAC3F", "#EF8418", "#FFD08A"
    sh = ((-278, -345), (278, -345))
    ground(c, 320)
    arms(c, pose, sh, skin, skin, front=False)
    legs(c, 108, -150, 120, skin, thick=52)
    droop = expr == "worried"
    for s in (-1, 1):
        tip = (s * 245, -758) if droop else (s * 152, -892)
        noodle(c, (s * 86, -760), (s * (170 if droop else 88), -860), tip, 22, skin, 18)
        cel(c, oval(tip[0], tip[1], 38, 38), "#FF5C8A", "#DB3E6C", (-12, -14), 18)
    if expr == "shock":
        zigzags(c, [(208, -880, 1), (-208, -880, -1)])

    body = smooth([(0, -790), (150, -756), (238, -642), (268, -470), (306, -300), (298, -198), (208, -142),
                   (0, -126), (-208, -142), (-298, -198), (-306, -300), (-268, -470), (-238, -642), (-150, -756)])
    cel(c, body, skin, shade, (-40, -40))
    gloss(c, -176, -706, 46, 22, -50, 0.55)
    for x, y, r in ((-222, -232, 24), (-176, -194, 13), (230, -262, 17)):
        fill(c, oval(x, y, r, r), light)

    face.blush(c, -218, -352)
    face.blush(c, 218, -352)
    p = face.PRESETS[expr]
    face.eye(c, 0, -556, 146, 142, p["eyes"], skin, 1, iris="#19BBA8", pupil=0.68)
    if disguise:  # two-lens reading glasses, perched under his one eye
        for hex_, w in ((INK, 38), ("#8E2B43", 17)):
            line(c, quad((-30, -440), (0, -468), (30, -440)), hex_, w)
            for s in (-1, 1):
                line(c, poly([(s * 176, -448), (s * 272, -500)], False), hex_, w)
        for s in (-1, 1):
            lens = rrect(s * 104, -420, 150, 104, 44)
            fill(c, lens, "#CFEFFF", 0.42)
            line(c, lens, INK, 40)
            line(c, lens, "#8E2B43", 19)
            line(c, poly([(s * 104 - 46, -430), (s * 104 - 26, -454)], False), WHITE, 13, 0.95)
    face.brows(c, -78, 78, -726, 86, p["brows"])
    mouth_kind = p["mouth"]
    face.mouth(c, 0, -306, 142, mouth_kind)
    if mouth_kind in ("smile", "smirk", "frown"):
        y = {"smile": -282, "smirk": -284, "frown": -316}[mouth_kind]
        shape(c, poly([(14, y), (52, y - 4), (36, y + 40)]), WHITE, 13)

    if disguise:
        for s in (-1, 1):
            shape(c, poly([(0, -202), (s * 108, -250), (s * 114, -158)]), "#E8404D", 18)
        shape(c, rrect(0, -204, 54, 54, 18), "#C42B3C", 18)

    hands = arms(c, pose, sh, skin, skin, front=True)
    props(c, pose, hands, skin)


# ---------------------------------------------------------------- 5. PIBBLE
def paper_face(c, x, y, scale=1.0, tilt=0.0):
    """The 'human face' disguise: crayon on a paper plate, on a lolly stick."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(scale, scale)
    shape(c, rrect(0, 255, 52, 240, 24), "#E8BE7E", 18)
    plate = smooth([(0, -205), (118, -176), (188, -76), (192, 42), (132, 150), (0, 192),
                    (-134, 152), (-190, 46), (-188, -78), (-116, -178)])
    cel(c, plate, "#FFE7C4", "#F2CE9E", (-24, -28), 20)
    hair = skia.Path()
    hair.moveTo(-152, -92)
    for i in range(7):
        x0 = -152 + i * 44
        hair.cubicTo(x0 - 6, -232, x0 + 62, -214, x0 + 40, -122)
    line(c, hair, "#7A4A21", 17)
    line(c, oval(-72, -28, 26, 30), INK, 11)
    fill(c, oval(-68, -22, 10, 12), INK)
    line(c, oval(74, -44, 36, 38), INK, 11)
    fill(c, oval(72, -40, 11, 13), INK)
    line(c, poly([(4, -10), (-22, 52), (14, 56)], False), "#C97B4A", 12)
    line(c, cubic((-100, 82), (-60, 162), (62, 158), (108, 74)), "#E0393F", 20)
    for i in range(-3, 4):
        line(c, poly([(i * 26, 118 - abs(i) * 7), (i * 26 + 3, 142 - abs(i) * 9)], False), "#E0393F", 9)
    for s in (-1, 1):
        for k in range(3):
            line(c, poly([(s * 132 - 24 + k * 16, 52), (s * 132 - 6 + k * 16, 22)], False), "#FF6B81", 10)
    c.restore()


def pibble(c, pose="theory", expr="smug", disguise=True):
    skin, shade, light = "#6F88FF", "#4C63DE", "#B3C0FF"
    sh = ((-246, -455), (246, -455))
    covering = disguise and pose == "panic"  # a human is looking: mask up
    if covering:
        pose = "cover"
    ground(c, 360)

    def tentacle_arms(front):
        hands = []
        for side, kind, (sx, sy) in zip((-1, 1), POSES[pose], sh):
            a = ARMS[kind]
            h = (sx + side * a["h"][0], sy + a["h"][1])
            hands.append(h)
            if a.get("front", False) == front:
                e = (sx + side * a["e"][0], sy + a["e"][1])
                merged(c, taper((sx, sy), e, e, h, 36, 24), skin)
                if kind in ("up", "present", "panic"):
                    merged(c, taper(h, (h[0] + side * 12, h[1] - 52), (h[0] + side * 76, h[1] - 52),
                                    (h[0] + side * 58, h[1] - 6), 24, 11, 24), skin)
        return hands

    hands = tentacle_arms(False)
    legs_ = [((-150, -385), (-190, -190), (-250, -10), (-352, -88)),
             ((-66, -365), (-96, -200), (-20, -30), (-150, -36)),
             ((66, -365), (96, -200), (20, -30), (150, -36)),
             ((150, -385), (190, -190), (250, -10), (352, -88))]
    for pts in legs_:
        merged(c, taper(*pts, 52, 17), skin)
        from engine.ink import bez
        for t in (0.35, 0.52, 0.69):
            x, y = bez(*pts, t)
            fill(c, oval(x, y + 6, 12, 12), light)

    head = smooth([(0, -832), (166, -802), (262, -692), (286, -542), (256, -420), (166, -348), (0, -324),
                   (-166, -348), (-256, -420), (-286, -542), (-262, -692), (-166, -802)])
    cel(c, head, skin, shade, (-42, -42))
    gloss(c, -182, -738, 48, 24, -48, 0.55)
    for x, y, r in ((186, -716, 22), (222, -664, 13), (-228, -420, 14)):
        fill(c, oval(x, y, r, r), light)

    face.blush(c, -198, -455)
    face.blush(c, 198, -455)
    p = face.PRESETS[expr]
    third = {"smug": "open", "worried": "worried", "shock": "wide", "proud": "happy"}.get(expr, "open")
    face.eye(c, 0, -708, 52, 56, third, skin, 1)
    for s in (-1, 1):
        face.eye(c, s * 108, -546, 68, 78, p["eyes"], skin, s)
    face.brows(c, -112, 112, -640, 78, p["brows"])
    face.mouth(c, 0, -430, 104, p["mouth"])

    if covering:
        paper_face(c, -8, -478, 0.98, -7)
    hands = tentacle_arms(True)
    if covering:
        merged(c, [("path", oval(*hands[0], 40, 40))], skin)
    props(c, pose, hands, skin, 34)
    if disguise and pose in ("theory", "stand"):
        lx, ly = hands[0]
        paper_face(c, lx - 54, ly - 215, 0.74, -14)
        merged(c, [("path", oval(lx, ly, 36, 34))], skin)


CONCEPTS = [
    dict(key="norm", draw=norm, name="NORM", tint="#F3EEFF", accent="#8668DE",
         tag="The most normal alien on Earth. He has a name tag to prove it.",
         gag="His antenna bulb announces every theory: \"!\" when he is sure, \"?\" when a human does something new,\nand it wilts when the evidence disagrees with him.",
         head=(10, -672, 745)),
    dict(key="fizz", draw=fizz, name="DR. FIZZ", tint="#FFF0F4", accent="#E94B7F",
         tag="Axolotl-faced professor in a lab coat and a very human toupee.",
         gag="His frills puff up when he is certain and sag when he is not.\nThe toupee slides off whenever reality surprises him.",
         head=(0, -690, 880)),
    dict(key="zorp", draw=zorp, name="ZORP", tint="#EBFBF8", accent="#1F9F97",
         tag="Undercover detective. Believes the trench coat makes him invisible.",
         gag="His brain is on display: it sparks when he panics, flashes \"!\" for a discovery,\nand slumps when his theory collapses.",
         head=(10, -710, 700)),
    dict(key="gary", draw=gary, name="GARY", tint="#FFF5E6", accent="#DE7510",
         tag="One giant eye, two-lens reading glasses. He sees no problem with this.",
         gag="He peers over his two-lens glasses before every announcement, and they never help. His pink feelers droop when he is proven wrong.",
         head=(0, -590, 700)),
    dict(key="pibble", draw=pibble, name="PIBBLE", tint="#EEF1FF", accent="#4C63DE",
         tag="Three eyes, tentacles, and a flawless paper-plate human face.",
         gag="Raises his crayon face whenever a human is near. His third eye keeps its own opinion\nand reacts differently from the other two.",
         head=(0, -590, 700)),
]
