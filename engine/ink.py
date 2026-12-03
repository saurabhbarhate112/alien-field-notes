"""Drawing primitives for the show's look: thick ink outlines, flat colour, one soft cel shadow."""
import math

import skia

INK = "#1B1420"
WHITE = "#FFFFFF"
LINE = 22  # outline width in character units (a character is about 1000 units tall)


def rgb(hex_, alpha=1.0):
    h = hex_.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(round(alpha * 255)))


def paint(hex_, alpha=1.0, width=None):
    """Fill paint, or round-capped stroke paint when a width is given."""
    p = skia.Paint(AntiAlias=True, Color=rgb(hex_, alpha))
    if width is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


# ---------------------------------------------------------------- paths
def smooth(points, closed=True):
    """Catmull-Rom spline through the points, as cubic Beziers."""
    n = len(points)
    path = skia.Path()
    path.moveTo(*points[0])
    last = n if closed else n - 1
    for i in range(last):
        p0 = points[(i - 1) % n] if (closed or i > 0) else points[i]
        p1 = points[i]
        p2 = points[(i + 1) % n]
        p3 = points[(i + 2) % n] if (closed or i + 2 < n) else p2
        path.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    if closed:
        path.close()
    return path


def poly(points, closed=True):
    path = skia.Path()
    path.moveTo(*points[0])
    for pt in points[1:]:
        path.lineTo(*pt)
    if closed:
        path.close()
    return path


def oval(cx, cy, rx, ry, rot=0.0):
    path = skia.Path()
    path.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    if rot:
        m = skia.Matrix()
        m.setRotate(rot, cx, cy)
        path.transform(m)
    return path


def rrect(cx, cy, w, h, r, rot=0.0):
    path = skia.Path()
    path.addRoundRect(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), r, r)
    if rot:
        m = skia.Matrix()
        m.setRotate(rot, cx, cy)
        path.transform(m)
    return path


def quad(p0, c, p1):
    path = skia.Path()
    path.moveTo(*p0)
    path.quadTo(c[0], c[1], p1[0], p1[1])
    return path


def cubic(p0, c1, c2, p1):
    path = skia.Path()
    path.moveTo(*p0)
    path.cubicTo(c1[0], c1[1], c2[0], c2[1], p1[0], p1[1])
    return path


def bez(p0, c1, c2, p1, t):
    u = 1 - t
    return tuple(u**3 * p0[i] + 3 * u * u * t * c1[i] + 3 * u * t * t * c2[i] + t**3 * p1[i]
                 for i in range(2))


# ---------------------------------------------------------------- painting
def fill(c, path, hex_, alpha=1.0):
    c.drawPath(path, paint(hex_, alpha))


def line(c, path, hex_=INK, width=LINE, alpha=1.0):
    c.drawPath(path, paint(hex_, alpha, width))


def shape(c, path, hex_, width=LINE, outline=INK):
    fill(c, path, hex_)
    if width:
        line(c, path, outline, width)


def cel(c, path, base, shade, offset=(-34, -40), width=LINE):
    """Flat base colour with a crescent of shadow along the lower right, then the outline."""
    c.save()
    c.clipPath(path, skia.ClipOp.kIntersect, True)
    fill(c, path, shade)
    c.translate(*offset)
    fill(c, path, base)
    c.restore()
    if width:
        line(c, path, INK, width)


def gloss(c, cx, cy, rx, ry, rot=-35, alpha=0.45):
    fill(c, oval(cx, cy, rx, ry, rot), WHITE, alpha)


def merged(c, parts, hex_, width=LINE):
    """Several shapes drawn as one silhouette. parts: ('path', p) or ('stroke', p, thickness)."""
    for part in parts:  # ink pass
        if part[0] == "path":
            line(c, part[1], INK, width * 1.7)
        else:
            line(c, part[1], INK, part[2] + width * 1.7)
    for part in parts:  # colour pass
        if part[0] == "path":
            fill(c, part[1], hex_)
        else:
            line(c, part[1], hex_, part[2])


def noodle(c, p0, ctrl, p1, thickness, hex_, width=LINE):
    merged(c, [("stroke", quad(p0, ctrl, p1), thickness)], hex_, width)


def taper(p0, c1, c2, p1, r0, r1, steps=48):
    """Parts for a tapered, curling limb: overlapping discs along a cubic."""
    out = []
    for i in range(steps + 1):
        t = i / steps
        x, y = bez(p0, c1, c2, p1, t)
        r = r0 + (r1 - r0) * t
        out.append(("path", oval(x, y, r, r)))
    return out


def text(c, string, x, y, font, hex_=INK, align="center", alpha=1.0):
    width = font.measureText(string)
    if align == "center":
        x -= width / 2
    elif align == "right":
        x -= width
    p = paint(hex_, alpha)  # a thin round-joined stroke softens the letters into rounded ones
    p.setStyle(skia.Paint.kStrokeAndFill_Style)
    p.setStrokeWidth(font.getSize() * 0.04)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawString(string, x, y, font, p)
    return width


# Arial Rounded comes with Office, which render machines do not have. Segoe UI ships with Windows itself.
SWAP = {"ARLRDBD.TTF": "segoeuib.ttf"}
_faces = {}


def font(file, size):
    file = SWAP.get(file, file)
    if file not in _faces:
        face = skia.Typeface.MakeFromFile(f"C:/Windows/Fonts/{file}")
        if face is None:
            raise FileNotFoundError(file)
        _faces[file] = face
    f = skia.Font(_faces[file], size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)
