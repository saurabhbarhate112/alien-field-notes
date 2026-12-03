"""5. Being romantic."""
import math

from engine.ink import INK, WHITE, fill, line, oval, poly, quad, rrect, shape, smooth
from video import sets, things
from video.scenes.common import DATE, closeup, meter, presenter
from video.stage import alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["romance"]
DARK = sets.PAL["kiss"]


def card(c, b):
    things.chapter_card(c, b, "romance", ["BEING", "ROMANTIC"], ("candle", "flower", "slice", "heart", "candle", "flower"), 5)


def invite(c, b):
    sets.studio(c, PAL[0])
    full = "Dinner at my place?"
    if b.said("home."):
        things.phone_screen(c, [(full, True)], name="JESS", clock="18:02")
    else:
        shake = math.sin(b.t * 47) * 5
        with moved(c, shake, 0):
            n = int(len(full) * max(0.0, min(1.0, b.since("invited") / 1.3)))
            things.phone_screen(c, [], full[:n], name="JESS", clock="18:02")


def twelve_plants(c, b):
    sets.studio(c)
    things.specimen(c, b, "bouquet", "12 PLANTS", (0.04, 0.0, 0.96, 0.96), 640, 700, 700, 450)
    alien(c, 1500, 800, 0.54, "theory" if not b.said("legs.") else "facepalm", "shock" if b.said("cut") else "smug", mind=None)


def gives(c, b):
    sets.hallway(c, "romance", door=True, door_x=1650)
    person(c, "kevin", 700, 950, 0.6, "give", "happy", turn=0.8, **DATE)
    handed = b.said("her")
    x = 1010 if not handed else 1130
    person(c, "jess", 1260, 950, 0.6, "reach" if handed else "stand", "happy", b.since("her") if handed else None, turn=-0.8)
    things.bouquet(c, x, 750, 0.85)


def zorp_ready(c, b):
    presenter(c, b, "hold", "determined", x=1300)
    with moved(c, 1300, 620):
        shape(c, rrect(0, 0, 90, 160, 22), "#3B3F55", 10)
        fill(c, rrect(0, -4, 66, 116, 10), "#BDE9FF")
    popped(c, 700, 480, b.t - 0.15, things.label, 0, 0, "POLICE?", 130)


def smells(c, b):
    sets.studio(c, PAL[0])
    happy = b.said("smiled.")
    dip = ease_out(b.since("smelled") / 0.35) if b.said("smelled") else 0.0
    closeup(c, "jess", 960, 520 + 50 * dip, 1.05, "stand", "sleep" if not happy else "love")
    things.bouquet(c, 960, 1330 - 90 * dip, 1.5)
    if happy:
        things.hearts(c, 1500, 700, b.since("smiled."), 3, 150, 340, 48)


CANDLES = ((560, 90), (700, 60), (830, 80), (1090, 80), (1220, 60), (1350, 90))


def table_with_candles(c, b, count, lit=True):
    sets.box(c, 420, 760, 1500, 800, "#FF9AA9" if lit else "#B0527A", 18, 9)
    sets.box(c, 460, 800, 1460, 1090, "#FF7B8E" if lit else "#8E3A62", 10, 9)
    for x, h in CANDLES[:count]:
        sets.candle(c, x, 762, b.t, h)


def lights_off(c, b):
    dark = b.said("off")
    sets.dining(c, "romance", lights=not dark)
    person(c, "kevin", 960, 1120, 0.62, "point" if not dark else "stand", "happy", **DATE)
    if not dark:
        sets.box(c, 1560, 440, 1640, 560, "#FFF8EC", 12, 8)
        sets.seg(c, 1600, 470, 1600, 500, INK, 20)
    count = int(max(0.0, b.since("started")) * 5) + (1 if b.said("started") else 0)
    table_with_candles(c, b, min(count, len(CANDLES)), not dark)


def no_electricity(c, b):
    sets.studio(c)
    things.notebook(c, 760, 500, [("NO MONEY", None), ("FOR LIGHT?", None)], 92, 720, 600)
    if b.said("no,"):
        things.cross_out(c, 480, 440, 1050)
        things.cross_out(c, 460, 580, 1070)
    pose, since = b.steps("theory", ("no,", "shrug"))
    alien(c, 1540, 800, 0.54, pose, "confused" if b.said("no,") else "sly", since, mind=None)


def lump(c, x, y, s=1.0, shadow=True):
    """Whatever it is that he cooked."""
    with moved(c, x, y, scale=s):
        shape(c, oval(0, 22, 250, 54), "#FFFFFF" if not shadow else "#8C7BA8", 9)
        shape(c, smooth([(-150, 20), (-130, -60), (-50, -80), (10, -130), (80, -80), (150, -44), (140, 24), (0, 40)]),
              "#17101F" if shadow else "#4A3B2E", 10)
        if not shadow:
            for dx, dy, r, col in ((-70, -40, 24, "#7C8F3A"), (30, -84, 18, "#8A5A34"), (84, -20, 22, "#2E2830"), (-10, -8, 30, "#6B5A2A")):
                shape(c, oval(dx, dy, r, r * 0.8), col, 7)


