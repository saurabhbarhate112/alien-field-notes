"""2. Writing one answer."""
import math

from engine.ink import INK, WHITE, fill, line, oval, poly, quad, rrect, shape, smooth
from video import sets, things
from video.scenes.common import closeup, meter, presenter
from video.stage import alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["write"]


def card(c, b):
    things.chapter_card(c, b, "write", ["WRITING ONE", "ANSWER"], ("pencil", "dots", "ball", "phone", "ball", "pencil"), 2)


def reply_arrives(c, b):
    sets.studio(c, PAL[0])
    things.phone_screen(c, [("Hey, how was your day?", True)] + ([("It was good. How was yours?", False)] if b.said("'It") else []),
                        clock="23:57")


def zorp_easy(c, b):
    pose, since = b.steps("stand", ("easy,", "shrug"))
    presenter(c, b, pose, "smug", since)


def paper_sheet(c, x, y, rot, lines_=3, s=1.0):
    with moved(c, x, y, rot=rot, scale=s):
        shape(c, rrect(0, 0, 170, 210, 10), "#FFFFFF", 8)
        for i in range(lines_):
            sets.seg(c, -56, -56 + i * 42, 56 - (i % 2) * 30, -56 + i * 42, "#B8B0CC", 10)


def his_day(c, b):
    sets.studio(c)
    words(c, "KEVIN'S DAY", 960, 190, 100, INK, None, 0)
    for i, (x, cue) in enumerate(((410, "Kevin"), (960, "day,"), (1510, "there"))):
        if not b.said(cue):
            continue
        with moved(c, x, 560, scale=0.7 + 0.3 * min(1.0, b.since(cue) / 0.15)):
            frame = rrect(0, 0, 470, 520, 36)
            fill(c, frame, ("#FFF0C2", "#D9ECFF", "#E3F6DD")[i])
            line(c, frame, INK, 9)
            c.save()
            c.clipPath(frame)
            if i == 0:  # breakfast
                person(c, "kevin", 0, 560, 0.52, "stand", "happy")
                sets.toast(c, 120, 220, 0.8)
            elif i == 1:  # work
                person(c, "kevin", 0, 560, 0.52, "stand", "blank")
                sets.monitor(c, 130, 240, 0.8)
            else:  # a nap on the way home
                person(c, "kevin", 0, 560, 0.52, "stand", "sleep", rot=-8)
                things.zzz(c, 80, -90, b.t, 0.8)
            c.restore()


def bed_scene(c, expr, pose="phone", since=None, band=False, **kw):
    sets.bedroom(c, "write")
    sets.headboard(c, 1060)
    person(c, "kevin", 1060, 1230, 0.74, pose, expr, since, band=band, **kw)
    sets.blanket(c, 1060, 905, "#7FA8F0")


def sits_up(c, b):
    up = ease_out(b.t / 0.5)
    sets.bedroom(c, "write")
    sets.headboard(c, 1060)
    person(c, "kevin", 1060, 1430 - 200 * up, 0.74, "phone" if b.said("held") else "stand", "neutral",
           b.since("held") if b.said("held") else None, look=(0, 0.6))
    sets.blanket(c, 1060, 905, "#7FA8F0")


def thinks_hard(c, b):
    close = b.said("seen")
    with camera(c, 1.35 if close else 1.0, 1060 if close else 960, 470 if close else 540):
        bed_scene(c, "wince", "phone", band=True)
        for side in (-1, 1):
            sets.smoke(c, 1060 + side * 200, 540, b.t + (side + 1) * 0.4, 0.8, "#FFFFFF", 4)


def types_good(c, b):
    sets.studio(c, PAL[0])
    if b.said("care."):
        shown = "Good."[:max(0, 5 - int(b.since("care.") * 14))]
    elif b.said("'Good,'"):
        shown = "Good."
    else:
        shown = "Go"[:int(b.t * 5)]
    things.phone_screen(c, [("It was good. How was yours?", False)], shown, clock="23:58")


def types_long(c, b):
    sets.studio(c, PAL[0])
    story = ("So my day was good! I woke up at seven but then I stayed in bed until seven twenty. Then I had toast. "
             "At work there was a meeting about the other meeting. For lunch I had a sandwich, with the good cheese, "
             "and then another small sandwich, and after that I looked out of the window for a while")
    n = int(len(story) * min(1.0, b.t / max(0.5, b.when("much.") - 0.1)))
    size = max(0, n)
    scroll = max(0.0, size - 150) * 2.1
    things.phone_screen(c, [("It was good. How was yours?", False)] + ([(story[:size], True)] if size else []),
                        "", clock="00:09", scroll=scroll)


