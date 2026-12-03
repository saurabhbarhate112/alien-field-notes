"""4. Loving what they love."""
import math

import skia

from engine.ink import INK, WHITE, fill, line, oval, poly, quad, rrect, shape, smooth
from video import sets, things
from video.scenes.common import closeup, meter, presenter
from video.stage import alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["hobby"]


def card(c, b):
    things.chapter_card(c, b, "hobby", ["LOVING WHAT", "THEY LOVE"], ("shoe", "tree", "drop", "heart", "shoe", "tree"), 4)


def shoes_under_desk(c, b):
    sets.office(c, "hobby", windows=False)
    zoom = 1.0 + 0.18 * ease_out(b.t / 1.6)
    with camera(c, zoom, 960, 640):
        sets.desk(c, 960, 470, 1100)
        sets.running_shoes(c, 1060, 960, 1.7)
        if b.said("running"):
            closeup(c, "kevin", 420, 800, 0.62, "stand", "shock", look=(1.0, 0.6))


def leans_in(c, b):
    sets.office(c, "hobby")
    lean = ease_out(b.since("'Oh,") / 0.3) if b.said("'Oh,") else 0.0
    person(c, "kevin", 640, 950, 0.6, "point" if b.said("love") else "wave", "happy", rot=11 * lean, turn=0.7)
    person(c, "jess", 1400, 950, 0.6, "stand", "happy", turn=-0.7)
    if b.said("love"):
        popped(c, 760, 190, b.since("love"), things.say, 0, 0, "I LOVE running!", -1, 76)
    elif b.said("you"):
        popped(c, 760, 190, b.since("you"), things.say, 0, 0, "Oh, you run?", -1, 76)


def mailbox_drive(c, b):
    sets.street(c)
    sets.mailbox(c, 1370, 860)
    sets.block(c, 120, 430, 560, 830, "#F4B183", 20)  # his house, one car length away
    fill(c, poly([(80, 450), (340, 260), (600, 450)]), "#C0645A")
    sets.block(c, 280, 620, 400, 830, "#8A5330", 14)
    k = ease_out((b.t - 0.3) / max(0.8, b.when("mailbox.") - 0.3))
    x = 640 + 360 * k
    bounce = abs(math.sin(b.t * 20)) * 8 if k < 0.99 else 0
    sets.car(c, x, 940, 0.9, bounce)
    window = skia.Rect.MakeLTRB(x - 132, 672 - bounce, x - 18, 756 - bounce)
    c.save()
    c.clipRect(window, skia.ClipOp.kIntersect, True)
    closeup(c, "kevin", x - 72, 716 - bounce, 0.19, "stand", "happy")
    c.restore()
    if b.said("mailbox."):
        things.label(c, 960, 240, "2 METRES", 130)


def me_too(c, b):
    sets.office(c, "hobby")
    person(c, "jess", 800, 1000, 0.66, "up" if b.said("'Me") else "stand", "happy", b.since("'Me") if b.said("'Me") else None, turn=0.5)
    if b.said("Saturday.'"):
        popped(c, 1400, 360, b.since("Saturday.'"), things.say, 0, 0, "Let's go on Saturday.", -1, 68, 520)
    elif b.said("'Me"):
        popped(c, 1400, 360, b.since("'Me"), things.say, 0, 0, "Me too!", -1, 100)


def fixed_smile(c, b):
    sets.studio(c, PAL[0])
    zoom = 1.0 + 0.25 * ease_out(b.t / 2.6)
    dying = b.said("died.")
    with camera(c, zoom, 960, 520):
        closeup(c, "kevin", 960, 600, 1.1, "stand", "blank" if dying else "happy", tint="pale" if dying else None)
        if b.said("something"):
            up = b.since("something")
            things.ghost(c, 1300 + math.sin(up * 4) * 40, 640 - up * 190, b.t, 1.1)


def new_shoes(c, b):
    sets.park(c)
    close = b.said("price")
    with camera(c, 1.7 if close else 1.0, 960, 820 if close else 540):
        step = math.sin(b.t * 6) * 6
        person(c, "kevin", 960, 900, 0.58, "hips" if False else "fold", "happy", band=True, rot=step * 0.3)
        for sx in (-1, 1):  # two enormous brand-new shoes
            x = 960 + sx * 120
            shape(c, smooth([(x - 150, 930), (x - 132, 826), (x - 40, 810), (x + 10, 866), (x + 130, 886), (x + 146, 930), (x, 946)]), "#4FD0B0", 11)
            sets.seg(c, x - 136, 922, x + 136, 922, WHITE, 18)
            with moved(c, x + sx * 40, 868, rot=sx * (14 + step)):
                shape(c, rrect(sx * 90, 0, 120, 64, 10), "#FFF3B0", 8)
                words(c, "$89", sx * 90, 17, 44, INK, None, 0)
                line(c, quad((0, -10), (sx * 20, -34), (sx * 40, -10)), INK, 6)


def tv_stretches(c, b):
    sets.park(c)
    poses = (("up", -18, 1.0), ("reach", 24, 1.0), ("hair", -30, 0.9), ("up", 36, 1.0), ("chin", -8, 1.1))
    i = int(max(0.0, b.t) / 0.5) % len(poses)
    pose, rot, squish = poses[i]
    with moved(c, 960, 940, sx=1.0, sy=squish):
        person(c, "kevin", 0, 0, 0.6, pose, "wince" if i % 2 else "happy", since=b.t % 0.5, rot=rot, band=True)