def plate_in_shadow(c, b):
    sets.dining(c, "romance", lights=False)
    sets.box(c, 220, 760, 1700, 800, "#B0527A", 18, 9)
    sets.box(c, 260, 800, 1660, 1090, "#8E3A62", 10, 9)
    lump(c, 960, 720, 1.5, True)
    sets.candle(c, 1560, 762, b.t, 130)
    sets.candle(c, 360, 762, b.t + 0.4, 100)
    if b.said("see"):  # something in there blinks
        for sx in (-1, 1):
            if not b.blink(1.4, 0.5):
                fill(c, oval(960 + sx * 46, 640, 16, 18), "#FFF3A0")


def candle_check(c, b):
    sets.studio(c, DARK[0])
    reveal = b.said("cooked")
    sets.box(c, 220, 760, 1700, 800, "#B0527A", 18, 9)
    sets.box(c, 260, 800, 1660, 1090, "#8E3A62", 10, 9)
    with camera(c, 1.15 if reveal else 1.0, 960, 600):
        lump(c, 880, 720, 1.5, not reveal)
        near = ease_out(b.t / 1.0) * 220
        sets.candle(c, 1500 - near, 760, b.t, 150)
    if reveal:
        sets.smoke(c, 760, 560, b.t, 0.8, "#9BC26A")


def zorp_winces(c, b):
    presenter(c, b, "facepalm", "worried")


def video_cook(c, b):
    sets.kitchen(c, "romance", window=False)
    sets.box(c, 200, 170, 1100, 800, "#3B3F55", 50, 12)
    screen = sets.box(c, 236, 206, 1064, 764, "#FFF3D6", 24, 8)
    c.save()
    c.clipPath(screen)
    person(c, "bald", 520, 880, 0.78, "thumb", "laugh")
    for hx, hy, hr in ((450, 232, 62), (520, 208, 74), (590, 232, 62)):  # chef's hat
        shape(c, oval(hx, hy, hr, hr), "#FFFFFF", 10)
    shape(c, rrect(520, 272, 190, 56, 12), "#FFFFFF", 10)
    shape(c, oval(850, 650, 150, 34), "#FFFFFF", 8)
    shape(c, smooth([(750, 646), (772, 560), (850, 530), (930, 560), (950, 646), (850, 664)]), "#E9A94E", 10)
    c.restore()
    things.label(c, 880, 330, "10 MIN", 90)
    person(c, "kevin", 1500, 960, 0.62, "stand", "happy", turn=-0.8, **DATE)


def smoky_kitchen(c, b):
    sets.kitchen(c, "romance", window=False)
    spin = b.t * 700
    sets.wall_clock(c, 420, 320, spin / 12, spin, 160)
    sets.stove(c, 1420, 720)
    sets.pan(c, 1400, 712, 1.4)
    person(c, "kevin", 900, 960, 0.64, "up" if b.said("three") else "stand", "shock" if b.said("three") else "sweat", **DATE)
    for i, (x, s) in enumerate(((1380, 1.9), (1150, 1.4), (1640, 1.3), (760, 1.1))):
        if b.t > i * 0.5:
            sets.smoke(c, x, 720, b.t + i * 0.7, s)
    if b.said("three"):
        popped(c, 420, 640, b.since("three"), things.label, 0, 0, "3 HOURS", 110)


def black_chicken(c, b):
    sets.studio(c)
    things.burnt_chicken(c, 960, 720, 2.4, b.t)


def bin_it(c, b):
    sets.kitchen(c, "romance", window=False)
    person(c, "kevin", 640, 960, 0.62, "up" if b.t < 0.5 else "stand", "angry", **DATE)
    k = min(1.0, b.t / 0.75)
    x, y = 760 + 560 * k, 520 - 330 * math.sin(math.pi * k) + 240 * k
    if k < 1:
        with moved(c, x, y, rot=k * 460):
            things.burnt_chicken(c, 0, 60, 0.8, b.t)
    sets.box(c, 1180, 700, 1470, 960, "#B9C0D8", 30, 10)
    sets.box(c, 1150, 660, 1500, 710, "#D5DAEA", 20, 10)


def pizza_photo(c, b):
    sets.studio(c)
    things.specimen(c, b, "pizza", "PIZZA", (0.02, 0.0, 0.98, 1.0), 920, 660, 720, 440)
    alien(c, 1560, 800, 0.54, "theory", "proud", mind=None)


