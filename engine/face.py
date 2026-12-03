"""Eyes, brows and mouths. Expressions are swapped between poses, never lip-synced."""
import skia

from .ink import INK, LINE, WHITE, cubic, fill, line, oval, poly, quad, shape

PRESETS = {
    "neutral": {"eyes": "open", "mouth": "smile", "brows": None},
    "smug": {"eyes": "smug", "mouth": "smirk", "brows": "cocky"},
    "shock": {"eyes": "wide", "mouth": "gasp", "brows": "up"},
    "confused": {"eyes": "side", "mouth": "wobble", "brows": "odd"},
    "proud": {"eyes": "happy", "mouth": "grin", "brows": None},
    "worried": {"eyes": "worried", "mouth": "frown", "brows": "sad"},
    "deadpan": {"eyes": "smug", "mouth": "flat", "brows": None},
    "determined": {"eyes": "determined", "mouth": "smirk", "brows": "angry"},
    "sly": {"eyes": "side", "mouth": "smirk", "brows": "cocky"},
    "love": {"eyes": "heart", "mouth": "grin", "brows": "up"},
    "doomed": {"eyes": "x", "mouth": "wobble", "brows": "sad"},
}


def heart(c, x, y, r, hex_, outline=14):
    p = skia.Path()
    p.moveTo(x, y + r)
    p.cubicTo(x - r * 1.6, y - r * 0.05, x - r * 0.8, y - r * 1.25, x, y - r * 0.42)
    p.cubicTo(x + r * 0.8, y - r * 1.25, x + r * 1.6, y - r * 0.05, x, y + r)
    p.close()
    fill(c, p, hex_)
    if outline:
        line(c, p, INK, outline)


def eye(c, cx, cy, rx, ry, mood, lid, side=1, iris=None, look=(0.0, 0.0), width=LINE, pupil=1.0):
    """side is -1 for the left eye, 1 for the right. lid is the skin colour used for eyelids."""
    if mood == "happy":
        line(c, quad((cx - rx * 0.85, cy + ry * 0.12), (cx, cy - ry * 0.85),
                     (cx + rx * 0.85, cy + ry * 0.12)), INK, width * 1.25)
        return
    if mood == "heart":
        heart(c, cx, cy, rx * 0.92, "#FF3F73")
        fill(c, oval(cx - rx * 0.4, cy - ry * 0.38, rx * 0.16, ry * 0.12, -30), WHITE)
        return
    if mood == "x":
        for dx in (-1, 1):
            line(c, poly([(cx - rx * 0.6 * dx, cy - ry * 0.5), (cx + rx * 0.6 * dx, cy + ry * 0.5)], False), INK, width * 1.2)
        return
    k = 1.12 if mood == "wide" else 1.0
    rx, ry = rx * k, ry * k
    white = oval(cx, cy, rx, ry)
    fill(c, white, WHITE)

    c.save()
    c.clipPath(white, skia.ClipOp.kIntersect, True)
    dx, dy = look
    if mood == "side":
        dx, dy = 0.75, -0.35
    px, py = cx + dx * rx * 0.34, cy + dy * ry * 0.34 + ry * 0.04
    pr = rx * pupil * {"wide": 0.27, "smug": 0.52, "worried": 0.6}.get(mood, 0.62)
    if iris:
        fill(c, oval(px, py, pr * 1.55, pr * 1.6), iris)
        line(c, oval(px, py, pr * 1.55, pr * 1.6), INK, width * 0.45)
    fill(c, oval(px, py, pr, pr * 1.08), INK)
    fill(c, oval(px + pr * 0.38, py - pr * 0.42, pr * 0.34, pr * 0.34), WHITE)
    fill(c, oval(px - pr * 0.36, py + pr * 0.45, pr * 0.15, pr * 0.15), WHITE)

    edge = None
    top = cy - ry * 1.3
    if mood == "smug":
        edge = (cy - ry * 0.10, cy - ry * 0.10)
    elif mood == "worried":  # lids slope down towards the outer corner
        inner, outer = cy - ry * 0.72, cy - ry * 0.12
        edge = (outer, inner) if side < 0 else (inner, outer)
    elif mood == "determined":
        inner, outer = cy - ry * 0.12, cy - ry * 0.68
        edge = (outer, inner) if side < 0 else (inner, outer)
    if edge:
        left, right = edge
        fill(c, poly([(cx - rx * 1.3, top), (cx + rx * 1.3, top),
                      (cx + rx * 1.3, right), (cx - rx * 1.3, left)]), lid)
        line(c, poly([(cx - rx * 1.3, left), (cx + rx * 1.3, right)], False), INK, width * 0.85)
    c.restore()
    line(c, white, INK, width * 0.8)


