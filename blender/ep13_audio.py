"""صوت حلقة «سند وميراي وفرخ البطة الضائع»: موسيقى أصلية مرحة بأقسام تتبع القصة، ونغمات قصيرة ملفتة بين الأحداث،
ومؤثرات مرتبطة بالحركة.

لا تعليق صوتي ولا كلام. الموسيقى ونغمات الانتقال وأصوات البط والضفدع والماء مولّدة هنا بالرياضيات (ملك للقناة).
ضحكة الطفل و«بوينغ» وخلفية العصافير من Mixkit (assets/sfx/mixkit، رخصة Mixkit المجانية).

الأقسام: حزن خفيف (صندوق موسيقى) ← لعب ومطاردة الفراشة (ماريمبا نطّاطة) ← «دينغ؟» سؤال وهدوء ← خطوات على رؤوس
الأصابع ← أمل (هارب صاعد) ← مشي مرح ← الضفدع (باصون كوميدي + بوينغ + رذاذ) ← نفير فرح ← مطاردة سريعة ←
لقاء الأم (تصاعد وطبول وجرس) ← شكر هادئ ← ختام احتفالي بكورد أخير.

    python blender/ep13_audio.py --events build/ep13/events.json --out build/ep13/audio.wav
"""
import argparse
import json
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ep09_audio as A  # noqa: E402
import ep11_audio as B  # noqa: E402

SR = A.SR
DUR = 52.0
BPM = 120
BEAT = 60 / BPM
rng = np.random.default_rng(13)
T = A.t_axis
hz = A.hz


# ------------------------------------------------------------ آلات ونغمات انتقال
def harp_gliss(notes, step=0.05, d=0.9):
    out = np.zeros(int((len(notes) * step + d) * SR))
    for k, n in enumerate(notes):
        p = A.pluck(n, d) * 0.5
        i = int(k * step * SR)
        out[i:i + len(p)] += p
    return out


def bassoon(note, d):
    """باصون كوميدي: منشار داكن بنفَس خفيف."""
    t = T(d)
    f = hz(note)
    s = sum(np.sin(2 * np.pi * f * k * t) * (0.62 ** k) for k in range(1, 9))
    s = A.lowpass(s, 0.12) * A.env(len(t), 0.02, d * 0.5)
    return s / (np.max(np.abs(s)) + 1e-9)


def chord(notes, d, inst="pad"):
    out = np.zeros(int(d * SR))
    for n in notes:
        x = B.saw(n, d, 0.45, 0.08, d * 0.7) if inst == "pad" else A.bell(n, d)
        out[: len(x)] += x[: len(out)]
    return out / max(1, len(notes))


def sting_question():          # «دينغ؟» ثلاث نغمات صاعدة تنتهي معلّقة
    out = np.zeros(int(1.4 * SR))
    for k, n in enumerate((79, 83, 88)):
        g = B.glock(n, 0.8) * (0.55 + 0.15 * k)
        i = int(k * 0.16 * SR)
        out[i:i + len(g)] += g[: len(out) - i]
    return out


def sting_fanfare():           # نفير فرح قصير + صنج
    out = np.zeros(int(1.6 * SR))
    for k, (ns, st) in enumerate((((67, 72, 76), 0.0), ((67, 72, 76), 0.14), ((72, 76, 79, 84), 0.3))):
        c = chord(ns, 1.1 if k == 2 else 0.14, "pad") * 1.4
        i = int(st * SR)
        out[i:i + len(c)] += c[: len(out) - i]
    cy = B.cymbal(1.2) * 0.35
    i = int(0.3 * SR)
    out[i:i + len(cy)] += cy[: len(out) - i]
    return out


def sting_swell():             # تصاعد اللقاء: لفّة طبل + صنج + كورد دافئ
    d = 2.6
    out = np.zeros(int(d * SR))
    for k in range(14):
        tm = B.timpani(38, 0.3) * (0.15 + 0.05 * k)
        i = int(k * 0.05 * SR)
        out[i:i + len(tm)] += tm[: len(out) - i]
    cy = B.cymbal(1.8) * 0.5
    i = int(0.7 * SR)
    out[i:i + len(cy)] += cy[: len(out) - i]
    c = chord((60, 64, 67, 72), 1.9, "pad") * 1.2
    out[i:i + len(c)] += c[: len(out) - i]
    return out


def sfx_croak():               # «نقّ نقّ» ضفدع: نبضات حنجرة منخفضة مع رنين
    out = np.zeros(int(0.5 * SR))
    for k in range(2):
        d = 0.16
        n = int(d * SR)
        t = np.arange(n) / SR
        ph = np.cumsum(95 + 30 * (t / d)) / SR
        pulse = np.exp(-(ph % 1.0) * 7)
        src = np.diff(np.concatenate([[0], pulse]))
        y = A.resonator(src, 480, 120) + 0.7 * A.resonator(src, 1250, 200) + 0.3 * A.resonator(src, 2300, 300)
        y = np.tanh(y / (np.max(np.abs(y)) + 1e-9) * 2.0) * np.sin(np.pi * t / d)
        i = int(k * 0.19 * SR)
        out[i:i + n] += y
    return out / (np.max(np.abs(out)) + 1e-9)


