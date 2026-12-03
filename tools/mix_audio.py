"""Sound mix, captions and the final file. Runs locally, where the paid audio lives.

    python tools/mix_audio.py mix                  audio/mix/final.wav (whole film)
    python tools/mix_audio.py preview hook         out/final/preview_hook.mp4 from out/video/hook.mp4
    python tools/mix_audio.py final [video_dir]    out/final/*.mp4 from the nine rendered sections
    python tools/mix_audio.py ab                   dry and "alien" voice samples, transcribed to compare

Voice: pitched up a little with a light shimmer (alien, still clear), levelled to about -14.5 LUFS in stereo.
Music: far under the voice, rising a little in the gaps. Effects: placed from video/cues.py.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from video.board import SECTIONS  # noqa: E402
from video.cues import SOUNDS, moment, norm, timeline  # noqa: E402

AUDIO, MIX, FINAL = ROOT / "audio", ROOT / "audio" / "mix", ROOT / "out" / "final"
SR = 48000
VOICE_FX = ("highpass=f=85,"
            "rubberband=pitch=1.085:tempo=1.0:formant=shifted:pitchq=quality:transients=smooth,"
            "chorus=0.85:0.9:14|23:0.20|0.16:0.55|0.8:1.6|1.9,"
            "equalizer=f=3200:t=q:w=1.1:g=2.2,"
            "acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140:makeup=1.5")
# the mono voice sits in both ears, which reads about 3 LU louder: -17.5 mono is about -14.5 in the mix
VOICE_LUFS, MUSIC_UNDER, MUSIC_GAPS = -17.5, -37.0, -29.0


def decode(path, filters=None, channels=1):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if filters:
        cmd += ["-af", filters]
    raw = subprocess.check_output(cmd + ["-ac", str(channels), "-ar", str(SR), "-f", "f32le", "-"])
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    return x.reshape(-1, channels) if channels > 1 else x


def loudness(x):
    """Integrated LUFS and true peak, measured by ffmpeg."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "m.wav"
        sf.write(path, x, SR, subtype="FLOAT")
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="ignore")
    summary = r.stderr[r.stderr.rfind("Summary:"):]
    return (float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1)),
            float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary).group(1)))


def gain(db):
    return 10 ** (db / 20)


def edges(x, ms=8):
    n = min(len(x) // 2, int(SR * ms / 1000))
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def add(bus, x, at, level=1.0):
    i = max(0, int(round(at * SR)))
    n = min(len(x), len(bus) - i)
    if n > 0:
        bus[i:i + n] += (x[:n] if x.ndim == bus.ndim else x[:n, None]) * level


def voice_bus(tl, total):
    bus = np.zeros(total)
    for sec in tl["sections"]:
        x = decode(AUDIO / "voice" / sec["file"], VOICE_FX)
        lufs, _ = loudness(x)
        x = x * gain(VOICE_LUFS - lufs)
        for line in sec["lines"]:
            a, b = line["src"]
            add(bus, edges(x[int(a * SR):int(b * SR)].copy()), line["voice_at"])
        print(f"  voice {sec['id']:8} {lufs:6.1f} LUFS -> {VOICE_LUFS}")
    return bus


def sound_file(name):
    synth = AUDIO / "music" / f"{name}.wav"
    if synth.exists():
        return synth
    files = sorted((AUDIO / "sfx").glob(f"{name}_*.mp3"), key=lambda p: p.stat().st_mtime)
    if not files:
        raise FileNotFoundError(f"no sound called {name}")
    return files[-1]


def sound_bus(tl, total):
    bus = np.zeros((total, 2))
    cache = {}
    for name, section, line, anchor, offset, db in SOUNDS:
        if name not in cache:
            x = decode(sound_file(name), channels=2)
            loud = np.flatnonzero(np.abs(x).max(1) > 0.02 * np.abs(x).max())
            x = x[max(0, loud[0] - 200):]  # no leading silence, so it lands on its cue
            cache[name] = x * (0.5 / np.abs(x).max())  # every effect peaks at -6 dBFS before its own level
        x = cache[name].copy()
        tail = min(len(x), int(0.25 * SR))
        x[-tail:] *= np.linspace(1, 0, tail)[:, None]
        add(bus, x, moment(tl, section, line, anchor, offset), gain(db))
    return bus


def speech_envelope(tl, total, hold=0.22, up=0.45, down=0.12):
    """1 while someone is speaking, 0 otherwise, with soft edges."""
    spans = []
    for sec in tl["sections"]:
        for line in sec["lines"]:
            for _, s, e in line["words"]:
                if spans and s - spans[-1][1] < 0.7:
                    spans[-1][1] = max(spans[-1][1], e)
                else:
                    spans.append([s, e])
    env = np.zeros(total)
    for s, e in spans:
        a, b = int(max(0, s - down) * SR), int((s) * SR)
        c, d = int((e + hold) * SR), int(min(total / SR, e + hold + up) * SR)
        env[a:b] = np.maximum(env[a:b], np.linspace(0, 1, max(0, b - a)))
        env[b:c] = 1
        env[c:d] = np.maximum(env[c:d], np.linspace(1, 0, max(0, d - c)))
    return env


def music_bus(tl, total):
    x = decode(AUDIO / "music" / "score.wav", channels=2)[:total]
    x = np.pad(x, ((0, total - len(x)), (0, 0)))
    lufs, _ = loudness(x)
    duck = speech_envelope(tl, total)
    db = MUSIC_GAPS + (MUSIC_UNDER - MUSIC_GAPS) * duck - lufs
    end = tl["sections"][-1]["lines"][-1]["voice_end"]
    db += np.clip((np.arange(total) / SR - end - 0.3) / 1.2, 0, 1) * 5.0  # the end screen may be louder
    return x * gain(db)[:, None]


def limit(x, ceiling=-1.5):
    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp) / "a.wav", Path(tmp) / "b.wav"
        sf.write(a, x, SR, subtype="FLOAT")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(a), "-af",
                               f"aresample=192000,alimiter=limit={gain(ceiling):.4f}:attack=3:release=60:level=false,aresample={SR}",
                               "-c:a", "pcm_f32le", str(b)])
        return sf.read(b)[0]