def brows(c, cx_l, cx_r, y, w, kind, width=LINE):
    if not kind:
        return
    shapes = {
        "cocky": ((-6, 10, 8), (-38, -52, -18)),
        "up": ((-24, -52, -28), (-28, -52, -24)),
        "odd": ((-40, -56, -26), (6, 0, 14)),
        "sad": ((8, -16, -36), (-36, -16, 8)),
        "angry": ((-36, -26, 4), (4, -26, -36)),
    }[kind]
    for cx, (a, m, b) in zip((cx_l, cx_r), shapes):
        line(c, quad((cx - w / 2, y + a), (cx, y + m), (cx + w / 2, y + b)), INK, width * 0.9)


def mouth(c, cx, cy, w, kind, width=LINE):
    h = w * 0.5
    if kind == "smile":
        line(c, quad((cx - w / 2, cy - h * 0.15), (cx, cy + h * 0.75), (cx + w / 2, cy - h * 0.15)), INK, width * 0.85)
    elif kind == "smirk":
        line(c, cubic((cx - w * 0.48, cy + h * 0.12), (cx - w * 0.15, cy + h * 0.4),
                      (cx + w * 0.3, cy + h * 0.3), (cx + w * 0.55, cy - h * 0.4)), INK, width * 0.85)
        line(c, quad((cx + w * 0.47, cy - h * 0.52), (cx + w * 0.62, cy - h * 0.38),
                     (cx + w * 0.64, cy - h * 0.18)), INK, width * 0.55)
    elif kind in ("grin", "gasp"):
        if kind == "grin":
            p = cubic((cx - w * 0.55, cy - h * 0.25), (cx - w * 0.45, cy + h * 1.15),
                      (cx + w * 0.45, cy + h * 1.15), (cx + w * 0.55, cy - h * 0.25))
            p.quadTo(cx, cy - h * 0.02, cx - w * 0.55, cy - h * 0.25)
            p.close()
        else:
            p = oval(cx, cy + h * 0.15, w * 0.22, h * 0.62)
        fill(c, p, "#5A1830")
        c.save()
        c.clipPath(p, skia.ClipOp.kIntersect, True)
        fill(c, oval(cx + w * 0.04, cy + h * 0.78, w * 0.3, h * 0.36), "#FF7B8E")
        c.restore()
        line(c, p, INK, width * 0.8)
    elif kind == "wobble":
        p = cubic((cx - w / 2, cy), (cx - w * 0.28, cy - h * 0.5), (cx - w * 0.14, cy + h * 0.45), (cx + w * 0.06, cy))
        p.cubicTo(cx + w * 0.2, cy - h * 0.35, cx + w * 0.36, cy - h * 0.1, cx + w / 2, cy + h * 0.18)
        line(c, p, INK, width * 0.8)
    elif kind == "flat":
        line(c, quad((cx - w * 0.36, cy + h * 0.1), (cx, cy + h * 0.02), (cx + w * 0.36, cy + h * 0.1)), INK, width * 0.85)
    elif kind == "frown":
        line(c, quad((cx - w * 0.4, cy + h * 0.35), (cx, cy - h * 0.4), (cx + w * 0.4, cy + h * 0.35)), INK, width * 0.85)
    elif kind == "cat":
        p = quad((cx - w / 2, cy - h * 0.1), (cx - w * 0.22, cy + h * 0.62), (cx, cy - h * 0.02))
        p.quadTo(cx + w * 0.22, cy + h * 0.62, cx + w / 2, cy - h * 0.1)
        line(c, p, INK, width * 0.85)
    else:
        raise ValueError(f"unknown mouth: {kind}")


def blush(c, cx, cy, rx=46, ry=26, hex_="#FF5C7A"):
    fill(c, oval(cx, cy, rx, ry), hex_, 0.38)
    for dx in (-18, 4, 26):
        line(c, poly([(cx + dx - 6, cy + 10), (cx + dx + 4, cy - 8)], False), hex_, 6, 0.7)
