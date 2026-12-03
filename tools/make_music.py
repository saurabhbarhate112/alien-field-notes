"""The background score and the two musical stingers, synthesised from nothing.

    python tools/make_music.py            writes audio/music/score.wav, violins.wav, bells.wav, doorbell.wav
    python tools/make_music.py demo       30 seconds of three cues, to judge the sound

To keep it from sounding like a machine: plucked strings are physical models, every note is a little early
or late and louder or softer, phrases change on each pass, instruments rest, and one room reverb glues them.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from video.cues import SILENCES, moment, timeline  # noqa: E402

SR = 48000
OUT = ROOT / "audio" / "music"
RNG = np.random.default_rng(7)
NAMES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def hz(name):
    return 440.0 * 2 ** ((NAMES[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)


def times(seconds):
    return np.arange(int(seconds * SR)) / SR


def band(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = butter(order, [lo, hi], "bandpass", fs=SR, output="sos")
    elif hi:
        sos = butter(order, hi, "lowpass", fs=SR, output="sos")
    else:
        sos = butter(order, lo, "highpass", fs=SR, output="sos")
    return sosfilt(sos, x)


def fade(x, attack=0.004, release=0.02):
    a, r = max(1, int(attack * SR)), max(1, int(release * SR))
    x[:a] *= np.linspace(0, 1, a)[:len(x[:a])]
    x[-r:] *= np.linspace(1, 0, r)[-len(x[-r:]):]
    return x


# ---------------------------------------------------------------- instruments (each returns mono samples)
def pluck(freq, dur, vel, bright=3500, ring=0.996):
    """Karplus-Strong string with a fractional delay so it stays in tune."""
    period = SR / freq - 0.5
    n, frac = int(period), period - int(period)
    length = int((dur + 0.25) * SR)
    burst = np.zeros(length)
    burst[:n] = band(RNG.uniform(-1, 1, n), hi=bright * (0.5 + vel * 0.7))
    burst[:n] -= burst[:n].mean()
    a = np.zeros(n + 3)
    a[0] = 1
    a[n] = -ring * 0.5 * (1 - frac)
    a[n + 1] = -ring * 0.5
    a[n + 2] = -ring * 0.5 * frac
    y = lfilter([1.0], a, burst)
    y = y + 0.25 * band(y, 180, 900)  # wooden body
    return fade(y * vel / (np.abs(y).max() + 1e-9), release=0.12)


def marimba(freq, dur, vel):
    t = times(min(1.6, max(dur, 0.5)))
    base = 0.55 * (220 / freq) ** 0.35
    y = np.sin(2 * np.pi * freq * t) * np.exp(-t / base)
    y += 0.30 * vel * np.sin(2 * np.pi * freq * 3.93 * t + 0.4) * np.exp(-t / 0.09)
    y += 0.10 * vel * np.sin(2 * np.pi * freq * 9.2 * t) * np.exp(-t / 0.025)
    knock = band(RNG.uniform(-1, 1, len(t)), 600, 3000) * np.exp(-t / 0.006)
    return fade((y + 0.25 * knock) * vel * 0.8, 0.002, 0.08)


def bass(freq, dur, vel):
    y = pluck(freq, dur, vel, bright=900, ring=0.994)
    t = np.arange(len(y)) / SR
    return y * 0.6 + 0.55 * vel * np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.5) * np.minimum(1, t / 0.01)


def clarinet(freq, dur, vel):
    t = times(dur + 0.08)
    settle = 1 - 0.012 * np.exp(-t / 0.05)  # tiny scoop into the note
    wobble = 1 + 0.004 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.18) / 0.3, 0, 1)
    phase = 2 * np.pi * np.cumsum(freq * settle * wobble) / SR
    y = sum(a * np.sin(k * phase) for k, a in ((1, 1.0), (3, 0.34), (5, 0.12), (7, 0.05)))
    y += 0.05 * band(RNG.uniform(-1, 1, len(t)), 1500, 4000)
    env = np.minimum(1, t / 0.055) * np.minimum(1, np.maximum(0, (dur + 0.08 - t) / 0.09))
    return y * env * (0.9 + 0.1 * np.sin(np.pi * np.clip(t / dur, 0, 1))) * vel * 0.42


def strings(freq, dur, vel, attack=0.28):
    t = times(dur + 0.45)
    y = np.zeros(len(t))
    for detune in (-0.006, -0.0022, 0.0019, 0.0055):
        rate, start = RNG.uniform(4.8, 6.1), RNG.uniform(0, 6.28)
        f = freq * (1 + detune + 0.0045 * np.sin(2 * np.pi * rate * t + start) * np.clip(t / 0.4, 0, 1))
        phase = 2 * np.pi * np.cumsum(f) / SR + RNG.uniform(0, 6.28)
        for k in range(1, int(min(14, 5200 / freq)) + 1):
            y += np.sin(k * phase) / k ** 1.15
    env = np.minimum(1, t / attack) * np.minimum(1, np.maximum(0, (dur + 0.45 - t) / 0.45))
    return band(y, 150, 3800) * env * vel * 0.16


def celesta(freq, dur, vel):
    t = times(1.8)
    y = sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t / d)
            for r, a, d in ((1, 1.0, 0.7), (2.0, 0.25, 0.35), (3.01, 0.12, 0.2), (5.4, 0.05, 0.06)))
    return fade(y * vel * 0.45, 0.003, 0.2)


def felt_piano(freq, dur, vel):
    t = times(min(3.0, dur + 0.9))
    y = np.zeros(len(t))
    for k in range(1, 8):
        f = freq * k * np.sqrt(1 + 0.0004 * k * k)
        if f < 6000:
            y += np.sin(2 * np.pi * f * t + RNG.uniform(0, 1)) / k ** 1.8 * np.exp(-t * (0.9 + 0.55 * k))
    hammer = band(RNG.uniform(-1, 1, len(t)), 200, 1500) * np.exp(-t / 0.012)
    return fade(band(y + 0.12 * hammer, hi=2600 + 1500 * vel) * vel * 0.8, 0.006, 0.25)


def bell(freq, dur, vel):
    t = times(3.2)
    y = sum(a * np.sin(2 * np.pi * freq * r * t + RNG.uniform(0, 6.28)) * np.exp(-t / d)
            for r, a, d in ((0.5, 0.4, 1.8), (1, 1.0, 1.4), (1.19, 0.45, 1.0), (1.5, 0.25, 0.8),
                            (2.0, 0.55, 0.7), (2.74, 0.2, 0.4), (3.0, 0.15, 0.3), (4.1, 0.1, 0.18)))
    return fade(y * vel * 0.22, 0.003, 0.4)


def woodblock(freq, dur, vel):
    t = times(0.16)
    y = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.022) + 0.4 * np.sin(2 * np.pi * freq * 2.41 * t) * np.exp(-t / 0.01)
    return fade((y + 0.3 * band(RNG.uniform(-1, 1, len(t)), 1200, 5000) * np.exp(-t / 0.004)) * vel * 0.5)


def shaker(freq, dur, vel):
    t = times(0.12)
    env = np.minimum(1, t / 0.018) * np.exp(-t / 0.03)
    return fade(band(RNG.uniform(-1, 1, len(t)), 5000, 11000) * env * vel * 0.35)


INSTRUMENTS = {"pluck": (pluck, -0.25, 0.20), "marimba": (marimba, 0.22, 0.24), "bass": (bass, 0.0, 0.08),
               "clarinet": (clarinet, 0.12, 0.28), "strings": (strings, -0.1, 0.42), "celesta": (celesta, 0.3, 0.45),
               "piano": (felt_piano, -0.08, 0.30), "bell": (bell, 0.18, 0.5), "wood": (woodblock, -0.35, 0.16),
               "shaker": (shaker, 0.35, 0.10)}


class Track:
    def __init__(self, seconds):
        self.dry = np.zeros((int(seconds * SR) + SR * 4, 2))
        self.wet = np.zeros_like(self.dry)

    def add(self, name, at, freq, dur, vel, loose=0.009):
        make, pan, send = INSTRUMENTS[name]
        at = max(0.0, at + RNG.normal(0, loose))
        y = make(freq, dur, float(np.clip(vel * RNG.uniform(0.86, 1.1), 0.02, 1.2)))
        i = int(at * SR)
        y = y[:max(0, len(self.dry) - i)]
        stereo = np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], 1)
        self.dry[i:i + len(y)] += stereo
        self.wet[i:i + len(y)] += stereo * send

    def render(self, seconds):
        t = times(1.5)
        room = np.stack([band(RNG.standard_normal(len(t)), 250, 5200) * np.exp(-t / 0.36) for _ in range(2)], 1)
        room[:int(0.018 * SR)] = 0
        room /= np.sqrt((room ** 2).sum(0))
        verb = np.stack([fftconvolve(self.wet[:, c], room[:, c])[:len(self.wet)] for c in range(2)], 1)
        return (self.dry + verb * 0.9)[:int(seconds * SR)]


# ---------------------------------------------------------------- the music itself
CHORDS = {
    "C": ("C2", "C3 E4 G4 C5"), "Am": ("A1", "A3 C4 E4 A4"), "F": ("F2", "F3 A4 C4 F4"), "G": ("G1", "G3 B3 D4 G4"),
    "G7": ("G1", "G3 B3 D4 F4"), "Dm": ("D2", "D3 F4 A4 D4"), "Em": ("E2", "E3 G4 B3 E4"), "E7": ("E2", "E3 G#4 B3 D4"),
    "A7": ("A1", "A3 C#4 E4 G4"), "Bb": ("Bb1", "Bb3 D4 F4 Bb4"), "Fm": ("F2", "F3 Ab4 C4 F4"), "D7": ("D2", "D3 F#4 A3 C4"),
}
NAMES["G#"] = 8

# melody: "note:beats", "-" is a rest. Zorp's theme comes back at the start and the end.
THEME_A = "E5:.5 G5:.5 -:.5 A5:.5 G5:1 -:1 | D5:.5 F5:.5 -:.5 G5:.5 E5:1 -:1 | -:4 | -:2 C5:.5 D5:.5 E5:1"
THEME_B = "A5:.75 G5:.25 E5:1 -:2 | F5:.75 E5:.25 C5:1 -:2 | D5:.5 E5:.5 F5:.5 G#5:.5 B5:1 -:1 | -:4"

CUES = {
    "hook": dict(bpm=102, bar=4, chords="C Am F G7", comp="sneak", lead=("marimba", [THEME_A, THEME_B]), perc="light"),
    "wait": dict(bpm=92, bar=4, chords="Dm Dm Bb A7", comp="tick", lead=("clarinet", ["-:4 | -:2 A4:.5 Bb4:.5 A4:1 | -:4 | -:1 F4:.5 E4:.5 -:2",
                                                                                      "D5:1 -:3 | -:4 | Bb4:.5 A4:.5 G4:.5 F4:.5 -:2 | -:4"]), perc="clock"),
    "write": dict(bpm=106, bar=4, chords="Am F C E7", comp="think", lead=("clarinet", ["-:4 | -:4 | E5:.5 -:.5 E5:.5 -:.5 D5:1 -:1 | -:4",
                                                                                       "-:2 A4:.5 C5:.5 E5:1 | -:4 | -:4 | B4:.5 C5:.5 B4:.5 G#4:.5 -:2"]), perc="none"),
    "wedding": dict(bpm=96, bar=3, chords="F Dm Bb C", comp="waltz", lead=("celesta", ["A5:2 C6:1 | A5:1 F5:2 | D5:1 F5:1 Bb5:1 | G5:3",
                                                                                      "C6:1 A5:1 F5:1 | D6:2 A5:1 | Bb5:1 A5:1 G5:1 | E5:2 -:1"]), perc="none"),
    "hobby": dict(bpm=116, bar=4, chords="G Em C D7", comp="jog", lead=("marimba", ["D5:.5 G5:.5 B5:.5 G5:.5 D5:1 -:1 | -:4 | E5:.5 G5:.5 C6:1 -:2 | -:4",
                                                                                   "B5:.5 A5:.5 G5:.5 -:.5 D5:1 -:1 | -:4 | -:4 | A5:.5 F#5:.5 D5:1 -:2"]), perc="shake"),
    "romance": dict(bpm=86, bar=4, chords="C A7 Dm G7", comp="bossa", lead=("clarinet", ["E5:1.5 G5:.5 E5:2 | -:1 C#5:.5 E5:.5 A5:2 | F5:1.5 E5:.5 D5:2 | -:4",
                                                                                       "G5:1 -:.5 E5:.5 C5:2 | -:4 | A4:.5 D5:.5 F5:1 E5:2 | D5:1 B4:1 -:2"]), perc="brush"),
    "kiss": dict(bpm=76, bar=4, chords="Am E7 Am E7", comp="creep", lead=("clarinet", ["-:4 | -:4 | A4:1 -:1 Bb4:1 -:1 | -:4",
                                                                                      "-:4 | -:4 | -:2 E5:.5 F5:.5 E5:1 | -:4"]), perc="none"),
    "truth": dict(bpm=72, bar=4, chords="C Em F Fm", comp="warm", lead=("piano", ["G5:2 E5:1 -:1 | -:1 B4:1 E5:2 | A5:2 F5:1 C5:1 | Ab5:3 -:1",
                                                                                 "E5:1 G5:1 C6:2 | -:4 | -:1 A4:1 C5:1 F5:1 | -:4"]), perc="none"),
    "end": dict(bpm=100, bar=4, chords="C Am F G7", comp="sneak", lead=("marimba", [THEME_A, THEME_B]), perc="light"),
}


def play_comp(track, style, t, beat, chord, bar_no, bars_gain):
    root, tones = CHORDS[chord]
    low, mid = hz(root), [hz(n) for n in tones.split()]
    g = bars_gain

    def at(b):
        return t + b * beat

    if style == "sneak":
        track.add("bass", at(0), low, beat, 0.75 * g)
        track.add("bass", at(2), low * 1.5, beat, 0.55 * g)
        for b, i in ((1, 1), (1.5, 2), (3, 1)) if bar_no % 4 != 3 else ((1, 1), (2.5, 2), (3, 3), (3.5, 2)):
            track.add("pluck", at(b + (0.06 if b % 1 else 0)), mid[i], beat * 0.4, 0.5 * g)
    elif style == "tick":
        track.add("bass", at(0), low, beat * 2, 0.6 * g)
        if bar_no % 2:
            track.add("bass", at(3.5), low * 2 ** (1 / 12), beat * 0.4, 0.4 * g)
        for b in (1, 3):
            track.add("pluck", at(b), mid[1], beat * 0.3, 0.35 * g)
            track.add("pluck", at(b), mid[2], beat * 0.3, 0.3 * g)
    elif style == "think":
        order = [0, 2, 1, 2, 3, 2, 1, 2]
        for k, i in enumerate(order):
            if not (bar_no % 4 == 3 and k > 4):
                track.add("marimba", at(k * 0.5 + (0.04 if k % 2 else 0)), mid[i], beat * 0.4, (0.34 if k % 4 == 0 else 0.22) * g)
        track.add("bass", at(0), low, beat * 2, 0.55 * g)
        track.add("bass", at(2.5), low * 1.5, beat, 0.4 * g)
    elif style == "waltz":
        track.add("bass", at(0), low, beat * 2, 0.55 * g)
        for b in (1, 2):
            for i in (1, 2):
                track.add("pluck", at(b), mid[i], beat * 0.7, 0.26 * g)
        for f in mid[1:]:
            track.add("strings", at(0), f, beat * 3, 0.34 * g)
    elif style == "jog":
        for b in (0, 1, 2, 3):
            track.add("bass", at(b), low if b % 2 == 0 else low * 1.5, beat * 0.5, (0.65 if b % 2 == 0 else 0.45) * g)
            for k, f in enumerate(mid[1:]):  # strummed upstroke
                track.add("pluck", at(b + 0.5) + k * 0.011, f, beat * 0.25, 0.28 * g, loose=0.004)
    elif style == "bossa":
        track.add("bass", at(0), low, beat * 1.4, 0.65 * g)
        track.add("bass", at(1.5), low * 1.5, beat * 0.4, 0.4 * g)
        track.add("bass", at(2), low * 1.5, beat * 1.5, 0.55 * g)
        for b in ((0, 0.75, 1.5, 2.5, 3.25) if bar_no % 2 == 0 else (0.5, 1.5, 2, 3)):
            for k, f in enumerate(mid[1:]):
                track.add("pluck", at(b) + k * 0.014, f, beat * 0.5, 0.2 * g, loose=0.006)
    elif style == "creep":
        walk = [0, 1, 2, 3, 4, 3, 2, 1]
        for k, step in enumerate(walk):
            if k % 2 == 0 or bar_no % 2:
                track.add("pluck", at(k * 0.5), low * 2 * 2 ** (step / 12), beat * 0.3, 0.45 * g, loose=0.012)
        track.add("bass", at(0), low, beat, 0.4 * g)
    elif style == "warm":
        for f in mid[1:]:
            track.add("strings", at(0), f, beat * 4, 0.3 * g)
        for k, i in enumerate([0, 1, 2, 3, 2, 1]):
            track.add("piano", at(k * 0.66), mid[i], beat, 0.24 * g, loose=0.014)
        track.add("bass", at(0), low, beat * 3, 0.4 * g)


def play_perc(track, style, t, beat, bar, bar_no):
    if style == "light" and bar_no % 4 in (1, 3):
        for b, f in ((1.5, 1100), (3.5, 820)):
            track.add("wood", t + b * beat, f, 0.1, 0.3)
    elif style == "clock":
        for b in range(bar):
            track.add("wood", t + b * beat, 1250 if b % 2 == 0 else 930, 0.1, 0.24, loose=0.002)
    elif style == "shake":
        for k in range(bar * 2):
            track.add("shaker", t + k * beat / 2, 0, 0.1, 0.55 if k % 2 else 0.3, loose=0.005)
    elif style == "brush":
        for k in range(bar * 2):
            track.add("shaker", t + k * beat / 2, 0, 0.1, 0.35 if k % 4 == 2 else 0.16)


def play_melody(track, name, phrase, t, beat, gain):
    b = 0.0
    for token in phrase.replace("|", " ").split():
        note, length = token.split(":")
        length = float(length)
        if note != "-":
            track.add(name, t + b * beat, hz(note), length * beat * 0.92, 0.55 * gain)
        b += length


def play_cue(track, cue, start, end, slow_from=None):
    beat, bar = 60 / cue["bpm"], cue["bar"]
    chords, (voice, phrases) = cue["chords"].split(), cue["lead"]
    t, n = start, 0
    while t < end - 0.4:
        stretch = 1.0 if slow_from is None or t < slow_from else min(1.7, 1.0 + (t - slow_from) / 14)  # running out of breath
        b = beat * stretch
        gain = 0.75 if n < 2 else 1.0
        play_comp(track, cue["comp"], t, b, chords[n % len(chords)], n, gain)
        play_perc(track, cue["perc"], t, b, bar, n)
        if n % len(chords) == 0 and n >= 2 - 2 * (cue["comp"] in ("sneak", "waltz")):
            turn = n // len(chords)
            if turn % 3 != 2:  # every third time round the tune rests
                play_melody(track, voice, phrases[turn % len(phrases)], t, b, 1.0 if turn else 0.85)
        t += b * bar
        n += 1


def chapter_flourish(track, t):
    for k, note in enumerate(("G4", "C5", "E5", "G5")):
        track.add("marimba", t + 0.1 + k * 0.085, hz(note), 0.3, 0.6, loose=0.004)
    track.add("pluck", t + 0.55, hz("C5"), 0.5, 0.5)
    track.add("bass", t + 0.55, hz("C2"), 0.6, 0.7)
    track.add("wood", t + 0.82, 900, 0.1, 0.55)


def score(tl):
    total = tl["duration"]
    full = np.zeros((int(total * SR), 2))
    gate = np.ones(int(total * SR))
    for (a, b) in SILENCES:
        i, j = int(moment(tl, *a) * SR), int(moment(tl, *b) * SR)
        down, up = int(0.09 * SR), int(0.5 * SR)
        gate[i:j] = 0
        gate[max(0, i - down):i] = np.minimum(gate[max(0, i - down):i], np.linspace(1, 0, min(down, i)))
        tail = gate[j:j + up]
        gate[j:j + up] = np.minimum(tail, np.linspace(0, 1, up)[:len(tail)])
    for sec in tl["sections"]:
        sid, start, end = sec["id"], sec["start"], sec["end"]
        length = end - start
        track = Track(length)
        begin = sec["lead"] if sec["lead"] >= 1.4 else 0.0
        if begin:
            chapter_flourish(track, 0.0)
        slow = moment(tl, "hobby", 4) - start if sid == "hobby" else None
        play_cue(track, CUES[sid], begin, length - 0.3, slow)
        if sid == "truth":  # the cloud-borne dog gets a proper final chord
            t = moment(tl, "truth", 10, "pancake") - start
            for k, note in enumerate(("C4", "E4", "G4", "C5", "E5", "G5")):
                track.add("piano", t + k * 0.09, hz(note), 2.0, 0.5)
        if sid == "end":  # the theme comes back for the end screen
            t = moment(tl, "end", 7, "end", 0.7) - start
            play_cue(track, CUES["hook"], t, length - 1.6)
            for k, note in enumerate(("G4", "C5", "E5", "C6")):
                track.add("marimba", length - 1.5 + k * 0.12, hz(note), 0.5, 0.6)
            track.add("bass", length - 1.14, hz("C2"), 1.0, 0.8)
        y = track.render(length + 1.0)
        fade_out = int(0.35 * SR)
        keep = int(length * SR)
        y[keep - fade_out:keep] *= np.linspace(1, 0, fade_out)[:, None]
        i = int(start * SR)
        n = min(keep, len(full) - i)
        full[i:i + n] += y[:n]
    full *= gate[:, None]
    return full


# ---------------------------------------------------------------- stingers
def violins():
    track = Track(3.2)
    for at, note, dur in ((0.0, "E5", 0.55), (0.55, "G5", 0.35), (0.9, "C6", 1.6)):
        track.add("strings", at, hz(note), dur, 0.95)
        track.add("strings", at, hz(note) / 2, dur, 0.6)
    for f in ("C4", "E4", "G4"):
        track.add("strings", 0.9, hz(f), 1.6, 0.55)
    for k, note in enumerate(("C5", "E5", "G5", "C6", "E6")):
        track.add("celesta", 1.0 + k * 0.07, hz(note), 0.4, 0.35)
    return track.render(3.2)


def bells():
    track = Track(3.8)
    for k, note in enumerate(("E5", "C5", "D5", "G4", "E5", "C6")):
        track.add("bell", k * 0.27, hz(note), 1.5, 0.75, loose=0.015)
    return track.render(3.8)


def doorbell():
    track = Track(2.2)
    track.add("bell", 0.0, hz("E5"), 0.8, 0.9, loose=0)
    track.add("bell", 0.45, hz("C5"), 1.2, 0.9, loose=0)
    return track.render(2.2)


def save(name, y):
    OUT.mkdir(parents=True, exist_ok=True)
    peak = np.abs(y).max()
    sf.write(OUT / f"{name}.wav", y * (0.7 / peak), SR, subtype="PCM_16")
    print(f"{name}.wav {len(y) / SR:.1f}s")


def main():
    tl = timeline()
    if sys.argv[1:] == ["demo"]:
        parts = []
        for name in ("hook", "wedding", "hobby"):
            track = Track(10)
            play_cue(track, CUES[name], 0.1, 9.6)
            y = track.render(10)
            y[-SR // 2:] *= np.linspace(1, 0, SR // 2)[:, None]
            parts.append(y)
        save("demo", np.concatenate(parts))
        return
    save("score", score(tl))
    save("violins", violins())
    save("bells", bells())
    save("doorbell", doorbell())


if __name__ == "__main__":
    main()
