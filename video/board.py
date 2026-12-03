"""The storyboard: which shot is on screen when. Scene files register shots against script lines.

A cue says when a shot begins: None (with the line), "voice" (its first word), a spoken word,
(word, nth) / (word, nth, offset), or a number of seconds after the first word.
"""
import importlib

from video.cues import timeline, word_time

SECTIONS = ("hook", "wait", "write", "wedding", "hobby", "romance", "kiss", "truth", "end")


def cue_time(line, cue):
    if cue is None:
        return line["start"]
    if cue == "voice":
        return line["voice_at"]
    if isinstance(cue, (int, float)):
        return line["voice_at"] + cue
    if isinstance(cue, str):
        return word_time(line, cue)
    word, nth, offset = (list(cue) + [0.0])[:3]
    return word_time(line, word, nth) + offset


def shots(section):
    """[(start, end, function, line, name)] for one section, in order, covering it without gaps."""
    module = importlib.import_module(f"video.scenes.{section}")
    tl = timeline()
    sec = next(s for s in tl["sections"] if s["id"] == section)
    found = []
    for i, line in enumerate(sec["lines"]):
        if i not in module.LINES:
            raise KeyError(f"{section}: line {i} has no shots")
        for cue, fn in module.LINES[i]:
            found.append((cue_time(line, cue), fn, line, f"{section}.{i}.{fn.__name__}"))
    out = []
    for k, (start, fn, line, name) in enumerate(found):
        end = found[k + 1][0] if k + 1 < len(found) else sec["end"]
        if end <= start:
            raise ValueError(f"{name} would never show: starts {start:.2f}, next starts {end:.2f}")
        out.append((start, end, fn, line, name))
    out[0] = (sec["start"], *out[0][1:])
    return sec, out
