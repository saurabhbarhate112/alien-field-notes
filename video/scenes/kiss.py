"""6. The first kiss."""
import math

import skia

from engine import face
from engine.ink import INK, WHITE, fill, line, oval, poly, quad, rrect, shape, smooth
from video import sets, things
from video.scenes.common import DATE, closeup, meter, presenter
from video.stage import alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["kiss"]


def card(c, b):
    things.chapter_card(c, b, "kiss", ["THE FIRST", "KISS"], ("lips", "mint", "glasses", "bell", "heart", "mint"), 6)


def couple(c, b, gap=300, kevin=("stand", "neutral"), jess=("stand", "neutral"), kturn=0.8, jturn=-0.8, krot=0.0, jrot=0.0,
           klook=(0.0, 0.0), jlook=(0.0, 0.0), y=960, s=0.62, back=True):
    if back:
        sets.hallway(c, "kiss", door=True, door_x=330)
    person(c, "kevin", 960 - gap, y, s, kevin[0], kevin[1], rot=krot, turn=kturn, look=klook, **DATE)
    person(c, "jess", 960 + gap, y, s, jess[0], jess[1], rot=jrot, turn=jturn, look=jlook)


def walk_to_door(c, b):
    sets.hallway(c, "kiss", door=True, door_x=1620)
    k = ease_out(b.t / max(1.0, b.dur - 0.4))
    bob = abs(math.sin(b.t * 7)) * 16 * (1 - k)
    person(c, "kevin", 200 + 520 * k, 960 - bob, 0.56, "stand", "happy", turn=0.5, **DATE)
    person(c, "jess", 560 + 600 * k, 960 - bob, 0.56, "stand", "happy", turn=-0.3)


def strange(c, b):
    with camera(c, 1.25, 960, 600):
        couple(c, b, 260, ("stand", "neutral"), ("stand", "happy"))


def silence(c, b):
    quiet = b.said("talking,")
    couple(c, b, 300, ("stand", "blank" if quiet else "happy"), ("stand", "blank" if quiet else "happy"))


def her_eyes(c, b):
    sets.studio(c, PAL[0])
    closeup(c, "jess", 960, 540, 1.25, "stand", "neutral", turn=-0.3, look=(-0.9, 1.0))


def his_eyes(c, b):
    sets.studio(c, PAL[0])
    closeup(c, "kevin", 960, 540, 1.25, "stand", "neutral", turn=0.3, look=(0.9, 1.0), **DATE)


def huff(c, b):
    sets.hallway(c, "kiss", door=False)
    person(c, "kevin", 860, 1040, 0.74, "mouth", "blank" if not b.said("smell") else "wince", turn=-0.9, **DATE)
    if b.said("breathed"):
        k = min(1.0, b.since("breathed") * 1.4)
        for dx, dy, r in ((-150, 0, 54), (-230, -40, 70), (-320, 10, 52)):
            fill(c, oval(860 + dx * k, 1040 - 800 * 0.74 + dy, r * k, r * 0.8 * k), "#C9F2D8", 0.9)
            line(c, oval(860 + dx * k, 1040 - 800 * 0.74 + dy, r * k, r * 0.8 * k), INK, 8)


def mints_photo(c, b):
    sets.studio(c)
    things.specimen(c, b, "mints", "6 MINTS", (0.12, 0.05, 0.88, 0.98), 820, 640, 700, 440)
    alien(c, 1520, 800, 0.54, "theory", "confused", mind=None)


