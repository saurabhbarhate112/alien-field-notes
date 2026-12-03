"""Check each voiced section without ears, and keep its word timings.

Transcribes with Groq Whisper, compares the words heard with the words written, measures loudness,
peaks and long silences, and writes audio/words/<section>.json: the script's own words with times.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from script.script import SECTIONS, narration  # noqa: E402

AUDIO = ROOT / "audio"
SAME = {"delulu": "delululand", "land": "", "ok": "okay", "mom": "mom", "2019": "twenty nineteen"}


def groq_key():
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("GROQ_API_KEY"):
            return line.split("=", 1)[1].strip().strip("\"'")
    raise SystemExit("GROQ_API_KEY is not in .env")


def norm(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def voice_file(section):
    files = sorted((AUDIO / "voice").glob(f"{section}_*.mp3"), key=lambda p: p.stat().st_mtime)
    return files[-1] if files else None


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out)


def levels(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                        "silencedetect=noise=-38dB:d=1.2,ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
    summary = r.stderr[r.stderr.rfind("Summary:"):]
    loud = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary).group(1))
    gaps = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r.stderr)]
    return loud, peak, gaps


def transcribe(path):
    with path.open("rb") as fh:
        r = requests.post("https://api.groq.com/openai/v1/audio/transcriptions",
                          headers={"Authorization": f"Bearer {groq_key()}"},
                          files={"file": (path.name, fh, "audio/mpeg")},
                          data=[("model", "whisper-large-v3"), ("response_format", "verbose_json"),
                                ("language", "en"), ("timestamp_granularities[]", "word")], timeout=300)
    r.raise_for_status()
    return r.json()["words"]


def align(script_words, heard, total):
    """Give every written word a start and end, borrowing times from the words Whisper heard."""
    a = [norm(w) for w in script_words]
    b = [norm(w["word"]) for w in heard]
    times = [None] * len(a)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for block in sm.get_matching_blocks():
        for i in range(block.size):
            h = heard[block.b + i]
            times[block.a + i] = (h["start"], h["end"])
    i = 0
    while i < len(a):  # spread unmatched words across the gap between their neighbours
        if times[i] is None:
            j = i
            while j < len(a) and times[j] is None:
                j += 1
            lo = times[i - 1][1] if i else 0.0
            hi = times[j][0] if j < len(a) else total
            if hi - lo < 0.28 * (j - i) and j < len(a):  # skipped words hide inside the next one
                ns, ne = times[j]
                cut = ns + (ne - ns) * min(0.75, (j - i) / (j - i + 1))
                hi, times[j] = cut, (cut, ne)
            step = max(0.0, hi - lo) / (j - i)
            for k in range(i, j):
                times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
            i = j
        else:
            i += 1
    return [{"w": w, "s": round(s, 3), "e": round(e, 3)} for w, (s, e) in zip(script_words, times)], sm.ratio()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("only", nargs="*")
    args = ap.parse_args()
    (AUDIO / "words").mkdir(parents=True, exist_ok=True)
    for section in SECTIONS:
        name = section[0]
        if args.only and name not in args.only:
            continue
        path = voice_file(name)
        if not path:
            print(f"{name}: not voiced yet")
            continue
        total = duration(path)
        heard = transcribe(path)
        written = narration(section).split()
        words, ratio = align(written, heard, total)
        loud, peak, gaps = levels(path)
        (AUDIO / "words" / f"{name}.json").write_text(json.dumps({"file": path.name, "duration": total, "words": words, "heard": heard}, indent=0))
        heard_text = " ".join(w["word"] for w in heard)
        print(f"{name:8} {total:6.1f}s  {len(written) / total * 60:4.0f} wpm  match {ratio:.2f}  {loud:6.1f} LUFS  peak {peak:5.1f}  long gaps {gaps}")
        a, b = [norm(w) for w in written], [norm(w) for w in heard_text.split()]
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag != "equal":
                print(f"           written '{' '.join(written[i1:i2])}'  heard '{' '.join(heard_text.split()[j1:j2])}'")


if __name__ == "__main__":
    main()
