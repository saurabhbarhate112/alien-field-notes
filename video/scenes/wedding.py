"""3. Planning the wedding."""
import math

from characters import props as P
from engine import face
from engine.ink import INK, WHITE, cel, fill, line, merged, oval, poly, quad, rrect, shape, smooth
from video import sets, things
from video.scenes.common import closeup, meter, presenter
from video.stage import alien, camera, ease_out, moved, person, popped, words

PAL = sets.PAL["wedding"]


def card(c, b):
    things.chapter_card(c, b, "wedding", ["PLANNING THE", "WEDDING"], ("rings", "cake", "flower", "heart", "bell", "rings"), 3)


def office_desk(c, x=520, expr="neutral", pose="stand", since=None, **kw):
    person(c, "kevin", x, 1120, 0.62, pose, expr, since, **kw)
    sets.desk(c, x, 800, 520)
    sets.monitor(c, x - 190, 800, 0.8)


def passes(c, b):
    sets.office(c)
    gone = b.said("That")
    x = 1860 - 960 * min(1.0, b.t / 2.3) - (900 * ease_out(b.since("That") / 1.0) if gone else 0)
    bob = abs(math.sin(b.t * 9)) * 18
    # she walks past behind his desk, so she is drawn first
    person(c, "jess", x, 880 - bob, 0.46, "wave" if b.said("'Hi,") and not gone else "stand", "happy", turn=-0.6)
    office_desk(c, 520, "love" if b.said("'Hi,") else "neutral", turn=0.7 if not gone else -0.2)
    if b.said("'Hi,") and not gone:
        popped(c, min(1500, x + 330), 250, b.since("'Hi,"), things.say, 0, 0, "Hi, Kevin.", -1, 80)


def behind_plant(c, b):
    sets.office(c, windows=False)
    peek = ease_out(b.t / 0.4)
    alien(c, 1090, 1000 - 90 * peek, 0.6, "notes", "sly", mind="on")
    sets.houseplant(c, 960, 960, 1.55, "#E8764F")


def notebook_hi(c, b):
    sets.studio(c)
    rows = [("HI.", None)] + ([("KEVIN.", "#E8517A")] if b.said("own") else [])
    things.notebook(c, 760, 520, rows, 150, 700, 620)
    pose, since = b.steps("notes", ("own", "theory"))
    alien(c, 1540, 800, 0.54, pose, "smug", since, mind="on")


def glazes(c, b):
    sets.studio(c, PAL[0])
    closeup(c, "kevin", 560, 660, 0.95, "chin", "love" if b.said("Kevin") else "blank")
    if not b.said("planned"):
        return
    k = ease_out(b.since("planned") / 0.7)
    for x, y, r in ((880, 520, 36), (990, 430, 56)):
        shape(c, oval(x, y, r * min(1.0, k * 2), r * 0.8 * min(1.0, k * 2)), "#FFFFFF", 10)
    if k > 0.3:
        grow = ease_out((k - 0.3) / 0.7)
        inside = things.cloud_frame(c, 1400, 400, 470 * grow, 330 * grow)
        if grow > 0.8:  # the first glimpse of the rest of their lives
            c.save()
            c.clipPath(inside)
            person(c, "kevin", 1260, 650, 0.36, "stand", "love", wear="wedding", turn=0.6)
            person(c, "jess", 1550, 650, 0.36, "stand", "happy", wear="wedding", turn=-0.6)
            face.heart(c, 1405, 300, 52, "#FF4F86", 9)
            c.restore()


def candle_dinner(c, b):
    sets.dream(c)
    person(c, "kevin", 520, 1090, 0.62, "chin", "love", turn=0.8)
    person(c, "jess", 1400, 1090, 0.62, "chin", "love", turn=-0.8)
    sets.table(c, 960, 800, 720, "#FFFFFF")
    sets.candle(c, 960, 800, b.t, 150)


def umbrella(c, x, y, s=1.0):
    with moved(c, x, y, scale=s):
        dome = smooth([(-330, 0), (-250, -140), (0, -210), (250, -140), (330, 0), (220, -30), (110, 4), (0, -30), (-110, 4), (-220, -30)])
        sets.seg(c, 0, -40, 0, 380, INK, 24)
        cel(c, dome, "#FF6F9C", "#E4487A", (-30, -20), 12)


