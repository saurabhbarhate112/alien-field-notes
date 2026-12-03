"""Lay the nine voiced sections on one clock and write script/timeline.json.

Each line of the script is cut out of its section's audio at the quietest gap next to the transcriber's
boundary, then followed by a held beat for the joke to land. Chapters start with a short silent title card.
The animation, the music and the final mix all read this one file. Needs audio/, so run it locally.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from script.script import SECTIONS  # noqa: E402

AUDIO = ROOT / "audio"
OUT = ROOT / "script" / "timeline.json"
FPS, SR, HOP = 30, 16000, 160  # 10 ms energy steps

LEAD = {"hook": 0.0, "truth": 0.9, "end": 0.7}  # every other chapter opens on a title card
TITLE_CARD = 1.5
HOLD = {  # extra quiet after each line, in seconds
    "hook": [0.4, 0.2, 0.3, 1.0, 0.8, 0.9],
    "wait": [0.2, 0.8, 0.2, 0.4, 1.7, 0.6, 0.3, 1.5],
    "write": [0.3, 0.2, 0.2, 0.3, 0.3, 1.0, 0.9, 1.6],
    "wedding": [0.5, 0.3, 0.4, 0.4, 1.0, 1.4, 0.9, 1.7],
    "hobby": [0.2, 1.0, 1.1, 0.3, 0.8, 0.7, 0.3, 0.7, 2.1],
    "romance": [0.2, 0.9, 0.3, 0.3, 0.2, 0.9, 0.5, 0.3, 1.3, 1.8],
    "kiss": [0.2, 1.1, 0.5, 0.3, 0.8, 0.3, 0.3, 0.9, 1.5, 1.7, 2.0],
    "truth": [0.4, 0.2, 0.2, 0.8, 0.5, 1.1, 1.0, 1.5, 0.4, 0.8, 2.1],
    "end": [0.4, 0.8, 0.3, 1.5, 0.4, 0.5, 1.1, 6.5],
}


def load(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32)


def envelope(x):
    n = len(x) // HOP
    return 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-9)


def quiet_runs(db, floor=-40.0, shortest=8):
    runs, start = [], None
    for i, quiet in enumerate(list(db < floor) + [False]):
        if quiet and start is None:
            start = i
        elif not quiet and start is not None:
            if i - start >= shortest:
                runs.append((start * HOP / SR, i * HOP / SR))
            start = None
    return runs


def cut_between(runs, db, end_of_line, start_of_next):
    """The pause (start, end) nearest the transcriber's boundary; longer pauses count for more."""
    mid = (end_of_line + start_of_next) / 2
    near = [r for r in runs if abs((r[0] + r[1]) / 2 - mid) < 1.2]
    if near:
        return min(near, key=lambda r: abs((r[0] + r[1]) / 2 - mid) - 1.5 * min(r[1] - r[0], 0.6))
    lo, hi = int(max(0, mid - 0.5) * SR / HOP), int((mid + 0.5) * SR / HOP)
    t = (lo + int(np.argmin(db[lo:hi]))) * HOP / SR
    print(f"    no clear pause near {mid:.2f}s; cutting at the quietest point {t:.2f}s")
    return t, t


def main():
    clock, sections = 0.0, []
    for sid, title, lines in SECTIONS:
        data = json.loads((AUDIO / "words" / f"{sid}.json").read_text())
        x = load(AUDIO / "voice" / data["file"])
        db = envelope(x)
        runs = quiet_runs(db)
        words, i, groups = data["words"], 0, []
        for text, shots, sfx in lines:
            n = len(text.split())
            groups.append(words[i:i + n])
            i += n
        loud = np.flatnonzero(db > -40)
        first, last = loud[0] * HOP / SR, min(len(x) / SR, (loud[-1] + 1) * HOP / SR)
        spans, begin = [], max(0.0, first - 0.04)
        for k in range(len(groups) - 1):
            a, b = cut_between(runs, db, groups[k][-1]["e"], groups[k + 1][0]["s"])
            spans.append((begin, min(b, a + 0.08)))
            begin = max(a, b - 0.05)
        spans.append((begin, min(len(x) / SR, last + 0.08)))

        lead = LEAD.get(sid, TITLE_CARD)
        sec = {"id": sid, "title": title, "start": round(clock, 3), "lead": lead, "file": data["file"], "lines": []}
        clock += lead
        for k, ((src_in, src_out), group) in enumerate(zip(spans, groups)):
            spoken, hold = src_out - src_in, HOLD[sid][k]
            timed = []
            for w in group:
                s = min(max(w["s"], src_in), src_out) - src_in + clock
                e = min(max(w["e"], src_in), src_out) - src_in + clock
                timed.append([w["w"], round(s, 3), round(max(e, s), 3)])
            start = clock - lead if k == 0 else clock
            sec["lines"].append({"start": round(start, 3), "voice_at": round(clock, 3), "src": [round(src_in, 3), round(src_out, 3)],
                                 "voice_end": round(clock + spoken, 3), "end": round(clock + spoken + hold, 3),
                                 "sfx": lines[k][2], "words": timed})
            clock += spoken + hold
        sec["end"] = round(clock, 3)
        sections.append(sec)
        print(f"{sid:8} {sec['start']:7.2f} - {sec['end']:7.2f}  ({sec['end'] - sec['start']:5.1f}s)  cuts "
              + " ".join(f"{s[0]:.1f}-{s[1]:.1f}" for s in spans))
    OUT.write_text(json.dumps({"fps": FPS, "duration": round(clock, 3), "sections": sections}, indent=1), encoding="utf-8")
    print(f"total {clock:.1f}s = {int(clock // 60)}:{clock % 60:04.1f}")


if __name__ == "__main__":
    main()