def made_it(c, b):
    sets.dining(c, "romance")
    proud = b.said("'I")
    person(c, "kevin", 640, 1000, 0.64, "fold", "happy" if proud else "neutral", turn=0.6, **DATE)
    person(c, "jess", 1420, 1000, 0.64, "chin", "happy", turn=-0.6)
    sets.box(c, 420, 760, 1660, 800, "#FF9AA9", 18, 9)
    sets.box(c, 460, 800, 1620, 1090, "#FF7B8E", 10, 9)
    things.plate(c, 1010, 748, 1.1)
    things.pizza(c, 1010, 736, 0.9)
    things.pizza_box(c, 1450, 1010, 0.9)
    if proud:
        popped(c, 720, 200, b.since("'I"), things.say, 0, 0, "I made it myself.", -1, 76)


def doorbell(c, b):
    sets.dining(c, "romance")
    rang = b.said("doorbell")
    person(c, "kevin", 640, 1000, 0.64, "fold", "shock" if rang else "happy", turn=1.0 if rang else 0.6, **DATE)
    person(c, "jess", 1420, 1000, 0.64, "chin", "neutral" if rang else "happy", turn=0.8 if rang else -0.6)
    sets.box(c, 420, 760, 1660, 800, "#FF9AA9", 18, 9)
    sets.box(c, 460, 800, 1620, 1090, "#FF7B8E", 10, 9)
    things.plate(c, 1010, 748, 1.1)
    things.pizza(c, 1010, 736, 0.9)
    if rang:
        popped(c, 960, 190, b.since("doorbell"), things.label, 0, 0, "DING DONG", 112)


def pizza_man_figure(c, x, y, s):
    person(c, "bald", x, y, s, "carry", "happy")
    with moved(c, x, y - 600 * s, scale=s):  # his delivery cap
        shape(c, smooth([(-214, -108), (-170, -230), (0, -278), (170, -230), (214, -108), (0, -140)]), "#E8404D", 21)
        shape(c, smooth([(-30, -122), (140, -150), (330, -100), (180, -70)]), "#C42B3C", 19)


def pizza_man(c, b):
    sets.hallway(c, "romance", door=False)
    sets.box(c, 640, 150, 1280, 830, "#7A4E3C", 14, 11)
    sets.box(c, 690, 200, 1230, 830, "#2F2750", 8, 8)
    pizza_man_figure(c, 940, 940, 0.8)
    things.dip(c, 1190, 640, 1.5)
    if b.said("'you"):
        popped(c, 1500, 260, b.since("'you"), things.say, 0, 0, "You forgot your garlic dip.", -1, 68, 560)
    elif b.said("'Sorry,'"):
        popped(c, 1500, 260, b.since("'Sorry,'"), things.say, 0, 0, "Sorry,", -1, 90)


def turns_white(c, b):
    sets.studio(c, PAL[0])
    pale = b.t > 0.35
    closeup(c, "kevin", 960, 590, 1.2, "stand", "blank", tint="pale" if pale else None, **DATE)


def dips(c, b):
    sets.dining(c, "romance")
    person(c, "jess", 960, 1090, 0.82, "mouth", "happy", rot=math.sin(b.t * 5) * 3)
    sets.box(c, 220, 800, 1700, 840, "#FF9AA9", 18, 9)
    sets.box(c, 260, 840, 1660, 1090, "#FF7B8E", 10, 9)
    things.pizza(c, 640, 786, 1.0)
    things.dip(c, 1300, 792, 1.4)


def amazing_cook(c, b):
    sets.dining(c, "romance")
    person(c, "kevin", 520, 1000, 0.62, "stand", "blank", tint="pale", turn=0.7, **DATE)
    person(c, "jess", 1330, 1000, 0.68, "thumb", "happy", turn=-0.6)
    if b.said("amazing"):
        popped(c, 1150, 150, b.since("amazing"), things.say, 0, 0, "You're an amazing cook.", 1, 74, 900)


def zorp_worried(c, b):
    presenter(c, b, "think", "worried")


def battery(c, b):
    meter(c, b, 20, 40, "KEVIN'S BRAIN", "shock", tint="pale", **DATE)


LINES = {
    0: [(None, card), ("voice", invite)],
    1: [(None, twelve_plants), (("Then", 0, -0.1), gives)],
    2: [(None, zorp_ready), (("Instead,", 0, -0.1), smells)],
    3: [(None, lights_off)],
    4: [(None, no_electricity), (("so", 0, -0.1), plate_in_shadow)],
    5: [(None, candle_check), (("himself.", 0, 0.15), zorp_winces)],
    6: [(None, video_cook), (("In", 0, -0.1), smoky_kitchen), (("chicken", 0, -0.1), black_chicken)],
    7: [(None, bin_it), (("ordered", 0, -0.05), pizza_photo), (("'I", 0, -0.45), made_it)],
    8: [(None, doorbell), (("It", 0, -0.1), pizza_man), (5.65, turns_white)],
    9: [(None, dips), (("told", 0, -0.05), amazing_cook), (("I'm", 0, -0.05), zorp_worried), (6.3, battery)],
}