def wheeze(c, b):
    sets.park(c)
    sets.tree(c, 1700 - (b.t * 240) % 2200 + 200, 880, 0.55)
    bob = abs(math.sin(b.t * 9)) * 44
    things.motion_lines(c, 600, 640, 4, 200, 80, -1)
    person(c, "kevin", 880, 920 - bob, 0.6, "reach", "wince", rot=12, turn=0.8, tint="purple", band=True)
    things.sweat_drops(c, 960, 360 - bob, b.t)


def vacuum_photo(c, b):
    sets.studio(c)
    things.specimen(c, b, "vacuum", "VACUUM CLEANER", (0.0, 0.0, 1.0, 1.0), 960, 640, 700, 430)
    person(c, "kevin", 1550, 880, 0.5, "belly" if False else "laugh", "wince", tint="purple", band=True,
           rot=math.sin(b.t * 12) * 3)


def studies_tree(c, b):
    sets.park(c)
    sets.tree(c, 1240, 950, 1.15)
    creep = ease_out(b.t / 1.5)
    person(c, "kevin", 720 + 220 * creep, 940, 0.56, "chin", "blank", rot=9 * creep, turn=1.0, tint="red", band=True)
    if b.said("long"):
        popped(c, 330, 330, b.since("long"), things.label, 0, 0, "STILL LOOKING", 80)


def zorp_touched(c, b):
    pose, since = b.steps("think", ("loved", "hold"))
    presenter(c, b, pose, "proud" if b.said("trees") else "smug", since, x=1300)
    if b.said("trees"):
        popped(c, 640, 640, b.since("trees"), lambda cv: sets.tree(cv, 0, 0, 0.6))


def hugs_tree(c, b):
    sets.park(c)
    sag = ease_out(b.t / 1.4) * 70
    sets.tree(c, 1180, 950, 1.1)
    person(c, "kevin", 1040, 940 + sag, 0.62, "stand", "sleep", rot=8, tint="purple", band=True, turn=0.8)
    for dy in (0, 90):  # both arms round the trunk
        sets.seg(c, 1020, 640 + dy + sag * 0.6, 1270, 622 + dy + sag * 0.6, INK, 66)
        sets.seg(c, 1020, 640 + dy + sag * 0.6, 1270, 622 + dy + sag * 0.6, "#F5B431", 42)
        shape(c, oval(1282, 620 + dy + sag * 0.6, 34, 34), "#B28AD8", 11)


def jess_returns(c, b):
    sets.park(c)
    sets.tree(c, 1500, 950, 1.0)
    person(c, "kevin", 760, 940, 0.52, "stand", "blank", tint="purple", band=True)
    k = ease_out(b.t / 1.8)
    sit = ease_out(b.since("sat") / 0.35) if b.said("sat") else 0.0
    person(c, "jess", 1760 - 640 * k, 940 + 90 * sit, 0.52, "stand", "wince", tint="red", wear="run", band=True,
           rot=math.sin(b.t * 8) * 4 * (1 - sit))
    if b.said("red,"):
        things.sweat_drops(c, 1760 - 640 * k, 420 + 90 * sit, b.t)


def under_tree(c, b, left_pose, left_expr, right_pose, right_expr):
    sets.park(c)
    sets.tree(c, 960, 900, 1.15)
    person(c, "kevin", 560, 1030, 0.58, left_pose, left_expr, turn=0.5, tint="purple", band=True)
    person(c, "jess", 1380, 1030, 0.58, right_pose, right_expr, turn=-0.5, tint="red", wear="run", band=True)


def asks(c, b):
    under_tree(c, b, "stand", "blank", "stand", "wince")
    popped(c, 1450, 190, b.t - 0.05, things.say, 0, 0, "Are you all right?", -1, 66, 600)


def says_great(c, b):
    under_tree(c, b, "thumb", "sleep", "stand", "wince")
    popped(c, 480, 220, b.t - 0.05, things.say, 0, 0, "Great.", 1, 110)


def so_great(c, b):
    under_tree(c, b, "thumb", "sleep", "thumb", "wince")
    popped(c, 480, 220, b.t + 1, things.say, 0, 0, "Great.", 1, 90)
    popped(c, 1450, 190, b.since("'So") if b.said("'So") else b.t, things.say, 0, 0, "Me too. So great.", -1, 78, 700)


def being_great(c, b):
    sets.park(c)
    sets.tree(c, 960, 800, 1.0)
    person(c, "kevin", 900, 900, 0.47, "thumb", "sleep", rot=-90, tint="purple", band=True)
    person(c, "jess", 1030, 900, 0.47, "thumb", "sleep", rot=90, tint="red", wear="run", band=True)
    if b.said("great."):
        sets.bird(c, 640, 800, 1.5, b.flip(3))
    things.zzz(c, 1560, 640, b.t, 0.8)


def battery(c, b):
    meter(c, b, 40, 55, "KEVIN'S BRAIN", "wince", tint="purple")


LINES = {
    0: [(None, card), ("voice", shoes_under_desk), (("So", 0, -0.1), leans_in)],
    1: [(None, mailbox_drive)],
    2: [(None, me_too), (("Kevin", 0, -0.1), fixed_smile)],
    3: [(None, new_shoes), (("He", 1, -0.1), tv_stretches)],
    4: [(None, wheeze), (("old", 0, -0.1), vacuum_photo)],
    5: [(None, studies_tree), (("I", 0, -0.1), zorp_touched), (("He", 3, -0.1), hugs_tree)],
    6: [(None, jess_returns)],
    7: [(None, asks), (("'Great,'", 0, -0.1), says_great), (("'Me", 0, -0.1), so_great)],
    8: [(None, being_great), (3.8, battery)],
}
