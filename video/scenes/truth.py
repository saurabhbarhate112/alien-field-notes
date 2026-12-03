"""The truth."""
import math

import skia

from characters import props as P
from engine import face
from engine.ink import INK, WHITE, fill, line, merged, oval, poly, quad, rrect, shape, smooth, taper
from video import sets, things
from video.scenes.common import DATE, closeup, kevin_head, meter, presenter
from video.scenes.hobby import under_tree
from video.stage import alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["truth"]


def morning(c, b):
    sets.bedroom(c, "truth", moon=False)
    sets.headboard(c, 960)
    decided = b.said("decided.")
    person(c, "kevin", 960, 1290, 0.84, "stand", "sad" if decided else "sleep")
    sets.blanket(c, 960, 800, "#6FB8C8")


def four_things(c, b):
    sets.studio(c)
    spots = ((420, "'haha',"), (780, "tree,"), (1140, "pizza"), (1500, "fire"))
    for i, (x, cue) in enumerate(spots):
        if not b.said(cue):
            continue
        k = b.since(cue)
        if i == 0:
            popped(c, x - 60, 520, k, things.say, 0, 0, "haha.", -1, 104)
        elif i == 1:
            popped(c, x, 750, k, lambda cv: sets.tree(cv, 0, 0, 0.6))
        elif i == 2:
            popped(c, x + 40, 560, k, things.pizza, 0, 0, 0.9)
        else:
            popped(c, x + 80, 540, k, lambda cv: sets.pull_station(cv, 0, 0, True, 1.9))


def never(c, b):
    sets.studio(c, PAL[0])
    close = b.said("never")
    closeup(c, "kevin", 960, 600, 1.25 if close else 1.0, "stand", "sad")


def jess_room(c, b, plant=True):
    sets.living_room(c)
    if plant:
        alien(c, 1660, 900, 0.44, "notes", "sly", mind="on")
        sets.houseplant(c, 1610, 960, 1.1)


def checks_on_her(c, b):
    jess_room(c, b)
    sets.sofa(c, 800, back_only=True)
    person(c, "jess", 800, 1130, 0.6, "chin", "happy")
    sets.sofa(c, 800, front_only=True)


def for_science(c, b):
    with camera(c, 2.0, 1620, 640):
        jess_room(c, b)


def sofa_talk(c, b, jess_expr="neutral", pose="stand", extra=None):
    sets.living_room(c)
    sets.sofa(c, 960, back_only=True)
    person(c, "jess", 680, 985, 0.62, pose, jess_expr, turn=0.6)
    person(c, "bald", 1290, 940, 0.62, "stand", "blank", look=(-0.8, 0))
    sets.sofa(c, 960, front_only=True)


def telling(c, b):
    sofa_talk(c, b, "happy", "up" if b.said("everything.") else "stand")


def hates_running(c, b):
    sets.park(c)
    person(c, "jess", 960, 960, 0.64, "thumb", "wince", tint="red", wear="run", band=True)
    things.sweat_drops(c, 960, 330, b.t)
    popped(c, 1500, 260, b.t - 0.05, things.say, 0, 0, "I hate running.", -1, 80, 620)


def because_of_him(c, b):
    sofa_talk(c, b, "love", "chin")
    popped(c, 900, 190, b.t - 0.05, things.say, 0, 0, "I only went because of him.", -1, 72, 900)


def two_nearly_died(c, b):
    zoom = 1.25 - 0.25 * ease_out(b.t / 2.0)
    with camera(c, zoom, 960, 600):
        under_tree(c, b, "thumb", "sleep", "thumb", "wince")


def knows_pizza(c, b):
    sofa_talk(c, b, "happy", "fold")
    popped(c, 900, 190, b.t - 0.05, things.say, 0, 0, "He didn't make the pizza.", -1, 72, 900)


