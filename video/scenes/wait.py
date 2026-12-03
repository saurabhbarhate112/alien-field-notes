"""1. Waiting for a reply."""
import math

from engine.ink import INK, WHITE, fill, line, oval, poly, quad, rrect, shape
from video import sets, things
from video.scenes.common import closeup, meter, presenter, selfie
from video.stage import W, alien, camera, ease_out, moved, person, popped, words

NIGHT = sets.PAL["wait"][0]


def card(c, b):
    things.chapter_card(c, b, "wait", ["WAITING FOR", "A REPLY"], ("phone", "clock", "dots", "mail", "heart", "phone"), 1)


def typing_careful(c, b):
    sets.kitchen(c, "wait")
    press = b.said("small") and b.flip(3)
    person(c, "kevin", 960, 1230, 0.85, "phone", "blank" if b.said("sent") else "neutral", look=(0, 0.7))
    if press:
        popped(c, 1230, 800, 0.2, words, "tap", 0, 0, 70, WHITE, INK, 0.18)
    sets.table(c, 960, 900, 1100)


def phone_hey(c, b):
    sets.studio(c, NIGHT)
    full = "Hey, how was your day?"
    if b.said("'Hey,"):
        things.phone_screen(c, [(full, True)])
    else:
        things.phone_screen(c, [], full[:int(b.t * 22)])


def phone_down(c, b):
    sets.kitchen(c, "wait")
    away = b.said("not")
    person(c, "kevin", 760, 1230, 0.85, "fold", "sleep" if away else "neutral", b.since("not") if away else None,
           turn=-0.8 if away else 0.0)
    sets.table(c, 960, 880, 1200)
    with moved(c, 1330, 862):
        shape(c, rrect(0, 0, 190, 40, 14), "#3B3F55", 9)


def eye_slides(c, b):
    with camera(c, 1.55, 880, 520):
        sets.kitchen(c, "wait")
        person(c, "kevin", 760, 1230, 0.85, "fold", "blank", look=(1.0, 0.5), turn=0.3)
        sets.table(c, 960, 880, 1200)
        with moved(c, 1330, 862):
            shape(c, rrect(0, 0, 190, 40, 14), "#3B3F55", 9)


def four_seconds(c, b):
    sets.studio(c)
    popped(c, 820, 620, b.t, things.label, 0, 0, "4 SECONDS", 170)
    person(c, "kevin", 1660, 900, 0.42, "phone", "happy")


def cooking(c, b):
    sets.kitchen(c, "wait", window=False)
    sets.stove(c, 1380, 720)
    sets.pan(c, 1360, 712, 1.2)
    sets.smoke(c, 1350, 660, b.t + 1.0, 1.2)
    person(c, "kevin", 720, 1060, 0.6, "phone", "love")


def brushing(c, b):
    sets.bathroom(c)
    person(c, "kevin", 880, 1190, 0.82, "phone", "love")
    jiggle = math.sin(b.t * 28) * 22
    with moved(c, 880 + jiggle, 1190 - 770 * 0.82, rot=-8):
        shape(c, rrect(150, 0, 250, 34, 16), "#4FD0B0", 9)
        shape(c, rrect(30, -20, 60, 30, 8), "#FFFFFF", 8)
    for i, (dx, dy) in enumerate(((-30, 20), (14, 34), (46, 8))):
        shape(c, oval(880 + dx, 1190 - 745 * 0.82 + dy, 22, 20), "#FFFFFF", 7)


def shower(c, b):
    sets.bathroom(c)
    person(c, "kevin", 960, 1160, 0.74, "phone", "love", wear="towel")
    with moved(c, 960, 1160 - 400 * 0.74):  # the plastic bag around the phone
        fill(c, rrect(0, -6, 150, 215, 36), "#FFFFFF", 0.35)
        line(c, rrect(0, -6, 150, 215, 36), INK, 8)
        line(c, quad((-60, -96), (0, -76), (60, -96)), "#4C8DFF", 12)
    sets.seg(c, 1300, 90, 1480, 90, "#9AA6C0", 30)
    shape(c, poly([(1230, 90), (1330, 90), (1360, 170), (1200, 170)]), "#C9D2E3", 9)
    for i in range(16):
        phase = (b.t * 1.7 + i * 0.173) % 1.0
        x = 1280 - phase * (140 + (i % 5) * 70)
        y = 200 + phase * 780
        sets.seg(c, x, y, x - 8, y + 36, "#6FC3FF", 10)


def two_hours(c, b):
    sets.kitchen(c, "wait", window=False)
    buzzing = b.said("sound.")
    shake = math.sin(b.t * 60) * 10 if buzzing else 0
    spin = b.t * 520
    sets.wall_clock(c, 380, 290, 200 + spin / 12, spin, 130)
    person(c, "kevin", 780, 1260, 0.82, "chin", "shock" if buzzing else "sad")
    sets.table(c, 960, 860, 1300)
    with moved(c, 1330 + shake, 842, rot=shake):
        shape(c, rrect(0, 0, 200, 40, 14), "#BDE9FF" if buzzing else "#3B3F55", 9)
    if buzzing:
        things.label(c, 1380, 700, "BZZ!", 110, WHITE)