def mix():
    tl = timeline()
    total = int(round(tl["duration"] * SR))
    voice = voice_bus(tl, total)
    sounds = sound_bus(tl, total)
    music = music_bus(tl, total)
    full = voice[:, None] + sounds + music
    full = limit(full)
    MIX.mkdir(parents=True, exist_ok=True)
    sf.write(MIX / "final.wav", full, SR, subtype="PCM_24")
    sf.write(MIX / "voice_only.wav", voice, SR, subtype="PCM_16")
    lufs, peak = loudness(full)
    spoken = speech_envelope(tl, total) > 0.99
    rms = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-12)
    print(f"mix: {len(full) / SR:.1f}s, {lufs:.1f} LUFS, peak {peak:.1f} dBFS; "
          f"voice is {rms(voice[spoken]) - rms(music[spoken].mean(1)):.1f} dB above the music while speaking")


# ------------------------------------------------------------------ captions
def tidy(word):
    word = re.sub(r"^'(?=\w)", "\u201c", word)
    return re.sub(r"(?<=[\w.,?!])'(?=$|[.,?!])", "\u201d", word)


def phrases(tl):
    """Short caption groups that break at punctuation."""
    out = []
    for sec in tl["sections"]:
        for line in sec["lines"]:
            group = []
            for w, s, e in line["words"]:
                if group and len(" ".join(g[0] for g in group)) + len(w) + 1 > 36:
                    out.append(group)
                    group = []
                group.append((tidy(w), s, max(e, s + 0.05)))
                if re.search(r"[.?!][\"'\u201d]?$", w) or (re.search(r",[\"']?$", w) and len(" ".join(g[0] for g in group)) > 20):
                    out.append(group)
                    group = []
            if group:
                out.append(group)
    return out


