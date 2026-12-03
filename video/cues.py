"""Where sounds and musical silences go, tied to spoken words so they stay on the beat of the joke.

A moment is (section, line, anchor, offset). anchor: "start" (line begins), "voice" (its first word),
"end" (its last word ends), "out" (the held beat is over), or a word from the line (when it is spoken).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def timeline():
    return json.loads((ROOT / "script" / "timeline.json").read_text(encoding="utf-8"))


def norm(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def line_of(tl, section, line):
    sec = next(s for s in tl["sections"] if s["id"] == section)
    return sec["lines"][line]


def word_time(line, word, nth=0, edge=1):
    hits = [w for w in line["words"] if norm(w[0]) == norm(word)]
    if not hits:
        raise KeyError(f"'{word}' is not spoken in: {' '.join(w[0] for w in line['words'])}")
    return hits[min(nth, len(hits) - 1)][edge]


def moment(tl, section, line, anchor="start", offset=0.0):
    ln = line_of(tl, section, line)
    base = {"start": ln["start"], "voice": ln["voice_at"], "end": ln["voice_end"], "out": ln["end"]}
    return (base[anchor] if anchor in base else word_time(ln, anchor)) + offset


# (sound, section, line, anchor, offset, level in dB). Files: ElevenLabs effects, plus the ones written in code.
SOUNDS = [
    ("record_beep", "hook", 1, "start", 0.0, -8),
    ("violins", "hook", 2, "smiled", -0.3, -6),
    ("whoosh", "hook", 4, "start", 0.0, -9),
    ("battery_beep", "hook", 5, "percent", 0.0, -8),
    ("phone_buzz", "wait", 3, "sound", -0.4, -6),
    ("sad_trombone", "wait", 4, "end", 0.05, -6),
    ("battery_beep", "wait", 7, "end", 0.5, -8),
    ("phone_buzz", "write", 0, "answered", -0.2, -8),
    ("battery_beep", "write", 7, "end", 0.6, -8),
    ("whoosh", "wedding", 2, "planned", -0.2, -8),
    ("violins", "wedding", 3, "voice", 0.0, -8),
    ("bells", "wedding", 4, "voice", 0.0, -9),
    ("snoring", "wedding", 5, "shoes", 0.3, -8),
    ("battery_beep", "wedding", 7, "end", 0.7, -8),
    ("record_scratch", "hobby", 1, "start", -0.1, -8),
    ("battery_beep", "hobby", 8, "end", 0.9, -8),
    ("doorbell", "romance", 8, "doorbell", -0.1, -7),
    ("record_scratch", "romance", 8, "forgot", -0.5, -10),
    ("battery_beep", "romance", 9, "end", 0.8, -8),
    ("violins", "kiss", 1, "mouths", -0.8, -10),
    ("violins", "kiss", 5, "moved", -0.2, -9),
    ("bonk", "kiss", 7, "crashed", -0.1, -4),
    ("fire_alarm", "kiss", 8, "alarm", -0.1, -8),
    ("crickets", "kiss", 9, "end", 0.1, -8),
    ("sad_trombone", "kiss", 10, "end", 0.1, -8),
    ("battery_beep", "kiss", 10, "end", 1.2, -10),
    ("violins", "truth", 2, "because", -0.3, -10),
    ("sad_trombone", "truth", 5, "end", 0.0, -9),
    ("violins", "truth", 9, "worked", -0.2, -7),
    ("bells", "truth", 10, "pancake", -0.1, -9),
    ("crickets", "end", 3, "end", 0.1, -7),
    ("phone_buzz", "end", 6, "calling", -0.6, -8),
    ("sad_trombone", "end", 6, "end", 0.1, -9),
]

# The score stops dead between these two moments, so the joke lands in silence.
SILENCES = [
    (("hook", 3, "kevin", -0.5), ("hook", 3, "out", 0.0)),
    (("wait", 4, "start", -0.1), ("wait", 5, "start", 0.0)),
    (("wait", 7, "start", 0.0), ("wait", 7, "end", 0.4)),
    (("write", 5, "voice", 0.9), ("write", 5, "out", 0.0)),
    (("wedding", 7, "start", 0.0), ("wedding", 7, "end", 0.0)),
    (("hobby", 1, "start", -0.2), ("hobby", 1, "out", 0.0)),
    (("hobby", 2, "while", -0.1), ("hobby", 2, "out", 0.0)),
    (("romance", 8, "doorbell", -0.4), ("romance", 8, "out", 0.0)),
    (("kiss", 1, "start", 0.0), ("kiss", 2, "start", 0.0)),
    (("kiss", 7, "start", 0.0), ("kiss", 10, "voice", 0.0)),
    (("end", 3, "start", -0.1), ("end", 4, "start", 0.0)),
    (("end", 7, "start", -0.1), ("end", 7, "end", 0.5)),
]
