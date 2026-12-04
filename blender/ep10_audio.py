"""صوت حلقة «القرد سرق قبعة سند!»: موسيقى أصلية بطابع غابة مرح + مؤثرات مرتبطة بالحركة.

لا تعليق صوتي. ضحكة القرد وعصافير الغابة من Mixkit (assets/sfx/mixkit، رخصة Mixkit المجانية)،
وباقي المؤثرات والموسيقى مولّدة هنا بالرياضيات.

    python blender/ep10_audio.py --events build/ep10/events.json --out build/ep10/audio.wav
"""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ep09_audio as A  # noqa: E402  (الآلات والمؤثرات المشتركة)

SR = A.SR
DUR = 35.0
SFX_DIR = HERE.parent / "assets" / "sfx" / "mixkit"
rng = np.random.default_rng(23)


def load_wav(name):
    with wave.open(str(SFX_DIR / name)) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float) / 32768
    x = raw.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        t_new = np.arange(int(len(x) * SR / sr)) / SR
        x = np.interp(t_new, np.arange(len(x)) / sr, x)
    return x / (np.max(np.abs(x)) + 1e-9)


# ------------------------------------------------------------ مؤثرات إضافية
def sfx_munch():
    out = np.zeros(int(0.25 * SR))
    for k in range(3):
        n = A.noise(0.05)
        b = (n - A.lowpass(n, 0.2)) * A.env(len(n), 0.001, 0.012)
        i = int(k * 0.07 * SR)
        out[i:i + len(b)] += b
    return out * 0.9


def sfx_jump():
    t = A.t_axis(0.3)
    f = 220 + 700 * (t / 0.3) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.005, 0.12) * 0.55


def sfx_land():
    return A.sfx_thud() * 0.5


def sfx_swoosh():
    n = A.noise(0.35)
    t = A.t_axis(0.35)
    return A.lowpass(n, 0.08 + 0.3 * np.sin(np.pi * t / 0.35)) * np.sin(np.pi * t / 0.35) * 0.9


GIGGLE = load_wav("monkey-giggle-cartoon.wav")
BIRDS = load_wav("forest-birds-ambience.wav")

SFX = {"steps": (A.sfx_step, 0.3), "thud": (A.sfx_thud, 0.8), "sparkle": (A.sfx_sparkle, 0.6),
       "clap": (A.sfx_clap, 0.6), "whoosh": (A.sfx_whoosh, 0.55), "plop": (A.sfx_plop, 0.85),
       "munch": (sfx_munch, 0.7), "jump": (sfx_jump, 0.6), "land": (sfx_land, 0.7), "swoosh": (sfx_swoosh, 0.6)}


# ------------------------------------------------------------ موسيقى أصلية: «غابة مرحة»
BPM = 120
BEAT = 60 / BPM
SECTIONS = [(0.0, 2.0, "hook"), (2.0, 9.0, "tease"), (9.0, 13.0, "oops"), (13.0, 19.0, "idea"),
            (19.0, 26.0, "trade"), (26.0, 35.0, "joy")]
CHORDS = {"hook": [50], "tease": [50, 55, 57, 50], "oops": [52, 50, 52, 45], "idea": [50, 54, 55, 57],
          "trade": [55, 57, 50, 57], "joy": [50, 55, 57, 50]}
SCALE = {"hook": [74, 78, 81], "tease": [74, 76, 78, 81, 78, 76], "oops": [69, 68, 67, 66],
         "idea": [78, 81, 83, 86], "trade": [74, 78, 79, 81, 83], "joy": [74, 76, 78, 81, 83, 81, 78, 76]}


def bongo(high=True):
    t = A.t_axis(0.18)
    f = (330 if high else 220) * (1 + 0.6 * np.exp(-t / 0.01))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.001, 0.05)


def music(buf):
    m = np.zeros_like(buf)
    t, i = 0.0, 0
    while t < DUR:
        mood = next(s for s in SECTIONS if s[0] <= t < s[1])[2]
        bar = int(t / (4 * BEAT))
        root = CHORDS[mood][bar % len(CHORDS[mood])]
        sc = SCALE[mood]
        if i % 4 == 0:
            A.add(m, A.bass(root - 12, 4 * BEAT * 0.9), t, 0.5)
        # بونغو بإيقاع غابة: دم-تك-تك-دم
        A.add(m, bongo(False), t, 0.45, -0.3)
        A.add(m, bongo(True), t + BEAT * 0.5, 0.35, 0.3)
        if i % 2:
            A.add(m, bongo(True), t + BEAT * 0.75, 0.25, 0.3)
        A.add(m, A.shaker(), t + BEAT * 0.25, 0.18, 0.2)
        if mood == "oops":
            A.add(m, A.pluck(sc[i % len(sc)] - 12), t, 0.55)          # هبوط كوميدي
        elif mood == "hook":
            A.add(m, A.marimba(sc[i % len(sc)]), t, 0.5)
        else:
            A.add(m, A.marimba(sc[i % len(sc)]), t, 0.42, -0.1)
            if mood in ("tease", "joy"):
                A.add(m, A.marimba(sc[(i + 3) % len(sc)] - 12), t + BEAT * 0.5, 0.3, 0.15)
            if mood == "idea" and i % 4 == 0:
                A.add(m, A.bell(sc[0] + 12, 1.0), t, 0.2, 0.3)
            if mood == "joy" and i % 4 == 2:
                A.add(m, A.bell(sc[2] + 12, 0.8), t, 0.16, -0.3)
        t += BEAT
        i += 1
    n = m.shape[1]
    fade = int(0.4 * SR)
    m[:, n - fade:] *= np.linspace(1, 0.4, fade)
    m[:, :int(0.05 * SR)] *= np.linspace(0.4, 1, int(0.05 * SR))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ev = json.load(open(a.events))
    buf = np.zeros((2, int(DUR * SR)))
    buf += music(buf) * 0.55
    # عصافير الغابة خلفية هادئة متكررة
    reps = int(np.ceil(DUR * SR / len(BIRDS)))
    amb = np.tile(BIRDS, reps)[: buf.shape[1]]
    buf[0] += amb * 0.06
    buf[1] += np.roll(amb, int(0.4 * SR)) * 0.06
    for t in ev.get("giggle", []):
        A.add(buf, GIGGLE[: int(1.6 * SR)] * A.env(min(len(GIGGLE), int(1.6 * SR)), 0.005, 5.0), t, 0.75, 0.15)
    cache = {}
    for kind, times in ev.items():
        if kind not in SFX:
            continue
        fn, g = SFX[kind]
        for i, t in enumerate(times):
            key = (kind, i % 3)
            if key not in cache:
                cache[key] = fn()
            A.add(buf, cache[key], t, g * (0.85 + 0.3 * rng.random()), float(rng.uniform(-0.3, 0.3)))
    peak = np.max(np.abs(buf)) or 1
    buf = np.tanh(buf / peak * 1.4) * 0.89
    pcm = (buf.T * 32767).astype("<i2")
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", a.out)


if __name__ == "__main__":
    main()