def dash(c, b):
    sets.kitchen(c, "wait")
    k = ease_out(b.t / max(0.4, b.dur))
    x = 260 + 1150 * k
    things.motion_lines(c, x - 170, 640, 5, 230, 90, -1, WHITE)
    person(c, "kevin", x, 880 - 60 * math.sin(math.pi * k), 0.55, "up", "love", rot=14, turn=0.7, wear="towel")


def face_lit(c, b):
    sets.studio(c, "#FFF3B0")
    closeup(c, "kevin", 960, 600, 1.15, "phone", "love")
    things.hearts(c, 420, 760, b.t, 3, 150, 420, 52)
    things.hearts(c, 1500, 760, b.t + 0.3, 3, 150, 420, 52)


def mom_msg(c, b):
    sets.studio(c, NIGHT)
    things.phone_screen(c, [("did you eat dinner?", False)], "", name="MOM")


def flat_face(c, b):
    sets.studio(c)
    closeup(c, "kevin", 960, 560, 1.2, "stand", "blank")


def zorp_shocked(c, b):
    pose, since = b.steps("stand", ("seen", "facepalm"), ("own", "panic"))
    presenter(c, b, pose, "shock", since)
    if b.said("angry"):
        popped(c, 640, 520, b.since("angry"), lambda cv: closeup(cv, "kevin", 0, 0, 0.55, "stand", "angry"))


def home(c, b):
    pose, since = b.steps("wave", ("I", "shrug"))
    selfie(c, b, pose, "confused", since)


def records(c, b):
    sets.studio(c)
    words(c, "MOM'S RECORDS", 960, 190, 100, INK, None, 0)

    def baby(cv):
        shape(cv, oval(0, 0, 140, 140), "#F9C9A3", 11)
        line(cv, quad((0, -136), (40, -200), (10, -196)), INK, 14)
        for sx in (-1, 1):
            fill(cv, oval(sx * 48, -6, 15, 18), INK)
        shape(cv, oval(0, 64, 40, 30), "#FF8FB1", 10)
        shape(cv, oval(0, 64, 16, 12), "#FFFFFF", 8)

    def spoon(cv):
        with moved(cv, 0, 0, rot=-35):
            shape(cv, rrect(0, 70, 46, 220, 23), "#CBD4E6", 11)
            shape(cv, oval(0, -80, 80, 108), "#CBD4E6", 11)
            fill(cv, oval(0, -84, 56, 78), "#FFB03B")

    def asked(cv):
        things.say(cv, 0, 0, "dinner?", -1, 76)

    for x, cue, draw, caption in ((360, "birth", baby, "1. made him"), (930, "fed", spoon, "2. fed him, 18 years"), (1540, "Then", asked, "3. asked about dinner")):
        if b.said(cue):
            popped(c, x, 530, b.since(cue), draw)
            words(c, caption, x, 800, 48, INK, None, 0)


def kevin_glares(c, b):
    sets.studio(c, "#FFD9D9")
    closeup(c, "kevin", 960, 590, 1.2, "fold", "angry", look=(0, 0.5))


def sulk(c, b):
    sets.kitchen(c, "wait")
    turned = b.said("answer")
    person(c, "kevin", 760, 1230, 0.85, "fold", "angry" if turned else "blank", b.since("answer") if turned else None, turn=-0.6)
    sets.table(c, 960, 880, 1200)
    with moved(c, 1330, 862):
        shape(c, rrect(0, 0, 190, 40, 14), "#3B3F55" if turned else "#BDE9FF", 9)


def strange(c, b):
    presenter(c, b, "think", "confused", b.t, mind="question")


def battery(c, b):
    meter(c, b, 85, 100, "KEVIN'S BRAIN", "sad")


LINES = {
    0: [(None, card), ("voice", typing_careful), (("It", 1, -0.1), phone_hey)],
    1: [(None, phone_down), (("He", 1, -0.3), eye_slides), (("four", 0, -0.05), four_seconds)],
    2: [(None, cooking), (("He", 2, -0.1), brushing), (("He", 4, -0.1), shower)],
    3: [(None, two_hours), (("Kevin", 0, -0.1), dash), (("and", 0, 0.0), face_lit)],
    4: [(None, mom_msg), (1.05, flat_face)],
    5: [(None, zorp_shocked)],
    6: [(None, home), (("I", 1, -0.1), records), (("Then", 0, 0.5), kevin_glares)],
    7: [(None, sulk), (("Strange!", 0, -0.05), strange), (2.65, battery)],
}