def hamster(c, b):
    sets.studio(c, PAL[0])
    count = min(6, int(b.t * 7) + 1)
    s = 1.2
    cx, cy = 960, 590
    closeup(c, "kevin", cx, cy, s, "stand", "blank", **DATE)
    for side in (-1, 1):  # two bulging cheeks
        puff = 40 + count * 14
        shape(c, oval(cx + side * 200, cy + 150, puff, puff * 0.9), "#F9C9A3", 20)
        face.blush(c, cx + side * 200, cy + 150, 40, 24)
    for i in range(count, 6):
        things.mint(c, 1500 + (i % 2) * 130, 320 + (i // 2) * 130, 52, i * 20)


def zorp_pointer(c, b):
    presenter(c, b, "point_viewer" if b.said("explain") else "point_side", "determined",
              b.since("explain") if b.said("explain") else None)


def head_diagram(c, x, y, flip, colour):
    with moved(c, x, y, flip=flip):
        line(c, oval(0, 0, 190, 210), "#FFFFFF", 14)
        fill(c, oval(60, -40, 20, 26), "#FFFFFF")
        line(c, quad((20, -100), (70, -126), (118, -94)), "#FFFFFF", 12)
        line(c, quad((150, -30), (240, 20), (170, 44)), "#FFFFFF", 13)
        shape(c, smooth([(96, 106), (190, 76), (214, 112), (190, 150), (96, 134), (120, 118)]), colour, 12, "#FFFFFF")


def chalk(c, b):
    sets.chalkboard(c)
    slide = ease_out(b.since("press") / 0.9) if b.said("press") else 0.0
    head_diagram(c, 560 + 160 * slide, 520, False, "#FF7B8E")
    if b.said("another"):
        head_diagram(c, 1360 - 160 * slide, 520, True, "#FF9DC0")
    if b.said("food"):
        popped(c, 960, 220, b.since("food"), words, "FOOD DOOR", 0, 0, 110, "#FFE9A3", None, 0)
        things.arrow(c, 800, 270, 740, 560 if not slide else 600, "#FFE9A3", 14, 0.2)
        if b.said("another"):
            things.arrow(c, 1120, 270, 1180, 600, "#FFE9A3", 14, -0.2)


def stare(c, b):
    sets.studio(c)
    closer = b.said("They")
    with camera(c, 1.25 if closer else 1.0, 960, 540):
        alien(c, 960, 1100, 0.9, "stand", "deadpan", mind=None)


def eyes_closed(c, b):
    her, him = b.said("closed", 0), b.said("closed", 1)
    couple(c, b, 380, ("stand", "sleep" if him else "neutral"), ("stand", "sleep" if her else "neutral"))


def creeping(c, b):
    k = min(1.0, b.t / max(1.0, b.dur - 0.4))
    couple(c, b, int(430 - 190 * k), ("fold", "kiss"), ("fold", "kiss"), 1.0, -1.0, 9 * k, -9 * k)
    # parking sensor: the bars fill as the gap closes, blinking faster near the end
    level = int(k * 4) + 1
    if level < 4 or b.flip(8):
        for i in range(4):
            colour = ("#3FD07A", "#B6E04A", "#FFC233", "#FF4F5E")[i] if i < level else "#8E7BC4"
            sets.box(c, 800 + i * 86, 150 - i * 12, 862 + i * 86, 210, colour, 12, 8)
        words(c, "BEEP", 960, 290, 64, WHITE, INK, 0.2)


def tilts(c, b):
    kevin_side = -1 if b.said("left", 0) else 0
    jess_side = -1 if b.said("left", 1) else 0
    if b.said("right", 0):
        kevin_side = 1
    if b.said("right", 1):
        jess_side = 1
    sets.hallway(c, "kiss", door=True, door_x=330)
    person(c, "kevin", 720 + kevin_side * 70, 960, 0.62, "fold", "kiss", rot=kevin_side * 16, turn=0.9, **DATE)
    person(c, "jess", 1200 + jess_side * 70, 960, 0.62, "fold", "kiss", rot=jess_side * 16, turn=-0.9)


def noses_crash(c, b):
    hit = b.said("crashed,")
    shake = 22 if hit and b.since("crashed,") < 0.45 else 0
    with camera(c, 1.3, 960, 520, shake, b.t):
        couple(c, b, 185 if hit else 300, ("stand", "wince" if hit else "kiss"), ("stand", "wince" if hit else "kiss"), 1.0, -1.0)
        if hit and b.since("crashed,") < 0.8:
            things.impact(c, 960, 430, 0.6, "BONK")
        elif hit:
            things.stars(c, 960, 260, b.t, 5, 220)


def glasses_stuck(c, b):
    sets.studio(c, PAL[0])
    tug = abs(math.sin(b.t * 11)) * 22 if b.said("stuck") else 0
    closeup(c, "jess", 1180 + tug, 590, 0.95, "stand", "wince", turn=-1.0)
    closeup(c, "kevin", 790 - tug, 620, 0.95, "stand", "wince", turn=1.0, rot=4, **DATE)
    # her lens is hooked through his frame: its lower half comes back to the front
    lens = oval(1039 + tug, 580, 97, 95)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(900, 592, 1200, 720), skia.ClipOp.kIntersect, True)
    line(c, lens, INK, 38)
    line(c, lens, "#3F66C9", 17)
    c.restore()


def mint_hits(c, b):
    sets.studio(c, PAL[0])
    hit = b.t - (b.when("hit") - 0.05)
    closeup(c, "jess", 1240, 590, 1.05, "stand", "wince" if hit > 0 else "shock", turn=-0.5, plaster=True)
    if hit < 0:
        k = max(0.0, min(1.0, 1 + hit / max(0.5, b.when("hit"))))
        things.mint(c, 160 + 980 * k, 760 - 330 * math.sin(k * 2.2), 66, k * 900)
    else:
        if hit < 0.5:
            things.impact(c, 1140, 520, 0.45)
        things.mint(c, 1130 - min(260, hit * 420), 520 + min(420, hit * hit * 700), 66, hit * 500)


def plant_gasps(c, b):
    couple(c, b, 185, ("up", "wince"), ("up", "wince"), 1.0, -1.0, back=True)
    jolt = ease_out(b.t / 0.25) * 70
    alien(c, 1650, 1010 - jolt, 0.5, "panic", "shock")
    sets.houseplant(c, 1650, 1010, 1.15)


def jumps(c, b):
    sets.hallway(c, "kiss", door=False)
    k = min(1.0, b.t / 0.7)
    sets.houseplant(c, 560, 960, 1.4)
    alien(c, 600 + 560 * k, 960 - 340 * math.sin(math.pi * min(1.0, k)), 0.62, "cheer", "determined", rot=18 * (1 - k))
    for i in range(7):
        leaf = (b.t * 1.2 + i * 0.14) % 1.0
        shape(c, oval(540 + math.cos(i) * 260 * leaf, 600 + leaf * 340, 34, 16, i * 50 + leaf * 200), "#4FAE72", 7)


def alarm_photo(c, b):
    sets.studio(c)
    things.specimen(c, b, "alarm", "FIRE ALARM", (0.1, 0.0, 0.9, 1.0), 760, 660, 960, 440)


def pulls(c, b):
    ringing = b.said("alarm.")
    sets.studio(c, "#C0405E" if ringing and b.flip(6) else PAL[0])
    sets.pull_station(c, 1240, 470, ringing, 2.4)
    alien(c, 700, 940, 0.72, "point_side", "determined", mind="on")
    if ringing:
        popped(c, 700, 190, b.since("alarm."), words, "RRRING!", 0, 0, 150, WHITE, INK, 0.2, rot=math.sin(b.t * 30) * 4)


def pajama_crowd(c, b):
    sets.street(c, night=True)
    run = ease_out(b.t / 1.6) * 260
    bob = lambda i: abs(math.sin(b.t * 9 + i * 1.9)) * 34
    person(c, "mom", 420 - 260 + run, 960 - bob(0), 0.48, "up", "shock")
    person(c, "tall", 760 - 260 + run, 960 - bob(1), 0.42, "up", "shock")
    person(c, "bald", 1130 - 260 + run, 960 - bob(2), 0.54, "up", "shock")
    person(c, "stranger", 1450 - 260 + run, 960 - bob(3), 0.42, "up", "shock")
    person(c, "kevin", 1750 - 260 + run, 960 - bob(4), 0.46, "up", "shock", wear="towel")


def thank_you(c, b):
    sets.street(c, night=True)
    closeup(c, "jess", 960, 600, 0.95, "hold", "happy", wear="blanket", plaster=True)
    if b.said("'Thank"):
        popped(c, 1500, 250, b.since("'Thank"), things.say, 0, 0, "Thank you for dinner.", -1, 70, 560)


def you_too(c, b):
    sets.street(c, night=True)
    said = b.said("'You")
    closeup(c, "kevin", 960, 600, 0.95, "stand", "blank" if said else "happy", **DATE)
    if said:
        popped(c, 1500, 260, b.since("'You"), things.say, 0, 0, "You too.", -1, 110)


def one_mint(c, b):
    sets.street(c, night=True)
    person(c, "kevin", 960, 960, 0.6, "hold", "cry" if b.said("upset,") else "sad", **DATE)
    things.mint(c, 960, 960 - 480 * 0.6, 42)
    sets.rain(c, b.t, 80)


def proud_zorp(c, b):
    pose, since = b.steps("hips", ("life.", "cheer"))
    presenter(c, b, pose, "proud" if b.said("saved") else "confused", since, x=960, mind=None)


def battery(c, b):
    meter(c, b, 1, 20, "KEVIN'S BRAIN", "cry", **DATE)


LINES = {
    0: [(None, card), ("voice", walk_to_door), (("And", 0, -0.1), strange)],
    1: [(None, silence), (("looking", 0, -0.1), her_eyes), (("mouths.", 0, -0.25), his_eyes)],
    2: [(None, huff), (("Then", 0, -0.1), mints_photo), (("in", 0, -0.1), hamster)],
    3: [(None, zorp_pointer), (("Humans", 0, -0.1), chalk)],
    4: [(None, stare)],
    5: [(None, eyes_closed), (("Then", 0, -0.1), creeping)],
    6: [(None, tilts)],
    7: [(None, noses_crash), (("their", 1, -0.1), glasses_stuck), (("and", 0, 0.0), mint_hits)],
    8: [(None, plant_gasps), (("So", 0, -0.1), jumps), (("plant", 0, 0.1), alarm_photo), (("alarm.", 0, -0.15), pulls)],
    9: [(None, pajama_crowd), (("Jess,", 0, -0.1), thank_you), (("And", 0, -0.1), you_too)],
    10: [(None, one_mint), (("I", 1, -0.1), proud_zorp), (4.9, battery)],
}
