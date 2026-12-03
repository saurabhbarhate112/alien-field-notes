"""Shot ingredients shared between sections."""
from contextlib import contextmanager

import skia

from characters import zorp as Z
from engine.ink import INK, WHITE, fill, line, oval, poly, rrect, shape
from video import sets, things
from video.sets import EDGE, box, seg, soft_shadow
from video.stage import H, W, ZORP, alien, camera, ease_back, ease_out, moved, person, popped, words

SMALL = 0.54  # presenter size: about half the frame height, like the reference mascot
FLOOR_P = 800


def presenter(c, b, pose, expr, since=None, x=1440, **kw):
    """Zorp small in the right third of a white screen; the left side holds at most one thing."""
    sets.studio(c)
    if b.blink() and expr in ("smug", "neutral", "worried", "confused", "sly", "deadpan"):
        expr = "proud" if expr == "smug" else expr
    kw.setdefault("mind", None)
    alien(c, x, FLOOR_P, SMALL, pose, expr, since, **kw)


def selfie(c, b, pose="stand", expr="proud", since=None, zoom=1.0, rec=True, backdrop=True, **kw):
    """Zorp talking into his own camera in the attic."""
    kw.setdefault("mind", "love" if expr == "love" else "on")
    with camera(c, zoom, 960, 560):
        if backdrop:
            sets.hideout(c)
        alien(c, 1010, 1250, 1.0, pose, expr, since, **kw)
    if rec:
        recording(c, b)


def recording(c, b):
    """Corner brackets, a blinking dot and where the video is going. Nothing else."""
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x, y = 56 + sx * (W - 112), 56 + sy * (H - 112)
        dx, dy = (1 if sx == 0 else -1), (1 if sy == 0 else -1)
        line(c, poly([(x + dx * 80, y), (x, y), (x, y + dy * 80)], False), WHITE, 12)
    if b.flip(1.6):
        fill(c, oval(118, 118, 17, 17), "#FF3B4E")
    words(c, "REC", 152, 136, 48, WHITE, None, 0, "left")
    words(c, "TO: DELULULAND", W - 100, 136, 48, WHITE, None, 0, "right")


@contextmanager
def alien_skin(skin, shade):
    """Other people from Delululand come in other colours."""
    old = Z.SKIN, Z.SKIN_SHADE
    Z.SKIN, Z.SKIN_SHADE = skin, shade
    try:
        yield dict(Z.OUTFITS["labcoat"], glove=skin)
    finally:
        Z.SKIN, Z.SKIN_SHADE = old


def folk(c, x, y, s, skin, shade, outfit, pose="stand", expr="neutral", since=None, mind=None):
    with alien_skin(skin, shade):
        chosen = dict(Z.OUTFITS[outfit], glove=skin) if isinstance(outfit, str) else dict(outfit, glove=skin)
        alien(c, x, y, s, pose, expr, since, outfit=chosen, mind=mind)


def big_screen(c, x, y, w, h, draw=None):
    box(c, x - w / 2 - 24, y - h / 2 - 24, x + w / 2 + 24, y + h / 2 + 24, "#3B3F55", 30, 12, INK)
    screen = box(c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, "#CDEBFF", 12, 6)
    if draw:
        c.save()
        c.clipPath(screen)
        draw()
        c.restore()


def popcorn(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        for dx, dy in ((-40, -96), (-6, -118), (32, -104), (52, -88), (-58, -80), (8, -90), (-24, -112)):
            shape(c, oval(dx, dy, 27, 24), "#FFF3B0", 7)
        shape(c, poly([(-70, -80), (70, -80), (52, 20), (-52, 20)]), "#FFFFFF", 9)
        for dx in (-40, 0, 40):
            shape(c, poly([(dx - 9, -76), (dx + 9, -76), (dx * 0.8 + 7, 16), (dx * 0.8 - 7, 16)]), "#E8404D", 0)


def kevin_head(c, x, y, s=0.4, expr="neutral", **style):
    """Just Kevin's head, for badges and flashbacks."""
    c.save()
    c.clipPath(oval(x, y, 330 * s, 330 * s), skia.ClipOp.kIntersect, True)
    fill(c, oval(x, y, 330 * s, 330 * s), "#DDF1FF")
    person(c, "kevin", x, y + 920 * s, s, "stand", expr, **style)
    c.restore()
    line(c, oval(x, y, 330 * s, 330 * s), INK, 11)


def meter(c, b, percent, before=None, label="KEVIN'S BRAIN", expr="neutral", who="kevin", **style):
    """The progress screen: white, a face and how much of its brain is left."""
    sets.studio(c)
    things.brain_meter(c, b, percent, before, label, y=700)
    if who == "zorp":
        popped(c, 960, 230, b.t - 0.05, zorp_head, 0, 0, expr)
    else:
        popped(c, 960, 230, b.t - 0.05, kevin_head, 0, 0, 0.52, expr, **style)


def zorp_head(c, x, y, expr="smug", r=172):
    c.save()
    c.clipPath(oval(x, y, r, r), skia.ClipOp.kIntersect, True)
    fill(c, oval(x, y, r, r), "#EDE6FF")
    alien(c, x, y + 270, 0.4, "stand", expr, mind="love" if expr == "love" else ("droop" if expr == "worried" else "on"))
    c.restore()
    line(c, oval(x, y, r, r), INK, 11)


# ------------------------------------------------------------------ people, placed by their heads
HEAD = {"kevin": 950, "jess": 780, "bald": 600, "tall": 1090, "mom": 735, "stranger": 900}


def closeup(c, who, x, y, s, pose="stand", expr="neutral", since=None, **kw):
    """A person placed by the middle of the face instead of the feet."""
    person(c, who, x, y + HEAD[who] * s, s, pose, expr, since, **kw)


DATE = {"wear": "shirt", "specs": True}  # Kevin's dressed-up look for the date night