def rain_dance(c, b):
    sets.studio(c, "#BFD6F5")
    sway = math.sin(b.t * 4.2) * 6
    lean = b.said("head")
    person(c, "kevin", 740, 940, 0.55, "reach", "sleep", rot=sway, turn=0.8)
    person(c, "jess", 1230, 940, 0.55, "reach", "sleep", rot=sway - (17 if lean else 0), turn=-0.8)
    sets.rain(c, b.t, 70)
    if lean:
        things.hearts(c, 960, 330, b.since("head"), 2, 140, 200, 40)


def umbrella_kiss(c, b):
    sets.studio(c, "#BFD6F5")
    umbrella(c, 960, 270, 1.5)
    lean = min(1.0, b.t / 0.8)
    person(c, "kevin", 640 + 60 * lean, 1130, 0.64, "stand", "kiss", turn=1.0, rot=7 * lean)
    person(c, "jess", 1310 - 60 * lean, 1130, 0.64, "stand", "kiss", turn=-1.0, rot=-7 * lean)
    sets.rain(c, b.t, 40)
    if b.said("Then", 0) and lean >= 1:
        face.heart(c, 960, 560, 46, "#FF4F86", 9)


def both_cry(c, b):
    sets.dream(c)
    her, him = b.said("cried,", 0), b.said("cried,", 1)
    person(c, "kevin", 640, 940, 0.56, "up" if him else "stand", "cry" if him else "happy", wear="wedding")
    person(c, "jess", 1280, 940, 0.56, "up" if her else "stand", "cry" if her else "happy", wear="wedding")


