"""Opening: the toast, Zorp's hello, Kevin and Jess, the diagnosis, the promise, the battery."""
import math

from video import sets, things
from video.scenes.common import big_screen, folk, meter, popcorn, presenter, selfie
from video.stage import alien, camera, ease_out, person, popped, words


def kevin_at_table(c, b, expr, curl=0.0, hour=105, minute=0.0):
    sets.kitchen(c)
    sets.wall_clock(c, 1500, 300, hour, minute, 110)
    sets.chair_back(c, 800, 850)
    person(c, "kevin", 800, 1215, 0.82, "chin", expr, turn=0.25)
    sets.table(c, 940, 780, 1000)
    sets.toast(c, 1200, 800, 1.15, curl)


def toast_smile(c, b):
    close = b.said("eleven")
    with camera(c, 1.12 if close else 1.0, 940 if close else 960, 570 if close else 540):
        kevin_at_table(c, b, "love" if b.said("his") else "sleep", 0.0, 105, b.t * 8)
    if close:
        popped(c, 330, 690, b.since("eleven"), things.label, 0, 0, "11 MINUTES", 84)


def toast_cold(c, b):
    spin = b.t * 900
    with camera(c, 1.5, 1190, 590):
        kevin_at_table(c, b, "love", min(1.0, b.t / 1.0), 105 + spin / 12, spin)


def hello(c, b):
    pose, since = b.steps("wave", ("It's", "salute"))
    selfie(c, b, pose, "proud", since)
    if b.said("Zorp,"):
        popped(c, 330, 820, b.since("Zorp,"), words, "ZORP", 0, 0, 120, "#FFFFFF", None, 0)


def earth(c, b):
    sets.studio(c)
    things.specimen(c, b, "earth", "EARTH", (0.02, 0.02, 0.98, 0.98), 660, 660, 720, 430)
    pose, since = b.steps("stand", ("study", "notes"))
    alien(c, 1480, 800, 0.54, pose, "smug", since, mind="on")


def name_kevin(c, b):
    sets.studio(c)
    said = b.said("Kevin.")
    person(c, "kevin", 960, 900, 0.5, "wave" if said else "stand", "happy" if said else "neutral",
           b.since("Kevin.") if said else None)
    if said:
        popped(c, 1450, 460, b.since("Kevin."), things.label, 0, 0, "KEVIN", 130)


def jess_smiles(c, b):
    sets.studio(c, "#FFE3EE")
    sway = math.sin(b.t * 3.2) * 3.5  # slow motion: the hair sails
    pose, since = b.steps("stand", ("him,", "wave"))
    person(c, "jess", 760, 1190, 0.82, pose, "happy", since, rot=sway)
    things.hearts(c, 1130, 700, b.t, 3, 170, 360, 36)
    if b.said("Jess"):
        popped(c, 1500, 480, b.since("Jess"), things.label, 0, 0, "JESS", 130)


def doorframe(c, b):
    sets.office(c, "hook", windows=False)
    bump = b.when("hasn't") + 0.15
    hit = b.t - bump
    door_x = 1260
    sets.box(c, door_x - 26, 200, door_x + 300, 900, "#9A7150", 12, 9)
    sets.box(c, door_x + 36, 262, door_x + 238, 900, "#4A3B5E", 6, 8)
    if hit < 0:
        x = 420 + (door_x - 560) * min(1.0, b.t / max(0.1, bump))
        person(c, "kevin", x, 900 - abs(math.sin(b.t * 9)) * 24, 0.5, "stand", "love", rot=math.sin(b.t * 9) * 3, turn=0.7)
    else:
        bounce = max(0.0, 1 - hit / 0.35)
        person(c, "kevin", door_x - 160 - 70 * bounce, 900, 0.5, "stand", "love", rot=-10 * bounce, turn=0.4)
        if hit < 0.6:
            things.impact(c, door_x - 26, 500, 0.62, "BONK")
        else:
            things.stars(c, door_x - 160, 300, b.t, 3, 120)


def diagnosis(c, b):
    presenter(c, b, "stand", "doomed" if b.said("terrible.") else "worried",
              mind="droop" if b.said("terrible.") else None)
    drop = ease_out((b.t - b.when("is")) / 0.5) * 60
    things.thermometer(c, 760, 660 + drop, 1.2, 0.96)


def likes_her(c, b):
    sets.studio(c)
    if not b.said("likes"):
        with camera(c, 1.0, 960, 540):
            alien(c, 960, 1010, 0.78, "stand", "deadpan", mind="droop")
        return
    since = b.since("likes")
    person(c, "kevin", 560, 880, 0.5, "chin", "love", turn=0.7)
    person(c, "jess", 1360, 880, 0.5, "stand", "happy", turn=-0.5)
    popped(c, 960, 520, since, things.icon, "heart", "#FF4F86", "#FFFFFF", scale=1.3)


def big_title(c, b):
    things.chapter_card(c, b, "title", ["EVERY WEIRD THING", "HUMANS DO", "WHEN THEY LIKE SOMEONE"],
                        ("heart", "phone", "flower", "shoe", "slice", "lips"), accent=(1, "#FFE55C"))


def home_watches(c, b):
    worried, uneasy = b.said("trouble."), b.said("because")
    sets.alien_world(c, b.t)

    def on_screen():
        sets.rect(c, 500, 0, 1500, 800, "#FFFFFF")
        person(c, "kevin", 820, 650, 0.32, "up" if uneasy else "phone", "cry" if uneasy else "love")
        person(c, "jess", 1100, 650, 0.32, "stand", "happy")

    big_screen(c, 960, 330, 800, 430, on_screen)
    mood = "worried" if worried else ("confused" if uneasy else "proud")
    for x, skin, shade, outfit in ((480, "#C99CF0", "#A877D0", "hoodie"), (960, "#FFB36B", "#E08F45", "professor"),
                                   (1440, "#9BE07A", "#74BE55", "explorer")):
        folk(c, x, 1010, 0.4, skin, shade, outfit, "panic" if worried else "stand", mood, mind="on")
    popcorn(c, 720, 1000, 1.0)


def battery_full(c, b):
    percent = min(100, round(100 * ease_out((b.t - b.when("his")) / max(0.4, b.when("hundred") - b.when("his")))))
    meter(c, b, percent if b.said("his") else 0, None, "KEVIN'S BRAIN", "love")


LINES = {
    0: [(None, toast_smile), ("and", toast_cold)],
    1: [(None, hello), (("sent", 0, -0.1), earth)],
    2: [(None, name_kevin), ("Last", jess_smiles), (("and", 0, -0.1), doorframe)],
    3: [(None, diagnosis), (("Kevin", 0, -0.1), likes_her)],
    4: [(None, big_title), (("Please", 0, -0.1), home_watches)],
    5: [(None, battery_full)],
}