def sfx_big_splash():
    s = A.sfx_splash() * 1.2
    p = A.sfx_plop()
    s[: len(p)] += p * 0.8
    return s


# ------------------------------------------------------------ الموسيقى حسب الأقسام
SECTIONS = [(0.0, 3.0, "lost"), (3.0, 8.0, "play"), (8.0, 11.0, "hush"), (11.0, 15.5, "tiptoe"), (15.5, 18.0, "hope"),
            (18.0, 23.0, "walk"), (23.0, 28.6, "frog"), (28.6, 30.0, "yay"), (30.0, 35.5, "chase"),
            (35.5, 38.5, "reunion"), (38.5, 46.0, "thanks"), (46.0, DUR, "finale")]
ROOTS = {"lost": [57, 53], "play": [48, 53, 55, 48], "hush": [57], "tiptoe": [50, 52], "hope": [53, 55],
         "walk": [48, 57, 53, 55], "frog": [45, 43], "yay": [48], "chase": [48, 55, 57, 53],
         "reunion": [53, 48], "thanks": [48, 53], "finale": [48, 53, 55, 48]}
MEL = {"lost": [69, 72, 71, 67, 69], "play": [72, 76, 79, 76, 74, 77, 76, 72], "hush": [76],
       "tiptoe": [62, 65, 64, 67], "hope": [72, 76, 79, 84], "walk": [72, 74, 76, 79, 76, 74, 72, 67],
       "frog": [45, 48, 47, 43], "yay": [79], "chase": [79, 81, 79, 76, 77, 79, 81, 84],
       "reunion": [76, 79, 84, 83], "thanks": [76, 74, 72, 74, 76, 79], "finale": [72, 76, 79, 84, 81, 79, 76, 79]}


def music():
    m = np.zeros((2, int(DUR * SR)))
    t = 0.0
    bi = 0
    while t < DUR - 0.01:
        mood = next(s for s in SECTIONS if s[0] <= t < s[1])[2]
        bar = int(t / (4 * BEAT))
        root = ROOTS[mood][bar % len(ROOTS[mood])]
        mel = MEL[mood]
        note = mel[bi % len(mel)]
        if mood == "lost":
            if bi % 2 == 0:
                A.add(m, B.musicbox(note + 12, 1.2), t, 0.42, 0.1)
            if bi % 4 == 0:
                A.add(m, B.pad([root, root + 3, root + 7], 4 * BEAT), t, 0.22)
        elif mood == "play":
            A.add(m, A.marimba(note, 0.4), t, 0.45, -0.15)
            A.add(m, A.marimba(mel[(bi + 3) % len(mel)] - 12, 0.3), t + BEAT / 2, 0.3, 0.15)
            if bi % 4 == 0:
                A.add(m, A.bass(root - 12, 4 * BEAT * 0.9), t, 0.5)
            A.add(m, A.kick(), t, 0.42 if bi % 2 == 0 else 0.0)
            A.add(m, A.shaker(), t + BEAT / 2, 0.25, 0.3)
        elif mood == "hush":
            if bi % 4 == 2:
                A.add(m, A.pluck(64, 0.5), t, 0.25)
        elif mood == "tiptoe":
            A.add(m, A.pluck(note - 12, 0.3), t, 0.5, -0.1)
            if bi % 2:
                A.add(m, B.glock(note + 12, 0.4), t + BEAT / 2, 0.18, 0.2)
        elif mood == "hope":
            if bi % 4 == 0:
                A.add(m, B.pad([root, root + 4, root + 7], 4 * BEAT), t, 0.3)
            A.add(m, A.marimba(note, 0.5), t, 0.4)
        elif mood == "walk":
            A.add(m, A.marimba(note, 0.4), t, 0.42, -0.15)
            if bi % 4 == 0:
                A.add(m, A.bass(root - 12, 4 * BEAT * 0.9), t, 0.5)
            A.add(m, A.kick(), t, 0.35 if bi % 2 == 0 else 0.0)
            A.add(m, A.shaker(), t + BEAT / 2, 0.22, 0.3)
            if bi % 4 == 3:
                A.add(m, B.clap(), t, 0.25)
        elif mood == "frog":
            if bi % 2 == 0:
                A.add(m, bassoon(note, 0.32), t, 0.5)
            A.add(m, A.pluck(note + 24, 0.2), t + BEAT / 2, 0.2, 0.2)
        elif mood == "chase":
            A.add(m, A.marimba(note, 0.3), t, 0.45, -0.1)
            A.add(m, A.pluck(mel[(bi + 2) % len(mel)] - 12, 0.25), t + BEAT / 2, 0.35, 0.1)
            A.add(m, A.kick(), t, 0.45)
            A.add(m, A.shaker(), t + BEAT / 4, 0.22, 0.3)
            A.add(m, A.shaker(), t + 3 * BEAT / 4, 0.22, -0.3)
            if bi % 4 == 0:
                A.add(m, A.bass(root - 12, 4 * BEAT * 0.9), t, 0.55)
        elif mood == "reunion":
            if bi % 2 == 0:
                A.add(m, A.bell(note, 1.4), t, 0.25)
        elif mood == "thanks":
            A.add(m, A.marimba(note, 0.5), t, 0.35)
            if bi % 4 == 0:
                A.add(m, B.pad([root, root + 4, root + 7], 4 * BEAT), t, 0.22)
                A.add(m, A.bass(root - 12, 4 * BEAT * 0.9), t, 0.35)
        elif mood == "finale" and t < DUR - 1.6:
            A.add(m, A.marimba(note, 0.4), t, 0.45, -0.15)
            A.add(m, A.marimba(mel[(bi + 2) % len(mel)] - 12, 0.3), t + BEAT / 2, 0.3, 0.15)
            if bi % 4 == 0:
                A.add(m, A.bass(root - 12, 4 * BEAT * 0.9), t, 0.5)
                A.add(m, A.bell(note + 12, 1.0), t, 0.16, 0.3)
            A.add(m, A.kick(), t, 0.4 if bi % 2 == 0 else 0.0)
            A.add(m, A.shaker(), t + BEAT / 2, 0.22, 0.3)
        t += BEAT
        bi += 1
    # الكورد الأخير
    A.add(m, chord((48, 60, 64, 67, 72), 2.2, "pad"), DUR - 2.1, 0.8)
    A.add(m, A.bell(84, 2.0), DUR - 2.1, 0.3)
    n = m.shape[1]
    f = int(0.5 * SR)
    m[:, n - f:] *= np.linspace(1, 0, f) ** 1.5
    return m