def box_corner(c, b):
    sets.dining(c, "romance")
    zoom = 1.0 + 0.25 * ease_out(b.t / 1.2)
    with camera(c, zoom, 960, 760):
        sets.box(c, 420, 560, 1500, 610, "#FF9AA9", 18, 9)
        for x in (500, 1420):
            sets.box(c, x - 22, 610, x + 22, 960, "#B87C43", 10, 8)
        things.pizza_box(c, 1020, 930, 1.5)


def sore_nose(c, b):
    sets.studio(c, PAL[0])
    smiling = b.said("smiled.")
    closeup(c, "jess", 960, 590, 1.15, "mouth", "love" if smiling else "wince" if b.said("sore") else "neutral", plaster=True)
    if smiling:
        things.hearts(c, 1480, 720, b.since("smiled."), 3, 150, 340, 48)


def types_hi(c, b):
    sets.studio(c, PAL[0])
    if b.said("again."):
        shown = "Hi"
    elif b.said("typed", 1):
        shown = "Hi"[:int(b.since("typed", 1) * 6)]
    elif b.said("deleted"):
        shown = "Hi"[:max(0, 2 - int(b.since("deleted") * 7))]
    else:
        shown = "Hi"[:int(max(0.0, b.since("typed", 0)) * 6)]
    things.phone_screen(c, [("Pretty good, haha.", False)], shown, name="KEVIN", clock="23:52")


def mom_calls(c, b):
    sets.studio(c, PAL[0])
    shake = math.sin(b.t * 55) * 10
    with moved(c, shake, 0):
        things.phone_screen(c, [("did you eat dinner?", False)], "", name="MOM", clock="23:53")
    popped(c, 1560, 420, b.t, words, "BZZ!", 0, 0, 130, WHITE, INK, 0.2)


def flat_jess(c, b):
    sets.studio(c)
    closeup(c, "jess", 960, 590, 1.2, "stand", "blank", plaster=True)


def saved_message(c, b):
    sets.studio(c, PAL[0])
    things.phone_screen(c, [("Pretty good, haha.", False)], "", name="KEVIN", clock="23:58")
    popped(c, 1240, 330, b.since("'Pretty") if b.said("'Pretty") else -1, face.heart, 0, 0, 90, "#FF4F86", 14)


def reads_again(c, b):
    sets.studio(c, PAL[0])
    closeup(c, "jess", 760, 600, 1.1, "phone", "love", plaster=True)
    things.hearts(c, 760, 330, b.t, 3, 420, 220, 36)
    if b.said("forty"):
        popped(c, 1500, 540, b.since("forty"), things.label, 0, 0, "40 TIMES", 120)


def never_know(c, b):
    pose, since = b.steps("think", ("seem", "theory"))
    presenter(c, b, pose, "neutral", since, x=960, mind="on")


def the_point(c, b):
    sets.studio(c)
    for i, (string, cue, size, colour) in enumerate((("THEY PROBABLY LIKE YOU", "Very", 124, INK),
                                                     ("MORE", "more", 270, "#E8517A"),
                                                     ("THAN YOU THINK", "than", 124, INK))):
        if b.said(cue):
            popped(c, 960, (320, 620, 840)[i], b.since(cue), words, string, 0, 0, size, colour, None, 0)


def elevator(c, b, kevin, jess, kturn=0.5, jturn=-0.5, kx=620, jx=1300, krot=0.0, jrot=0.0):
    sets.office(c, "truth", windows=False)
    sets.elevator_doors(c, 960)
    person(c, "kevin", kx, 950, 0.58, kevin[0], kevin[1], turn=kturn, rot=krot)
    person(c, "jess", jx, 950, 0.58, jess[0], jess[1], turn=jturn, rot=jrot, plaster=True)


def meet(c, b):
    elevator(c, b, ("stand", "sweat"), ("stand", "sweat"))
    for x in (620, 1300):
        for sx in (-1, 1):
            face.blush(c, x + sx * 66, 950 - 800 * 0.58, 44, 24)


