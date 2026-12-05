"""صوت حلقة «الجرو أضاع كرته!»: موسيقى أنمي مرحة أصلية بأقسام تتبع القصة + مؤثرات مرتبطة بالحركة.

لا تعليق صوتي. أصوات الجرو وضحكات الأطفال والبطة المطاطية والبريق من Mixkit
(assets/sfx/mixkit، رخصة Mixkit المجانية)، وباقي المؤثرات والموسيقى مولّدة هنا بالرياضيات.

الأقسام: صدمة (ضربة درامية) ← حزن (صندوق موسيقى صغير) ← ذعر (بيتزيكاتو سريع متصاعد) ← سحر (هارب صاعد)
← محقّق متسلّل (باص بيتزيكاتو على رؤوس الأصابع) ← صمت كوميدي + «واه واه» ← نفير الاكتشاف ← احتفال أنمي.

    python blender/ep11_audio.py --events build/ep11/events.json --out build/ep11/audio.wav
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
DUR = 95.0
SFX_DIR = HERE.parent / "assets" / "sfx" / "mixkit"
rng = np.random.default_rng(31)


def load_wav(name, max_s=None):
    with wave.open(str(SFX_DIR / name)) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        sw = w.getsampwidth()
        raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(float)
    x = (x - 128) / 128 if sw == 1 else x / float(2 ** (8 * sw - 1))
    x = x.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        t_new = np.arange(int(len(x) * SR / sr)) / SR
        x = np.interp(t_new, np.arange(len(x)) / sr, x)
    if max_s:
        x = x[: int(max_s * SR)]
        x = x * A.env(len(x), 0.003, max_s * 0.85)
    return x / (np.max(np.abs(x)) + 1e-9)


T = A.t_axis
hz = A.hz


# ------------------------------------------------------------ آلات جديدة لهذه الحلقة
def saw(note, d, bright=0.5, a=0.01, r=None):
    """نحاس/وتريات مركّبة من توافقيات (منشار ناعم)."""
    t = T(d)
    f = hz(note)
    s = sum(np.sin(2 * np.pi * f * k * t) * (bright ** (k - 1)) / k for k in range(1, 8))
    return s * A.env(len(t), a, r or d * 0.6) * 0.6


def brass(notes, d):
    return sum(saw(n, d, 0.72, 0.02, d * 0.5) for n in notes) / len(notes)


def pad(notes, d):
    t = T(d)
    s = sum(np.sin(2 * np.pi * hz(n) * t) + np.sin(2 * np.pi * hz(n) * 1.004 * t) for n in notes)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5)
    return s * e / (2 * len(notes))


def glock(note, d=0.6):
    t = T(d)
    f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.08)
    return s * A.env(len(t), 0.001, 0.35)


def musicbox(note, d=0.9):
    t = T(d)
    f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.04)
    return s * np.exp(-t / 0.45)


def timpani(note=38, d=0.9):
    t = T(d)
    f = hz(note) * (1 + 0.15 * np.exp(-t / 0.03))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * A.lowpass(A.noise(d), 0.05) * np.exp(-t / 0.05)
    return s * A.env(len(t), 0.002, 0.5)


def cymbal(d=1.2):
    n = A.noise(d)
    hp = n - A.lowpass(n, 0.3)
    return hp * A.env(len(n), 0.002, d * 0.6) * 0.5


def snare():
    n = A.noise(0.18)
    t = T(0.18)
    return ((n - A.lowpass(n, 0.15)) * 0.7 + 0.5 * np.sin(2 * np.pi * 190 * t)) * A.env(len(n), 0.001, 0.06)


def clap():
    out = np.zeros(int(0.2 * SR))
    for k in range(3):
        n = A.noise(0.04)
        b = (n - A.lowpass(n, 0.25)) * A.env(len(n), 0.001, 0.015)
        i = int(k * 0.012 * SR)
        out[i:i + len(b)] += b
    tail = A.noise(0.15)
    out[int(0.03 * SR):int(0.03 * SR) + len(tail)] += (tail - A.lowpass(tail, 0.25)) * A.env(len(tail), 0.001, 0.05) * 0.5
    return out * 0.7


def wahwah(d=1.6):
    """«واه واه واه» ترومبون كوميدي نازل (فشل لطيف)."""
    out = np.zeros(int(d * SR))
    for k, (note, ln) in enumerate(((58, 0.32), (57, 0.32), (56, 0.32), (55, 0.7))):
        t = T(ln)
        f = hz(note) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t) * (t > 0.3))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = sum(np.sin(ph * kk) * (0.75 ** kk) for kk in range(1, 9))
        wah = 0.5 + 0.5 * np.sin(np.pi * np.minimum(1, t / (ln * 0.8)))
        s = A.lowpass(s, 0.04 + 0.25 * wah) * A.env(len(t), 0.03, ln * 0.6)
        i = int(k * 0.36 * SR)
        out[i:i + len(s)] += s[: len(out) - i]
    return out / (np.max(np.abs(out)) + 1e-9)


# ------------------------------------------------------------ مؤثرات مولّدة
def sfx_plip():                       # قطرة العرق
    t = T(0.18)
    f = 900 + 1600 * (t / 0.18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.002, 0.05) * 0.6


def sfx_rustle(d=1.1):                # حفيف الشجيرات
    n = A.noise(d)
    t = T(d)
    mod = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * t + 3 * np.sin(2 * np.pi * 1.3 * t)))
    bp = A.lowpass(n, 0.35) - A.lowpass(n, 0.06)
    return bp * mod * A.env(len(n), 0.05, d * 0.5) * 1.6


def sfx_tick():                       # خطوة قدم الجرو الصغيرة
    t = T(0.05)
    return np.sin(2 * np.pi * 1800 * t) * A.env(len(t), 0.001, 0.012) * 0.5


def sfx_tiptoe():                     # خطوة على رؤوس الأصابع (نقرة خشبية ناعمة)
    t = T(0.09)
    return (np.sin(2 * np.pi * 1100 * t) + 0.5 * np.sin(2 * np.pi * 1650 * t)) * A.env(len(t), 0.001, 0.025) * 0.5


def sfx_jump():
    t = T(0.3)
    f = 260 + 800 * (t / 0.3) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.005, 0.12) * 0.5


def sfx_lick():                       # «سلرب» لعقة مضحكة
    d = 0.4
    t = T(d)
    n = A.noise(d)
    f = 0.05 + 0.15 * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t))
    return A.lowpass(n, f) * A.env(len(t), 0.01, 0.15) * 2.2


def sfx_pat():
    return A.lowpass(A.noise(0.08), 0.12) * A.env(int(0.08 * SR), 0.002, 0.03) * 1.5


def sfx_impact():
    c = cymbal(1.4) * 0.6
    c[: int(0.9 * SR)] += timpani(31, 0.9) * 0.9
    return c


def sfx_sneeze():                     # «آآ… تشو!» صغيرة لطيفة
    d = 0.5
    t = T(d)
    a = np.sin(2 * np.pi * np.cumsum(600 + 500 * t / d) / SR) * (t < 0.3) * np.minimum(1, t / 0.25) * 0.3
    n = A.noise(d)
    burst = (n - A.lowpass(n, 0.3)) * (t >= 0.3) * np.exp(-np.maximum(0, t - 0.3) / 0.04)
    return a + burst * 1.2


def sfx_breath(d=0.9):
    n = A.noise(d)
    t = T(d)
    return A.lowpass(n, 0.06) * np.sin(np.pi * t / d) * 1.5


def sfx_dizzy(d=0.8):                 # نغمة «دوخة» متموّجة
    t = T(d)
    f = 900 + 250 * np.sin(2 * np.pi * 6 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.02, 0.4) * 0.5


def sfx_pop():
    t = T(0.12)
    f = 500 * np.exp(-t / 0.03) + 200
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.001, 0.04)


WAV = {
    "whimper": (load_wav("dog-whimper-sad.wav"), 0.75),
    "whimper2": (load_wav("dog-sad-whimper.wav"), 0.6),
    "panic": (load_wav("cartoon-panic-squeak.wav"), 0.7),
    "idea": (load_wav("fairy-magic-sparkle.wav"), 0.6),
    "magic": (load_wav("magic-sparkle-whoosh.wav"), 0.7),
    "sniff": (load_wav("dog-sniffing.wav", 1.1), 0.55),
    "squeak": (load_wav("rubber-duck-squeak.wav"), 0.85),
    "boing": (load_wav("boing-hit.wav"), 0.7),
    "spot": (load_wav("fairy-magic-sparkle.wav"), 0.55),
    "found": (load_wav("magic-wand-sparkle.wav"), 0.75),
    "bark": (load_wav("puppy-barks-happy.wav", 1.3), 0.75),
    "giggle": (load_wav("kid-giggle-laugh.wav"), 0.8),
    "laugh": (load_wav("child-laughing-happily.wav"), 0.8),
}
SYN = {"steps": (A.sfx_step, 0.28), "tiptoe": (sfx_tiptoe, 0.3), "paws": (sfx_tick, 0.25), "sweat": (sfx_plip, 0.5),
       "trail": (A.sfx_sparkle, 0.35), "rustle": (sfx_rustle, 0.6), "jump": (sfx_jump, 0.5), "land": (A.sfx_thud, 0.35),
       "whoosh": (A.sfx_whoosh, 0.6), "confetti": (sfx_pop, 0.7), "lick": (sfx_lick, 0.6), "sparkle": (A.sfx_sparkle, 0.5),
       "pat": (sfx_pat, 0.4), "clap": (clap, 0.45), "sneeze": (sfx_sneeze, 0.8), "petals": (A.sfx_sparkle, 0.3),
       "climb": (sfx_tiptoe, 0.4), "breath_in": (sfx_breath, 0.35), "dizzy": (sfx_dizzy, 0.45), "found": (sfx_impact, 0.8), "shock": (lambda: timpani(33, 1.0), 0.0)}


# ------------------------------------------------------------ موسيقى أصلية: «أنمي مرح» — صول الكبير 132bpm
BPM = 132
BEAT = 60 / BPM
G = 67  # صول


def slide_whistle(d=1.0, up=True):
    t = T(d)
    u = t / d
    f = hz(G + 12) * (2 ** ((u if up else 1 - u) * 1.6))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * A.env(len(t), 0.02, d * 0.4)


def sting(m, t):
    """ضربة الصدمة الدرامية + وتر مرتجف نازل."""
    A.add(m, brass([G - 12, G - 6, G], 0.5), t, 0.7)
    A.add(m, timpani(31, 1.2), t, 0.8)
    A.add(m, cymbal(1.5), t, 0.25)
    for k, nt in enumerate((G + 5, G + 4, G + 3, G + 2)):
        tr = saw(nt, 0.32, 0.5, 0.01, 0.25) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * T(0.32)))
        A.add(m, tr, t + 0.55 + k * 0.33, 0.35, -0.2 + 0.13 * k)


def sad_box(m, t0, t1, gain=0.45):
    mel = [76, 79, 83, 81, 79, 76, 74, 76, 71, 74, 76, 79]
    k = 0
    t = t0
    while t < t1 - 0.2:
        A.add(m, musicbox(mel[k % len(mel)]), t, gain, 0.25 * np.sin(k))
        if k % 6 == 0:
            A.add(m, pad([52, 59, 64] if (k // 6) % 2 == 0 else [48, 55, 64], min(6 * 0.34, t1 - t)), t, 0.2)
        t += 0.34
        k += 1


def panic(m, t0, t1):
    t, k = t0, 0
    while t < t1:
        nt = 60 + (k % 8) + (12 if (k // 8) % 2 else 0)
        A.add(m, A.pluck(nt, 0.2), t, 0.5, -0.25 if k % 2 else 0.25)
        if k % 2 == 0:
            A.add(m, snare(), t, 0.26)
        if k % 4 == 0:
            A.add(m, A.bass(43 + (k // 4) % 3, BEAT * 1.8), t, 0.45)
        t += BEAT / 2
        k += 1


def idea_bell(m, t):
    for j, nt in enumerate((G + 24, G + 28, G + 31)):
        A.add(m, glock(nt, 1.1), t + j * 0.12, 0.42 - 0.04 * j)


def calm(m, t0, t1, breaths):
    A.add(m, pad([G - 12, G - 5, G + 4], t1 - t0), t0, 0.3)
    for b in breaths:                                   # موجة صاعدة مع الشهيق ونازلة مع الزفير
        for j, nt in enumerate((G, G + 4, G + 7, G + 12)):
            A.add(m, musicbox(nt + 12, 1.2), b + j * 0.2, 0.22)
        for j, nt in enumerate((G + 12, G + 7, G + 4, G)):
            A.add(m, musicbox(nt + 12, 1.2), b + 0.9 + j * 0.2, 0.18)


def magic(m, t0, t1):
    harp = [G, G + 4, G + 7, G + 11, G + 12, G + 16, G + 19, G + 23]
    r = 0
    while t0 + r * 1.25 < t1 - 1:
        for j, nt in enumerate(harp):
            A.add(m, A.pluck(nt, 0.6), t0 + 0.2 + r * 1.25 + j * 0.06, 0.3, -0.4 + 0.1 * j)
        r += 1
    A.add(m, pad([G - 12, G - 5, G + 4, G + 11], t1 - t0), t0, 0.26)
    for k in range(int((t1 - t0) / 0.32)):
        A.add(m, glock([G + 19, G + 23, G + 24, G + 28][k % 4], 0.5), t0 + 0.4 + k * 0.32, 0.16, 0.3 * np.cos(k))


def sneak(m, t0, t1, rests=()):
    walk_bass = [40, 43, 47, 46, 45, 43, 42, 43]
    t, k = t0, 0
    while t < t1:
        if not any(a <= t < b for a, b in rests):
            A.add(m, A.pluck(walk_bass[k % 8] + 12, 0.3), t, 0.6, -0.15)
            if k % 2 == 1:
                A.add(m, A.shaker(), t, 0.18, 0.3)
            if k % 8 == 0:
                A.add(m, musicbox([76, 75, 76, 79][(k // 8) % 4], 0.6), t + BEAT * 0.5, 0.2, 0.3)
            if k % 8 == 6:
                A.add(m, A.pluck(walk_bass[k % 8] + 24, 0.25), t + BEAT * 0.5, 0.35, 0.2)
        t += BEAT
        k += 1


def search_low(m, t0, t1):
    """تكتكة تشويق خفيفة (ساعة) ونغمات عالية متسائلة."""
    t, k = t0, 0
    while t < t1:
        A.add(m, sfx_tick(), t, 0.5, 0.3 if k % 2 else -0.3)
        if k % 4 == 0:
            A.add(m, A.pluck([79, 81, 83, 86][(k // 4) % 4], 0.4), t, 0.3)
        t += BEAT
        k += 1
    A.add(m, pad([52, 59, 66], t1 - t0), t0, 0.12)


def fanfare(m, t):
    for k in range(14):
        A.add(m, snare(), t - 0.95 + k * 0.065, 0.12 + 0.025 * k)
    A.add(m, brass([G, G + 4, G + 7, G + 12], 0.45), t, 0.7)
    A.add(m, brass([G + 2, G + 5, G + 9, G + 14], 0.3), t + 0.48, 0.6)
    A.add(m, brass([G + 4, G + 7, G + 12, G + 16], 0.9), t + 0.8, 0.7)
    A.add(m, cymbal(1.6), t, 0.3)
    for j, nt in enumerate((G + 12, G + 16, G + 19, G + 24, G + 28, G + 31)):
        A.add(m, glock(nt, 0.5), t + j * 0.05, 0.25)


def party(m, t0, t1, soft=1.0):
    mel = [G + 12, G + 14, G + 16, G + 19, G + 16, G + 14, G + 12, G + 7,
           G + 9, G + 12, G + 14, G + 16, G + 14, G + 12, G + 14, G + 19]
    chords = [43, 40, 36, 38]
    t, k = t0, 0
    while t < t1:
        root = chords[(k // 4) % 4]
        A.add(m, A.kick(), t, 0.5 * soft)
        if k % 2 == 1:
            A.add(m, clap(), t, 0.4 * soft, 0.1)
        A.add(m, A.shaker(), t + BEAT / 2, 0.18, -0.3)
        A.add(m, A.bass(root, BEAT * 0.45), t, 0.45)
        A.add(m, A.bass(root + 12, BEAT * 0.4), t + BEAT / 2, 0.3)
        A.add(m, glock(mel[k % 16], 0.45), t, 0.35 * soft, -0.15)
        A.add(m, A.marimba(mel[(k + 2) % 16] - 12, 0.3), t + BEAT / 2, 0.25, 0.2)
        if k % 8 == 0:
            A.add(m, pad([root + 24, root + 28, root + 31], BEAT * 8), t, 0.12)
        t += BEAT
        k += 1


def outro(m, t0, t1):
    """ختام دافئ أبطأ (ماريمبا + جرس) يتلاشى."""
    mel = [G + 12, G + 16, G + 19, G + 16, G + 14, G + 12, G + 9, G + 7]
    b = BEAT * 1.25
    t, k = t0, 0
    while t < t1:
        root = [43, 36, 38, 43][(k // 4) % 4]
        A.add(m, A.marimba(mel[k % 8], 0.5), t, 0.4, -0.1)
        if k % 2 == 0:
            A.add(m, A.bass(root, b * 1.8), t, 0.35)
            A.add(m, A.kick(), t, 0.25)
        A.add(m, A.shaker(), t + b / 2, 0.14, 0.3)
        if k % 8 == 0:
            A.add(m, glock(mel[0] + 12, 1.0), t, 0.18, 0.3)
        t += b
        k += 1


def music(ev):
    m = np.zeros((2, int(DUR * SR)))
    sting(m, 0.0)
    sad_box(m, 2.0, 13.0)
    panic(m, 13.0, 20.0)
    idea_bell(m, 20.05)
    calm(m, 20.6, 26.4, ev.get("breath_in", []))
    magic(m, 26.4, 31.2)
    sneak(m, 31.2, 46.9, rests=((35.8, 37.0), (40.3, 41.9)))
    A.add(m, slide_whistle(0.8, False), 40.5, 0.4)                  # الزحلقة: «ووووي»
    A.add(m, glock(G + 24, 0.8), 41.8, 0.3)
    A.add(m, brass([G, G + 4, G + 7], 0.35), 49.2, 0.55)             # «تا-دا!»
    A.add(m, brass([G + 5, G + 9, G + 12], 0.6), 49.5, 0.55)
    A.add(m, wahwah(), 50.6, 0.42, 0.1)
    search_low(m, 53.0, 58.0)
    fanfare(m, 59.1)
    party(m, 60.4, 73.4)
    A.add(m, slide_whistle(0.6, True), 74.7, 0.25)
    sting(m, 76.8)
    sad_box(m, 77.6, 78.6, 0.35)
    idea_bell(m, 78.6)
    outro(m, 79.4, 95.0)
    n = m.shape[1]
    f0 = int(92.0 * SR)
    m[:, f0:] *= np.linspace(1, 0.0, n - f0) ** 1.5
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ev = json.load(open(a.events))
    buf = np.zeros((2, int(DUR * SR)))
    buf += music(ev) * 0.55
    cache = {}
    for kind, times in ev.items():
        for i, t in enumerate(times):
            if t >= DUR - 0.05:
                continue
            pan = float(rng.uniform(-0.25, 0.25))
            if kind in WAV:
                x, g = WAV[kind]
                A.add(buf, x, t, g, pan)
            if kind in SYN:
                fn, g = SYN[kind]
                if g <= 0:
                    continue
                key = (kind, i % 3)
                if key not in cache:
                    cache[key] = fn()
                A.add(buf, cache[key], t, g * (0.85 + 0.3 * rng.random()), pan)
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