def cake(c, x, y, b, dab):
    shape(c, oval(x, y + 20, 360, 60), "#E2E6F5", 10)
    for dy, w, h in ((0, 560, 220), (-210, 400, 190), (-380, 260, 160)):
        cel(c, rrect(x, y + dy - h / 2, w, h, 40), "#FFF3E6", "#F5D9C8", (-26, -18), 12)
        for i in range(int(w // 90)):
            shape(c, oval(x - w / 2 + 70 + i * 90, y + dy - h + 14, 40, 34), "#FF9DC0", 8)
    for sx in (-1, 1):
        line(c, quad((x + sx * 110 - 50, y - 290), (x + sx * 110, y - 250), (x + sx * 110 + 50, y - 290)), INK, 16)
        drop = (b.t * 1.5 + sx * 0.25) % 1.0
        shape(c, smooth([(x + sx * 130, y - 260 + drop * 160 - 34), (x + sx * 130 + 24, y - 252 + drop * 160),
                         (x + sx * 130, y - 232 + drop * 160), (x + sx * 130 - 24, y - 252 + drop * 160)]), "#6FD3FF", 8)
    shape(c, oval(x, y - 205, 36, 40), "#5A1830", 10)
    if dab:
        shape(c, poly([(x + 130, y - 330), (x + 260, y - 300), (x + 210, y - 200), (x + 140, y - 230)]), "#BFE3FF", 10)


def cake_cries(c, b):
    sets.dream(c)
    cake(c, 960, 900, b, b.said("cried."))


def carries(c, b):
    sets.studio(c, "#FFD0DF")
    sets.block(c, 1140, 190, 1560, 900, "#8E4A72", 200)
    sets.block(c, -300, 900, 2220, 1200, "#F7B6CD", 0)
    for x in (1050, 1650):
        sets.candle(c, x, 900, b.t, 170)
    k = ease_out(b.t / max(1.0, b.dur - 0.3))
    x = 420 + 640 * k
    bob = abs(math.sin(b.t * 7)) * 14
    person(c, "kevin", x, 930 - bob, 0.66, "stand", "happy", wear="wedding", turn=-0.3)
    for x0, y0, x1, y1 in ((x - 130, 640, x - 150, 790), (x - 150, 790, x + 120, 830)):  # arms under her
        sets.seg(c, x0, y0 - bob, x1, y1 - bob, INK, 74)
        sets.seg(c, x0, y0 - bob, x1, y1 - bob, "#2F3350", 48)
    # held low across his arms, so both faces can be seen
    person(c, "jess", x + 300, 780 - bob, 0.38, "up", "love", rot=-72, wear="wedding")
    for hx, hy in ((x - 175, 700), (x + 130, 838)):  # his hands come round
        shape(c, oval(hx, hy - bob, 36, 36), "#F9C9A3", 12)
    for i in range(14):
        phase = (b.t * 0.35 + i * 0.071) % 1.0
        px = 200 + (i * 137) % 1500 + math.sin(phase * 9 + i) * 40
        shape(c, oval(px, phase * 1080, 22, 13, (i * 40 + phase * 300) % 360), "#FF6F9C", 6)


def eyes_meet(c, b):
    sets.dream(c)
    closeup(c, "kevin", 560, 590, 0.92, "stand", "love", turn=0.9, wear="wedding")
    closeup(c, "jess", 1370, 590, 0.92, "stand", "love", turn=-0.9, wear="wedding")


def both_asleep(c, b):
    sets.studio(c, "#6C5A94")
    sets.block(c, 240, 190, 1700, 940, "#FFFFFF", 60)
    sets.block(c, 280, 230, 640, 900, "#E8DCF5", 90)
    # flat on their backs side by side, heads on the pillow, shoes still on
    person(c, "kevin", 1590, 420, 0.43, "stand", "sleep", rot=-90, wear="wedding")
    person(c, "jess", 1590, 740, 0.43, "stand", "sleep", rot=-90, wear="wedding")
    things.zzz(c, 700, 330, b.t, 1.2)
    things.zzz(c, 760, 720, b.t + 0.5, 1.2)


def big_ears(c, x, y, s, skin="#BD7B50"):
    for sx in (-1, 1):
        shape(c, oval(x + sx * 262 * s, y, 92 * s, 112 * s), skin, 22 * s)
        line(c, quad((x + sx * 240 * s, y - 52 * s), (x + sx * 310 * s, y), (x + sx * 246 * s, y + 52 * s)), "#9E5F39", 18 * s)


def cloud_hair(c, x, y, s):
    puffs = ((-190, -110, 150), (-40, -210, 175), (130, -190, 165), (255, -60, 140), (-270, 20, 128), (270, 40, 120), (0, -40, 220))
    merged(c, [("path", oval(x + px * s, y + py * s, r * s, r * s)) for px, py, r in puffs], "#8A5330", 22 * s)


def children(c, b):
    sets.dream(c)
    if b.said("girl"):
        k = b.since("girl")
        with moved(c, 620, 960, scale=min(1.0, 0.5 + k * 4)):
            person(c, "jess", 0, 0, 0.52, "wave", "happy")
            big_ears(c, 0, -770 * 0.52, 0.52)
    if b.said("boy"):
        k = b.since("boy")
        with moved(c, 1300, 960, scale=min(1.0, 0.5 + k * 4)):
            cloud_hair(c, 0, -950 * 0.5, 0.5)
            person(c, "kevin", 0, 0, 0.5, "up", "happy")


def pancake(c, b):
    sets.dream(c)
    bounce = abs(math.sin(b.t * 6)) * 110 * max(0.0, 1 - b.t / 2.4)
    popped(c, 960, 800 - bounce, b.t, P.pancake_dog, 0, 0, scale=1.7)
    if b.said("Pancake."):
        popped(c, 960, 930, b.since("Pancake."), things.label, 0, 0, "PANCAKE", 100)


def nine_seconds(c, b):
    sets.studio(c)
    things.label(c, 960, 600, "9 SECONDS", 200)


def stapler_baby(c, b):
    sets.office(c)
    rock = math.sin(b.t * 3) * 5
    person(c, "kevin", 960, 1200, 0.82, "hold", "cry", rot=rock)
    with moved(c, 960 + rock * 6, 1200 - 470 * 0.82, rot=rock * 2):
        sets.stapler(c, 0, 0, 1.5)
    sets.desk(c, 960, 960, 900)


def battery(c, b):
    meter(c, b, 55, 70, "KEVIN'S BRAIN", "cry")


LINES = {
    0: [(None, card), ("voice", passes)],
    1: [(None, behind_plant), (("Two", 0, -0.1), notebook_hi)],
    2: [(None, glazes)],
    3: [(None, candle_dinner), (("then", 0, -0.05), rain_dance), (("Then", 1, -0.05), umbrella_kiss)],
    4: [(None, both_cry), (("even", 0, -0.05), cake_cries)],
    5: [(None, carries), (("She", 0, -0.05), eyes_meet), (("both", 0, -0.05), both_asleep)],
    6: [(None, children), (("and", 0, 0.0), pancake)],
    7: [(None, nine_seconds), (("He", 0, -0.05), stapler_baby), (6.55, battery)],
}