def say_hi(c, b):
    elevator(c, b, ("wave", "happy"), ("wave" if b.said("Jess") else "stand", "happy" if b.said("Jess") else "sweat"))
    if b.said("'Hi.'", 0):
        popped(c, 400, 160, b.since("'Hi.'", 0), things.say, 0, 0, "Hi.", 1, 110)
    if b.said("'Hi.'", 1):
        popped(c, 1520, 160, b.since("'Hi.'", 1), things.say, 0, 0, "Hi.", -1, 110)


def it_works(c, b):
    left, right, done = b.said("left,"), b.said("right,"), b.said("worked.")
    lean = ease_out(b.since("worked.") / 0.3) if done else 0.0
    elevator(c, b, ("fold", "kiss" if right else "neutral"), ("fold", "kiss" if right else "neutral"), 1.0, -1.0,
             620 + int(170 * lean), 1300 - int(190 * lean), -14.0 if left else 0.0, 14.0 if right else 0.0)
    if done:
        popped(c, 960, 250, b.since("worked."), face.heart, 0, 0, 110, "#FF4F86", 16)


def no_alarm(c, b):
    sets.studio(c)
    sets.pull_station(c, 1180, 480, False, 2.2)
    lower = ease_out((b.t - b.when("pull")) / 0.5)
    alien(c, 640, 960, 0.72, "stand" if lower > 0.5 else "point_side", "deadpan" if lower > 0.5 else "determined", mind="on")


def two_heads(c, b):
    sets.dream(c, "truth")
    k = ease_out(b.t / max(1.0, b.when("Pancake")))
    for side, who in ((-1, "kevin"), (1, "jess")):
        closeup(c, who, 960 + side * 620, 820, 0.5, "stand", "sleep", turn=-side * 0.6)
        if b.said("Pancake"):
            continue
        x = 960 + side * (480 - 330 * k)
        for dx, dy, r in ((side * 150, 700, 24), (side * 90, 620, 36)):
            shape(c, oval(x + dx, dy, r, r * 0.8), "#FFFFFF", 9)
        things.cloud_frame(c, x, 400, 300, 220)
    if b.said("Pancake"):
        popped(c, 960, 610, b.since("Pancake"), P.pancake_dog, 0, 0, scale=1.55)
        things.hearts(c, 960, 420, b.since("Pancake"), 4, 420, 300, 44)


def two_batteries(c, b):
    sets.studio(c)
    for x, who, label in ((500, "kevin", "KEVIN'S BRAIN"), (1420, "jess", "JESS'S BRAIN")):
        with moved(c, x, 700, scale=0.9):
            P.battery(c, -14, 0, 1, label)
        if who == "kevin":
            kevin_head(c, x, 290, 0.5, "love")
        else:
            c.save()
            c.clipPath(oval(x, 290, 165, 165), skia.ClipOp.kIntersect, True)
            fill(c, oval(x, 290, 165, 165), "#F3E4FF")
            closeup(c, "jess", x, 330, 0.4, "stand", "love", plaster=True)
            c.restore()
            line(c, oval(x, 290, 165, 165), INK, 11)
    popped(c, 960, 700, b.t - 0.2, face.heart, 0, 0, 100, "#FF4F86", 16)


LINES = {
    0: [(None, morning), (("After", 0, -0.1), four_things), (("someone", 0, -0.1), never)],
    1: [(None, checks_on_her), (("For", 0, -0.1), for_science)],
    2: [(None, telling), (("'I", 0, -0.05), hates_running), (("I", 1, -0.05), because_of_him)],
    3: [(None, two_nearly_died)],
    4: [(None, knows_pizza), (("'The", 0, -0.1), box_corner), (("Then", 0, -0.1), sore_nose)],
    5: [(None, types_hi), (("Her", 0, -0.1), mom_calls), (("as", 0, -0.1), flat_jess)],
    6: [(None, saved_message), (("She", 1, -0.1), reads_again)],
    7: [(None, never_know), (("Very", 0, -0.1), the_point)],
    8: [(None, meet), (("Kevin", 0, -0.1), say_hi)],
    9: [(None, it_works), (("I", 0, -0.1), no_alarm)],
    10: [(None, two_heads), (6.45, two_batteries)],
}