def bites_blanket(c, b):
    sets.bedroom(c, "write")
    sets.headboard(c, 960)
    wob = math.sin(b.t * 22) * 6
    person(c, "kevin", 960 + wob, 1330, 0.9, "mouth", "wince")
    sets.blanket(c, 960, 800, "#7FA8F0")
    shape(c, smooth([(780, 830), (870, 660), (960, 700), (1050, 660), (1140, 830), (960, 900)]), "#7FA8F0", 11)


def drafts(c, b):
    sets.studio(c, PAL[0])
    for i, (x, y, rot) in enumerate(((250, 300, -14), (480, 700, 10), (1500, 260, 12), (1690, 660, -8), (300, 900, 18),
                                     (1380, 860, -16), (1660, 940, 6), (260, 620, -9))):
        if b.t > i * 0.22:
            paper_sheet(c, x, y, rot, 3 + i % 2)
    casual = b.said("had")
    person(c, "kevin", 960, 1000, 0.62, "hair" if casual else "hold", "happy" if casual else "wince",
           b.since("had") if casual else None, band=True)
    if casual:
        popped(c, 960, 190, b.since("had"), things.label, 0, 0, "40 MINUTES", 110)


def sends(c, b):
    sets.studio(c, PAL[0])
    if b.said("haha.'"):
        things.phone_screen(c, [("It was good. How was yours?", False), ("Pretty good, haha.", True)], "", clock="00:31")
    else:
        typed = "Pretty good, haha."
        n = int(len(typed) * max(0.0, min(1.0, b.since("sent:") / 0.9)))
        things.phone_screen(c, [("It was good. How was yours?", False)], typed[:n], clock="00:31")


def zorp_reads(c, b):
    presenter(c, b, "think", "confused" if b.said("nothing") else "sly", b.since("nothing") if b.said("nothing") else None)
    things.say(c, 640, 330, "It was good. How was yours?", -1, 56, 560)
    if b.said("twice,"):
        popped(c, 740, 620, b.since("twice,"), things.say, 0, 0, "Pretty good, haha.", 1, 66)


def haha_note(c, b):
    sets.studio(c)
    rows = [("HAHA", None)]
    if b.said("frightened."):
        rows.append(("= FEAR", "#E8404D"))
    things.notebook(c, 760, 520, rows, 130, 720, 640)
    alien(c, 1540, 800, 0.54, "point_side" if False else "theory", "proud" if b.said("frightened.") else "smug", mind="on")


def throws(c, b):
    sets.bedroom(c, "write")
    sets.headboard(c, 760)
    gone = b.said("threw")
    person(c, "kevin", 760, 1230, 0.74, "up" if gone else "phone", "shock" if gone else "blank",
           b.since("threw") if gone else None)
    sets.blanket(c, 760, 905, "#7FA8F0")
    if gone:
        k = min(1.0, b.since("threw") / 1.1)
        x, y = 900 + 800 * k, 600 - 420 * math.sin(math.pi * k) + 240 * k
        with moved(c, x, y, rot=k * 720):
            shape(c, rrect(0, 0, 120, 210, 26), "#3B3F55", 10)
            fill(c, rrect(0, -4, 90, 160, 12), "#BDE9FF")


def hides(c, b):
    sets.bedroom(c, "write")
    sets.headboard(c, 960)
    tremble = math.sin(b.t * 34) * 5
    curl = ((0, 0), (4, -170), (210, -180), (140, -60))
    from engine.ink import merged, taper
    with moved(c, 960 + tremble, 545):
        merged(c, taper(*curl, 44, 15), "#8A5330", 18)
    sets.blanket(c, 960 + tremble, 860, "#7FA8F0", 250, 380)


def battery(c, b):
    meter(c, b, 70, 85, "KEVIN'S BRAIN", "wince")


LINES = {
    0: [(None, card), ("voice", reply_arrives)],
    1: [(None, zorp_easy), (("Kevin", 0, -0.1), his_day)],
    2: [(None, sits_up), (("started", 0, -0.1), thinks_hard)],
    3: [(None, types_good), (("So", 0, -0.1), types_long), (("but", 1, -0.1), bites_blanket)],
    4: [(None, drafts)],
    5: [(None, sends)],
    6: [(None, zorp_reads), (("As", 0, -0.1), haha_note)],
    7: [(None, throws), (("hid", 0, -0.1), hides), (4.75, battery)],
}
