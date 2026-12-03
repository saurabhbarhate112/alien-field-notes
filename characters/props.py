"""Recurring objects. Each is drawn centred on the point given, unless noted."""
from engine import face
from engine.ink import INK, WHITE, cel, fill, font, line, merged, oval, poly, quad, rrect, shape, smooth, text


def battery(c, x, y, percent, label="KEVIN'S BRAIN"):
    """The progress bar: how much brain is left. 640 wide."""
    colour = "#3FD07A" if percent > 50 else "#FFC233" if percent > 20 else "#FF4F5E"
    shape(c, rrect(x + 318, y, 44, 104, 16), "#CBD4E6", 18)
    shape(c, rrect(x - 14, y, 624, 230, 48), WHITE, 24)
    width = max(34, 570 * percent / 100)
    fill(c, rrect(x - 299 + width / 2, y, width, 178, min(30, width / 2)), colour)
    text(c, f"{percent}%", x - 14, y + 42, font("ARLRDBD.TTF", 118), INK)
    text(c, label, x, y - 150, font("ARLRDBD.TTF", 58), INK)


def rec_frame(c, w, h, label="LIVE FROM EARTH", to="TO: PLANET DELULULAND"):
    """Zorp's own camera: corner brackets, the red dot and where the video is going. Origin top left."""
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x, y = 46 + sx * (w - 92), 46 + sy * (h - 92)
        dx, dy = (1 if sx == 0 else -1), (1 if sy == 0 else -1)
        corner = poly([(x + dx * 90, y), (x, y), (x, y + dy * 90)], False)
        line(c, corner, INK, 30)
        line(c, corner, WHITE, 14)
    shape(c, oval(112, 118, 26, 26), "#FF3B4E", 12)
    for string, x, y, align in (("REC", 158, 136, "left"), (label, w - 96, 136, "right"), (to, w / 2, h - 82, "center")):
        f = font("ARLRDBD.TTF", 52)
        width = f.measureText(string)
        left = {"left": x, "center": x - width / 2, "right": x - width}[align]
        shape(c, rrect(left + width / 2, y - 18, width + 40, 74, 20), "#2B2E42", 0)
        text(c, string, x, y, f, WHITE, align)


def mom_message(c, x, y, message="did you eat?", sender="MOM"):
    shape(c, rrect(x, y, 640, 190, 40), WHITE, 20)
    shape(c, oval(x - 225, y, 62, 62), "#FF8FB1", 16)
    face.heart(c, x - 225, y + 2, 28, WHITE, 0)
    text(c, sender, x - 135, y - 14, font("ARLRDBD.TTF", 52), INK, "left")
    text(c, message, x - 135, y + 52, font("segoeuib.ttf", 46), "#5B5368", "left")


def pancake_dog(c, x, y):
    """The imaginary dog. Origin is between its feet; about 330 wide."""
    fill(c, oval(x, y + 4, 190, 24), "#2A1E4A", 0.12)
    merged(c, [("stroke", quad((x + 120, y - 90), (x + 215, y - 120), (x + 190, y - 196)), 30)], "#E8A94E", 20)
    for dx in (-100, -45, 45, 100):
        merged(c, [("path", rrect(x + dx, y - 26, 46, 62, 22))], "#E8A94E", 20)
    cel(c, oval(x, y - 112, 152, 92), "#F4BD63", "#DE9A3E", (-26, -26), 20)
    for s in (-1, 1):
        shape(c, smooth([(x - 40 + s * 78, y - 262), (x - 40 + s * 124, y - 216), (x - 40 + s * 100, y - 150),
                         (x - 40 + s * 62, y - 200)]), "#B5712E", 18)
    cel(c, oval(x - 40, y - 200, 100, 86), "#F9CC7C", "#E8A94E", (-20, -22), 20)
    shape(c, rrect(x - 38, y - 292, 62, 36, 10), "#FFE27A", 13)  # the pat of butter
    for s in (-1, 1):
        fill(c, oval(x - 40 + s * 38, y - 212, 13, 16), INK)
        fill(c, oval(x - 36 + s * 38, y - 218, 5, 5), WHITE)
    fill(c, oval(x - 40, y - 180, 18, 13), INK)
    face.mouth(c, x - 40, y - 154, 64, "cat", 18)


def string_board(c, x, y, word="ok."):
    """The war room: one word, printed, with red string. 760 x 520."""
    shape(c, rrect(x, y, 760, 520, 26), "#C99A63", 22)
    spots = ((-255, -150), (250, -160), (-262, 140), (258, 132), (0, -178), (10, 176))
    for sx, sy in spots:
        line(c, poly([(x, y), (x + sx, y + sy)], False), "#E8404D", 10)
    shape(c, rrect(x, y, 300, 196, 12), WHITE, 16)
    text(c, word, x, y + 32, font("segoeuib.ttf", 104), INK)
    for i, (sx, sy) in enumerate(spots):
        shape(c, rrect(x + sx, y + sy, 124, 96, 10), "#FFF3C4" if i % 2 else WHITE, 12)
        text(c, ("?", "!", "?!", "??", "...", "?")[i], x + sx, y + sy + 22, font("ARLRDBD.TTF", 60), INK)
        shape(c, oval(x + sx, y + sy - 48, 15, 15), "#E8404D", 9)


def rock(c, x, y):
    """The gift. Origin is the middle of its base; about 640 wide, with a bow."""
    fill(c, oval(x, y + 4, 330, 36), "#2A1E4A", 0.16)
    body = smooth([(x - 300, y - 60), (x - 318, y - 250), (x - 196, y - 420), (x - 10, y - 470), (x + 190, y - 424),
                   (x + 316, y - 262), (x + 296, y - 74), (x + 130, y - 4), (x - 140, y - 8)])
    cel(c, body, "#A9ADBF", "#80849B", (-46, -42), 24)
    for dx, dy, rx, ry in ((-178, -262, 56, 42), (130, -150, 70, 50), (170, -330, 34, 26), (-90, -90, 40, 24)):
        shape(c, oval(x + dx, y + dy, rx, ry), "#8E92A8", 16)
    for s in (-1, 1):
        shape(c, smooth([(x, y - 478), (x + s * 120, y - 566), (x + s * 176, y - 494), (x + s * 118, y - 432)]), "#FF6F9C", 20)
        shape(c, poly([(x, y - 462), (x + s * 74, y - 372), (x + s * 24, y - 364)]), "#FF6F9C", 18)
    shape(c, oval(x, y - 474, 46, 40), "#E4487A", 19)


def bubble(c, x, y, message, mine=False, size=58):
    """A chat bubble: how humans 'speak'. Generic, not any real app."""
    f = font("segoeuib.ttf", size)
    w, h = f.measureText(message) + 74, size * 1.9
    colour, ink = ("#4C8DFF", WHITE) if mine else ("#ECEEF5", INK)
    tail = 1 if mine else -1
    shape(c, poly([(x + tail * (w / 2 - 58), y + h / 2 - 22), (x + tail * (w / 2 + 6), y + h / 2 + 26),
                   (x + tail * (w / 2 - 6), y + h / 2 - 40)]), colour, 15)
    shape(c, rrect(x, y, w, h, h / 2.2), colour, 15)
    fill(c, rrect(x + tail * (w / 2 - 46), y + h / 2 - 26, 44, 34, 12), colour)
    text(c, message, x, y + size * 0.34, f, ink)
