"""Render the picture (no sound).

    python -m video.render movie hook            out/video/hook.mp4
    python -m video.render stills hook           out/stills/hook.png, a contact sheet of every shot
    python -m video.render frame 12.5            out/frame.png, one moment of the whole film
"""
import argparse
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import skia

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.ink import font, paint  # noqa: E402
from video.board import SECTIONS, shots  # noqa: E402
from video.cues import ROOT, timeline  # noqa: E402
from video.stage import FPS, H, W, Beat  # noqa: E402

STEP = 12  # drawings change at most this many times a second, like hand animation on twos and threes


def surface():
    info = skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
    return skia.Surface.MakeRaster(info)


def draw(s, shot, t):
    start, end, fn, line, name = shot
    c = s.getCanvas()
    c.restoreToCount(1)
    c.clear(skia.ColorWHITE)
    c.save()
    try:
        fn(c, Beat(t, end - start, start, line))
    except Exception as error:
        raise RuntimeError(f"shot {name} failed at {t:.2f}s: {error!r}") from error
    c.restore()


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def movie(section, crf=17):
    sec, board = shots(section)
    first, last = round(sec["start"] * FPS), round(sec["end"] * FPS)
    out = ROOT / "out" / "video" / f"{section}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    pipe = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                             "-pix_fmt", "yuv420p", "-g", str(FPS * 2), str(out)], stdin=subprocess.PIPE)
    s, key, data, drawn, k, began = surface(), None, b"", 0, 0, time.time()
    for frame in range(first, last):
        now = frame / FPS
        while k + 1 < len(board) and round(board[k + 1][0] * FPS) <= frame:
            k += 1
        t = math.floor(max(0.0, now - board[k][0]) * STEP + 1e-6) / STEP
        if (k, t) != key:
            key = (k, t)
            draw(s, board[k], t)
            data = s.makeImageSnapshot().tobytes()
            drawn += 1
        pipe.stdin.write(data)
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("ffmpeg failed")
    print(f"{section}: {last - first} frames, {drawn} drawn, {len(board)} shots, {time.time() - began:.0f}s -> {out}")


def stills(section, cols=2):
    sec, board = shots(section)
    picks = []
    for shot in board:
        length = shot[1] - shot[0]
        for frac in ((0.85,) if length < 3.2 else (0.3, 0.92)):
            picks.append((shot, length * frac))
    cw, ch = 800, 450
    rows = math.ceil(len(picks) / cols)
    sheet = skia.Surface(cols * cw, rows * (ch + 30))
    sc = sheet.getCanvas()
    sc.clear(skia.ColorBLACK)
    s = surface()
    label = font("segoeuib.ttf", 19)
    for i, (shot, t) in enumerate(picks):
        draw(s, shot, t)
        x, y = (i % cols) * cw, (i // cols) * (ch + 30)
        sc.drawImageRect(s.makeImageSnapshot(), skia.Rect.MakeXYWH(x + 2, y + 28, cw - 4, ch - 2),
                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        sc.drawString(f"{shot[4]}  @{shot[0] + t:.1f}s", x + 6, y + 21, label, paint("#FFFFFF"))
    out = ROOT / "out" / "stills" / f"{section}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.makeImageSnapshot().save(str(out), skia.kPNG)
    print(f"{section}: {len(board)} shots -> {out}")


def frame(at):
    tl = timeline()
    sec = next((x for x in tl["sections"] if x["start"] <= at < x["end"]), tl["sections"][-1])
    _, board = shots(sec["id"])
    shot = [b for b in board if b[0] <= at][-1]
    s = surface()
    draw(s, shot, at - shot[0])
    out = ROOT / "out" / "frame.png"
    s.makeImageSnapshot().save(str(out), skia.kPNG)
    print(shot[4], "->", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("movie", "stills", "frame"))
    ap.add_argument("target", nargs="*")
    args = ap.parse_args()
    if args.what == "frame":
        frame(float(args.target[0]))
        return
    for section in args.target or SECTIONS:
        (movie if args.what == "movie" else stills)(section)


if __name__ == "__main__":
    main()