STINGS = [(0.05, lambda: B.glock(88, 1.2) * 0.6, 0.35), (8.0, sting_question, 0.6), (15.4, lambda: harp_gliss([67, 72, 76, 79, 84, 88]), 0.5),
          (28.55, sting_fanfare, 0.7), (35.45, sting_swell, 0.75), (46.0, lambda: harp_gliss([60, 64, 67, 72, 76, 79, 84, 88]), 0.5)]

SYN = {"steps": (A.sfx_step, 0.22), "run": (A.sfx_step, 0.28), "duck_steps": (B.sfx_tick, 0.22),
       "peep": (A.sfx_peep, 0.5), "quack": (A.sfx_quack, 0.55), "hop": (B.sfx_jump, 0.35), "croak": (sfx_croak, 0.7),
       "splash": (sfx_big_splash, 0.8), "sparkle": (A.sfx_sparkle, 0.5), "clap": (B.clap, 0.6),
       "water_in": (A.sfx_plop, 0.5), "hearts": (lambda: harp_gliss([76, 79, 83, 88, 91], 0.06, 0.7), 0.45)}
WAV = {"giggle": ("kid-giggle-laugh.wav", 0.4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ev = json.load(open(a.events))
    buf = np.zeros((2, int(DUR * SR)))
    buf += music() * 0.55
    birds = B.load_wav("forest-birds-ambience.wav")
    for k in np.arange(0, DUR, len(birds) / SR * 0.9):                  # خلفية عصافير هادئة
        A.add(buf, birds * A.env(len(birds), 0.3, 1.5), float(k), 0.07, float(rng.uniform(-0.5, 0.5)))
    for t0, fn, g in STINGS:
        A.add(buf, fn(), t0, g)
    A.add(buf, B.load_wav("boing-hit.wav", 0.9), 27.72, 0.45)                 # قفزة الضفدع
    cache = {}
    for kind, times in ev.items():
        for i, t in enumerate(times):
            if t >= DUR - 0.05:
                continue
            pan = float(rng.uniform(-0.25, 0.25))
            if kind in WAV:
                name, g = WAV[kind]
                A.add(buf, B.load_wav(name), t, g, pan)
            if kind in SYN:
                fn, g = SYN[kind]
                key = (kind, i % 3)
                if key not in cache:
                    cache[key] = fn()
                A.add(buf, cache[key], t, g * (0.85 + 0.3 * rng.random()), pan)
    peak = np.max(np.abs(buf)) or 1
    buf = np.tanh(buf / peak * 1.4) * 0.89
    pcm = (buf.T * 32767).astype("<i2")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", a.out)


if __name__ == "__main__":
    main()
