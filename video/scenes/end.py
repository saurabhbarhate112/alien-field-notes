"""Ending: Zorp catches it."""
import math

from characters.zorp import MOM
from engine import face
from engine.ink import INK, WHITE, fill, line, oval, poly, quad, rrect, shape, smooth
from video import sets, things
from video.scenes.common import closeup, meter, presenter, selfie
from video.stage import W, alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["end"]


def report(c, b):
    pose, since = b.steps("stand", ("my", "salute"))
    selfie(c, b, pose, "proud", since)


def report_closer(c, b):
    pose, since = b.steps("point_side", ("they", "hips"), ("badly.", "shrug"))
    selfie(c, b, pose, "smug" if b.said("badly.") else "proud", since, zoom=1.3)


def no_problem(c, b):
    pose, since = b.steps("hips", ("professional,", "salute"))
    presenter(c, b, pose, "proud", since, x=960, mind="on")


def brain_full(c, b):
    meter(c, b, 100, None, "ZORP'S BRAIN", "proud", who="zorp")


def door_lady(c, b):
    sets.street(c)
    sets.box(c, 1160, 200, 1480, 900, "#9A7150", 12, 11)
    sets.box(c, 1196, 236, 1444, 900, "#3B2F52", 8, 8)
    shape(c, poly([(1444, 236), (1590, 290), (1590, 870), (1444, 900)]), "#B98A63", 11)
    person(c, "stranger", 1080, 920, 0.46, "wave" if b.said("held") else "stand", "happy")
    alien(c, 520, 920, 0.52, "stand", "shock" if b.said("looked") else "smug", mind=None)
    if b.said("'Nice"):
        popped(c, 800, 170, b.since("'Nice"), things.say, 0, 0, "Nice coat.", 1, 100)


def you_too(c, b):
    sets.street(c)
    said = b.said("'You")
    alien(c, 760, 1000, 0.86, "wave" if said else "stand", "proud" if said else "shock", mind="on")
    if said:
        popped(c, 1340, 300, b.since("'You"), things.say, 0, 0, "You too.", -1, 130)


def no_coat(c, b):
    sets.studio(c)
    blink = 0.45 < b.t % 1.5 < 0.7 or 0.9 < b.t < 1.05
    person(c, "stranger", 960, 1060, 0.66, "stand", "happy")
    if blink:
        for sx in (-1, 1):
            line(c, quad((960 + sx * 20, 1060 - 912 * 0.66), (960 + sx * 52, 1060 - 884 * 0.66), (960 + sx * 92, 1060 - 912 * 0.66)), WHITE, 9)


def brain_sixty(c, b):
    meter(c, b, 60, 100, "ZORP'S BRAIN", "shock", who="zorp")


def means_nothing(c, b):
    cycle = (("shrug", "smug"), ("point_side", "determined"), ("think", "confused"), ("shrug", "worried"), ("hips", "smug"),
             ("whisper", "sly"), ("panic", "shock"))
    i = int(b.t / 0.85) % len(cycle)
    pose, expr = cycle[i]
    selfie(c, b, pose, expr, b.t % 0.85)


def nice_page(c, b):
    sets.studio(c)
    count = 1 + int(max(0.0, b.t - b.when("I've") + 0.4) * 4)
    rows = [("nice", "#E8517A" if i % 2 else None) for i in range(min(4, max(1, count)))]
    things.notebook(c, 760, 500, rows, 96, 640, 700)
    for i, (x, y) in enumerate(((520, 300), (1000, 420), (540, 700), (990, 720))):
        if count > 4 + i:
            popped(c, x, y, 0.3, face.heart, 0, 0, 42, "#FF4F86", 9)
    alien(c, 1540, 800, 0.54, "hold", "love", mind="on")


def brain_thirty(c, b):
    meter(c, b, 30, 60, "ZORP'S BRAIN", "worried", who="zorp")


def tell_me(c, b):
    selfie(c, b, "hold", "worried" if not b.said("science.") else "proud", zoom=1.42)


def mom_at_home(c, b):
    sets.alien_world(c, b.t)
    alien(c, 860, 990, 0.78, "hold" if not b.said("stop") else "shrug", "worried", outfit=MOM, mind="on")
    with moved(c, 1230, 760, rot=8):
        shape(c, rrect(0, 0, 150, 270, 30), "#3B3F55", 12)
        fill(c, rrect(0, -6, 118, 206, 14), "#BDE9FF")
        words(c, "ZORP", 0, 0, 40, INK, None, 0)
        if b.flip(3):
            words(c, "...", 0, 60, 60, INK, None, 0)


def mom_calls(c, b):
    if not b.said("someone"):
        selfie(c, b, "wave", "proud")
        return
    selfie(c, b, "stand", "deadpan", b.since("someone"))
    shake = math.sin(b.t * 55) * 8
    with moved(c, 380 + shake, 640, rot=-8):
        shape(c, rrect(0, 0, 260, 440, 46), "#3B3F55", 13)
        fill(c, rrect(0, -8, 220, 360, 24), "#FFFFFF")
        shape(c, oval(0, -90, 62, 62), "#FF8FB1", 11)
        words(c, "MOM", 0, 30, 72, INK, None, 0)
        words(c, "calling...", 0, 90, 38, "#6B6478", None, 0)


def eaten(c, b):
    selfie(c, b, "stand", "deadpan")


def end_screen(c, b):
    """Calm and almost empty, so YouTube's end-screen boxes can sit on the right."""
    sets.studio(c)
    alien(c, 480, 860, 0.74, "wave" if b.flip(1.2) else "salute", "love", mind="love")
    popped(c, 1340, 330, b.t - 0.3, words, "FOR SCIENCE.", 0, 0, 120, INK, None, 0)
    credits = ("Photos from Wikimedia Commons:", "NASA / Apollo 17  •  Martin Cathrae  •  Suyash Dwivedi",
               "Mario56  •  Steve Snodgrass  •  Jstark7", "Licences in the description.")
    for i, row in enumerate(credits):
        words(c, row, 1340, 760 + i * 46, 30, "#8B849A", None, 0)


LINES = {
    0: [(None, report), (("When", 0, -0.1), report_closer)],
    1: [(None, no_problem), (("professional,", 0, -0.1), brain_full)],
    2: [(None, door_lady), (("And", 1, -0.1), you_too)],
    3: [(None, no_coat), (1.95, brain_sixty)],
    4: [(None, means_nothing), (("And", 0, -0.1), nice_page), (8.55, brain_thirty)],
    5: [(None, tell_me)],
    6: [(None, mom_at_home), (("I'm", 0, -0.1), mom_calls)],
    7: [(None, eaten), (1.9, end_screen)],
}
