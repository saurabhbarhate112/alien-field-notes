"""Write docs/script.md from script/script.py, with word, cost, shot and sound-effect counts."""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from script.script import SECTIONS, SOURCES, TITLE, narration  # noqa: E402

WPM = (160, 140)  # fast and slow; the reference ran 140 including its pauses


def main():
    texts = [narration(s) for s in SECTIONS]
    chars = sum(len(t) for t in texts)
    words = sum(len(re.sub(r"\[[^\]]+\]", "", t).split()) for t in texts)
    shots = [shot for s in SECTIONS for line in s[2] for shot in line[1]]
    kinds = Counter(k.split(":")[0] for k, _ in shots)
    sets = sorted({k.split(":")[1] for k, _ in shots if ":" in k})
    sfx = [line[2] for s in SECTIONS for line in s[2] if line[2]]
    effects = sorted({re.sub(r" x\d+$", "", e.strip()) for entry in sfx for e in entry.split(",")})
    minutes = (words / WPM[0], words / WPM[1])

    out = [f"# {TITLE}", "",
           "Script for approval. The quoted text is exactly what will be sent to ElevenLabs V4, "
           "one call per section. Nothing is generated until you approve it.", "",
           "| | |", "|---|---|",
           f"| Spoken words | {words:,} |",
           f"| Estimated length | A guess of about {minutes[0]:.0f} to {minutes[1]:.0f} minutes; the voiced opening will show the real pace |",
           f"| Voice calls | {len(SECTIONS)} |",
           f"| Characters (tags included) | {chars:,} |",
           f"| Estimated voice cost | ${chars / 1000 * 0.08:.2f} |",
           f"| Shots | {len(shots)}: {kinds['S']} drawn scene, {kinds['P']} presenter pose, {kinds['T']} text card, {kinds['I']} photo |",
           f"| Drawn sets | {len(sets)}: {', '.join(sets)} |",
           f"| Different sound effects | {len(effects)} (some reused) |", "",
           "**World rules.** Zorp is filming a report for planet Delululand. Humans never speak aloud: their words appear as "
           "chat bubbles while Zorp quotes them. A phone-style battery shows how much of Kevin's brain is left.", ""]
    for _, title, lines in SECTIONS:
        out += [f"## {title}", ""]
        for spoken, line_shots, effect in lines:
            out += [f"> {spoken}", ""]
            out += [f"- `{kind}` {what}" for kind, what in line_shots]
            if effect:
                out.append(f"- *Sound: {effect}*")
            out.append("")
    out += ["## Where the real facts come from", ""]
    out += [f"- [{name}]({url}). {caveat}" for name, url, caveat in SOURCES]
    out += ["", "Shot key: `S:set` drawn scene, `P` Zorp on the white screen, `T` card, `I` Wikimedia Commons photo.", ""]

    target = ROOT / "docs" / "script.md"
    target.parent.mkdir(exist_ok=True)
    target.write_text("\n".join(out), encoding="utf-8")
    spoken = [f"# {TITLE}: narration only", "",
              "This is the exact text that would be voiced.", ""]
    for section in SECTIONS:
        spoken += [f"## {section[1]}", "", " ".join(line[0] for line in section[2]), ""]
    (ROOT / "docs" / "narration.md").write_text(chr(10).join(spoken), encoding="utf-8")
    print(f"words={words} chars={chars} minutes={minutes[0]:.1f}-{minutes[1]:.1f} voice=${chars / 1000 * 0.08:.2f} shots={len(shots)} kinds={dict(kinds)}")
    print(f"sets={sets}")
    print(f"effects({len(effects)})={effects}")
    print("per section words:", {s[0]: len(re.sub(r'\[[^\]]+\]', '', narration(s)).split()) for s in SECTIONS})


if __name__ == "__main__":
    main()
