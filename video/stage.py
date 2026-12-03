"""The camera, the actors and the timing helpers every shot uses.

Animation follows the character bible: held poses, hard swaps on the stressed word, a two-frame squash on the
swap, and a little life in between (blink, flicker, steam). Shot time is quantised to twelfths of a second.
"""
import math
from contextlib import contextmanager

import skia

from characters.humans import human
from characters.zorp import zorp
from engine.ink import INK, WHITE, font, paint
from video.cues import norm

W, H = 1920, 1080
FPS = 30
ZORP = 0.72  # Zorp's size next to a person


class Beat:
    """What a shot knows about the moment it is drawing."""

    def __init__(self, t, dur, start, line):
        self.t, self.dur, self.start, self.line = t, dur, start, line

    def when(self, word, nth=0):
        """Seconds into this shot at which the word is spoken."""
        if not isinstance(word, str):
            return float(word)
        hits = [w for w in self.line["words"] if norm(w[0]) == norm(word)]
        if not hits:
            raise KeyError(f"'{word}' is not spoken in: {' '.join(w[0] for w in self.line['words'])}")
        return hits[min(nth, len(hits) - 1)][1] - self.start

    def said(self, word, nth=0):
        return self.t >= self.when(word, nth) - 0.02

    def since(self, word, nth=0):
        return self.t - self.when(word, nth)

    def steps(self, first, *changes):
        """steps(value, (cue, value), ...) -> (current value, seconds since it appeared).

        A cue is a spoken word, (word, nth) or a number of seconds into the shot."""
        value, at = first, 0.0
        for cue, new in changes:
            when = self.when(*cue) if isinstance(cue, tuple) else self.when(cue)
            if self.t >= when - 0.02:
                value, at = new, when
        return value, self.t - at

    def blink(self, every=3.1, offset=1.3):
        return (self.start + self.t + offset) % every < 0.12

    def flip(self, rate=4):
        """Alternates 0/1, for flickers and shakes."""
        return int((self.start + self.t) * rate) % 2


def ease_back(t):
    """0 -> 1 with a small overshoot."""
    t = min(1.0, max(0.0, t))
    return 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2


def ease_out(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


@contextmanager
def moved(c, x=0.0, y=0.0, scale=1.0, rot=0.0, sx=None, sy=None, flip=False):
    c.save()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    c.scale((sx if sx is not None else scale) * (-1 if flip else 1), sy if sy is not None else scale)
    try:
        yield
    finally:
        c.restore()


@contextmanager
def camera(c, zoom=1.0, x=W / 2, y=H / 2, shake=0.0, t=0.0):
    """Look at point (x, y) enlarged by zoom. A punch-in is a cut to a different zoom."""
    c.save()
    c.translate(W / 2 + shake * math.sin(t * 71), H / 2 + shake * math.cos(t * 59))
    c.scale(zoom, zoom)
    c.translate(-x, -y)
    try:
        yield
    finally:
        c.restore()


def squash(since):
    """The two-frame squash after a pose swap."""
    return (1.05, 0.94) if since is not None and 0 <= since < 0.085 else (1.0, 1.0)


def person(c, who, x, y, s, pose="stand", expr="neutral", since=None, rot=0.0, flip=False, look=(0.0, 0.0), **style):
    """A human with feet at (x, y). since = seconds since the pose last changed."""
    kx, ky = squash(since)
    with moved(c, x, y, rot=rot, sx=s * kx, sy=s * ky, flip=flip):
        human(c, who, pose, expr, look, **style)


def alien(c, x, y, s, pose="theory", expr="smug", since=None, rot=0.0, **kw):
    """Zorp with feet at (x, y)."""
    kx, ky = squash(since)
    with moved(c, x, y, rot=rot, sx=s * kx, sy=s * ky):
        zorp(c, pose=pose, expr=expr, **kw)


def popped(c, x, y, t, draw, *args, scale=1.0, rot=0.0, **kw):
    """Draw something that pops into place at (x, y); nothing before t = 0."""
    if t < 0:
        return
    k = scale * (0.4 + 0.6 * ease_back(t / 0.22))
    with moved(c, x, y, rot=rot, scale=k):
        draw(c, *args, **kw)


def words(c, string, x, y, size, colour=WHITE, outline=INK, thick=0.22, align="center", rot=0.0, face="segoeuib.ttf"):
    """Big lettering with an ink edge. Returns its width."""
    f = font(face, size)
    width = f.measureText(string)
    left = -width / 2 if align == "center" else (-width if align == "right" else 0)
    with moved(c, x, y, rot=rot):
        if outline and thick:
            edge = paint(outline, 1.0, size * thick)
            c.drawString(string, left, 0, f, edge)
        p = paint(colour)
        p.setStyle(skia.Paint.kStrokeAndFill_Style)
        p.setStrokeWidth(size * 0.04)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        c.drawString(string, left, 0, f, p)
    return width


def width_of(string, size, face="segoeuib.ttf"):
    return font(face, size).measureText(string)