def stamp(t, srt=False):
    h, rest = divmod(max(0.0, t), 3600)
    m, s = divmod(rest, 60)
    if srt:
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def captions(tl, offset=0.0, until=None):
    """ASS with the spoken word in pink, and a plain SRT."""
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Segoe UI,58,&H0020141B,&H0020141B,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,1,7,0,2,120,120,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events, srt = [], []
    groups = phrases(tl)
    for n, group in enumerate(groups):
        start = group[0][1]
        end = group[-1][2] + 0.3
        if n + 1 < len(groups):
            end = min(end, groups[n + 1][0][1])
        if until is not None and start >= until:
            break
        if start < offset - 0.01:
            continue
        srt.append(f"{len(srt) + 1}\n{stamp(start - offset, True)} --> {stamp(end - offset, True)}\n" + " ".join(g[0] for g in group) + "\n")
        for i, (word, s, e) in enumerate(group):
            a = start if i == 0 else s
            b = group[i + 1][1] if i + 1 < len(group) else end
            if b - a < 0.01:
                continue
            parts = [("{\\c&H7A51E8&}" + g[0] + "{\\c&H20141B&}") if k == i else g[0] for k, g in enumerate(group)]
            events.append(f"Dialogue: 0,{stamp(a - offset)},{stamp(b - offset)},Cap,,0,0,0,,{' '.join(parts)}")
    return head + "\n".join(events) + "\n", "\n".join(srt)


def encode(video, audio, ass, out, start=0.0, length=None, crf=18):
    """Burn the captions in and add the sound. Paths are relative to the output folder for libass."""
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(video)]
    if start:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(audio)]
    if ass:
        cmd += ["-vf", f"ass={ass.name}", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]
    cmd += ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart"]
    if length:
        cmd += ["-t", f"{length:.3f}"]
    subprocess.check_call(cmd + [str(out)], cwd=str(out.parent))


def preview(section):
    tl = timeline()
    sec = next(s for s in tl["sections"] if s["id"] == section)
    if not (MIX / "final.wav").exists():
        mix()
    FINAL.mkdir(parents=True, exist_ok=True)
    ass = FINAL / f"{section}.ass"
    ass.write_text(captions(tl, sec["start"], sec["end"])[0], encoding="utf-8-sig")
    out = FINAL / f"preview_{section}.mp4"
    encode(ROOT / "out" / "video" / f"{section}.mp4", MIX / "final.wav", ass, out, sec["start"], sec["end"] - sec["start"], 20)
    print(out)


def final(folder=None):
    tl = timeline()
    folder = Path(folder) if folder else ROOT / "out" / "video"
    parts = [folder / f"{s}.mp4" for s in SECTIONS]
    missing = [p.name for p in parts if not p.exists()]
    if missing:
        raise SystemExit(f"missing rendered sections: {missing}")
    mix()
    FINAL.mkdir(parents=True, exist_ok=True)
    listing = FINAL / "parts.txt"
    listing.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    silent = FINAL / "picture.mp4"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent)])
    ass_text, srt_text = captions(tl)
    (FINAL / "captions.ass").write_text(ass_text, encoding="utf-8-sig")
    (FINAL / "captions.srt").write_text(srt_text, encoding="utf-8")
    encode(silent, MIX / "final.wav", FINAL / "captions.ass", FINAL / "video_1080p.mp4")
    encode(silent, MIX / "final.wav", None, FINAL / "video_1080p_no_captions.mp4")
    for name in ("video_1080p.mp4", "video_1080p_no_captions.mp4"):
        print(name, f"{(FINAL / name).stat().st_size / 1e6:.1f} MB")


def ab():
    """Does the alien effect cost any clarity? Transcribe the same section dry and processed."""
    import difflib

    from check_voice import transcribe
    from script.script import SECTIONS as SCRIPT, narration

    tl = timeline()
    FINAL.mkdir(parents=True, exist_ok=True)
    for sec in tl["sections"]:
        if sec["id"] not in ("hook", "kiss"):
            continue
        written = [norm(w) for w in narration(next(s for s in SCRIPT if s[0] == sec["id"])).split()]
        for label, filters in (("dry", None), ("alien", VOICE_FX)):
            x = decode(AUDIO / "voice" / sec["file"], filters)
            x = limit(x * gain(VOICE_LUFS - loudness(x)[0]))
            out = FINAL / f"voice_{label}_{sec['id']}.mp3"
            wav = FINAL / "tmp.wav"
            sf.write(wav, x, SR)
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "160k", str(out)])
            wav.unlink()
            heard = [norm(w) for w in " ".join(w["word"] for w in transcribe(out)).split()]
            print(f"{sec['id']:6} {label:6} match {difflib.SequenceMatcher(None, written, heard, autojunk=False).ratio():.3f}")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "mix"
    if command == "mix":
        mix()
    elif command == "preview":
        preview(sys.argv[2])
    elif command == "final":
        final(*sys.argv[2:])
    elif command == "ab":
        ab()
    else:
        raise SystemExit(__doc__)
