"""صوت حلقة «البطة الصغيرة سقطت في المصرف»: موسيقى أصلية مُركَّبة رقمياً + مؤثرات مرتبطة بالحركة.

لا تعليق صوتي ولا أصوات بشرية. كل الأصوات تُولَّد هنا بالرياضيات (لا عينات خارجية، لا حقوق).

    python blender/ep09_audio.py --events build/ep09/events.json --out build/ep09/audio.wav
"""
import argparse
import json
import wave

import numpy as np

SR = 48000
DUR = 35.0
BPM = 112
BEAT = 60 / BPM
rng = np.random.default_rng(9)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= buf.shape[1] or i + len(sig) <= 0:
        return
    sig = sig[: buf.shape[1] - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[0, i:i + len(sig)] += sig * gain * l
    buf[1, i:i + len(sig)] += sig * gain * r


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


# ------------------------------------------------------------ آلات
def marimba(note, d=0.5):
    t = t_axis(d); f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.05)
    return s * env(len(t), 0.002, 0.28)


def pluck(note, d=0.4):            # بيتزيكاتو خفيف (كارپلس-سترونغ)
    f = hz(note); n = int(d * SR); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * env(n, 0.001, 0.35)


def bass(note, d):
    t = t_axis(d); f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return s * env(len(t), 0.01, d * 0.8)


def bell(note, d=1.2):
    t = t_axis(d); f = hz(note)
    s = np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t / 0.3))
    return s * env(len(t), 0.002, 0.5)


def kick():
    t = t_axis(0.25); f = 120 * np.exp(-t / 0.04) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, 0.09)


def shaker():
    n = int(0.08 * SR); x = rng.normal(0, 1, n); x = np.diff(np.concatenate([[0], x]))
    return x * env(n, 0.01, 0.025) * 0.5


# ------------------------------------------------------------ مؤثرات
def noise(d):
    return rng.normal(0, 1, int(d * SR))


def lowpass(x, a):
    y = np.zeros_like(x); acc = 0.0
    av = np.broadcast_to(np.asarray(a, dtype=float), x.shape)
    for i, v in enumerate(x):
        acc += av[i] * (v - acc); y[i] = acc
    return y


def sfx_step():
    return lowpass(noise(0.07), 0.25) * env(int(0.07 * SR), 0.002, 0.02) * 2.2


def resonator(x, f, bw):
    """مرشّح رنيني (formant) من الدرجة الثانية."""
    r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * f / SR
    a1, a2 = -2 * r * np.cos(th), r * r; g = (1 - r * r) * 0.5
    y = np.zeros_like(x); y1 = y2 = 0.0
    for i, v in enumerate(x):
        y0 = g * v - a1 * y1 - a2 * y2; y[i] = y0; y2, y1 = y1, y0
    return y


def one_quack(d, f0a, f0b, loud):
    """«واك» واحدة لبطة بالغة: نبضات حنجرة خشنة + رنين أنفي، كما في نداء بطة البركة."""
    n = int(d * SR); t = np.arange(n) / SR; u = t / d
    f0 = f0a + (f0b - f0a) * u + 25 * np.sin(np.pi * u)              # ارتفاع ثم هبوط خفيف
    f0 = f0 * (1 + 0.035 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1)))  # ارتعاش
    ph = np.cumsum(f0) / SR
    frac = ph % 1.0
    pulse = np.exp(-frac * 9.0) * (1 + 0.6 * ((np.floor(ph) % 2) == 0))   # نبضات حادّة مع ازدواج دوري (خشونة)
    src = np.diff(np.concatenate([[0], pulse])) + 0.015 * rng.standard_normal(n)
    y = (resonator(src, 1050, 220) * 1.0 + resonator(src, 1750, 260) * 0.9 +
         resonator(src, 2650, 320) * 0.55 + resonator(src, 3700, 420) * 0.3 + resonator(src, 520, 160) * 0.35)
    att = np.minimum(1, t / 0.012)
    rel = np.clip((d - t) / 0.06, 0, 1) ** 1.5
    e = att * rel * (0.75 + 0.25 * np.sin(np.pi * np.clip(u * 1.3, 0, 1)))
    y = np.tanh(y / (np.max(np.abs(y)) + 1e-9) * 2.2) * e * loud
    y = lowpass(lowpass(y, 0.42), 0.42)          # لا طاقة فوق ~6 كيلوهرتز كما في الصوت الحقيقي
    return y / (np.max(np.abs(y)) + 1e-9) * loud


def sfx_quack():
    """نداء متناقص: واك! واك واك واك (مثل البطة الأم الحقيقية)."""
    k = int(rng.integers(2, 5)); out = np.zeros(int(1.4 * SR)); pos = 0.0
    for i in range(k):
        d = float(rng.uniform(0.17, 0.23)) * (1 - 0.08 * i)
        q = one_quack(d, 300 - 12 * i + rng.uniform(-10, 10), 235 - 10 * i, 1.0 - 0.17 * i)
        j = int(pos * SR); out[j:j + len(q)] += q[: len(out) - j]
        pos += d + float(rng.uniform(0.06, 0.1))
    return out[: int((pos + 0.1) * SR)]


def sfx_peep():
    t = t_axis(0.12); f = 2600 + 900 * np.sin(np.pi * t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12) * 0.5


def sfx_plop():
    t = t_axis(0.3); f = 300 + 900 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, 0.07)


def sfx_splash():
    n = noise(0.6); return lowpass(n, 0.35) * env(len(n), 0.005, 0.18) * 1.2


def sfx_clank():
    t = t_axis(0.5); s = sum(np.sin(2 * np.pi * f * t) / (k + 1) for k, f in enumerate((612, 1377, 2290, 3170)))
    return s * env(len(t), 0.001, 0.12) * 0.7


def sfx_thud():
    t = t_axis(0.35); f = 90 * np.exp(-t / 0.08) + 40
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * lowpass(noise(0.35), 0.1)) * env(len(t), 0.001, 0.1) * 1.4


def sfx_sparkle():
    out = np.zeros(int(0.9 * SR))
    for k, nt in enumerate((88, 91, 95, 100, 103)):
        b = bell(nt, 0.6) * 0.35; i = int(k * 0.07 * SR); out[i:i + len(b)] += b[: len(out) - i]
    return out


def sfx_clap():
    n = noise(0.12); return (n - lowpass(n, 0.3)) * env(len(n), 0.001, 0.03) * 1.3


def sfx_whoosh():
    n = noise(0.6); t = t_axis(0.6)
    return lowpass(n, 0.05 + 0.25 * np.sin(np.pi * t / 0.6)) * np.sin(np.pi * t / 0.6) * 1.1


SFX = {"steps": (sfx_step, 0.35), "quack": (sfx_quack, 0.75), "peep": (sfx_peep, 0.35), "plop": (sfx_plop, 0.8),
       "splash": (sfx_splash, 0.6), "clank": (sfx_clank, 0.5), "thud": (sfx_thud, 0.8), "sparkle": (sfx_sparkle, 0.6),
       "clap": (sfx_clap, 0.7), "whoosh": (sfx_whoosh, 0.6)}


# ------------------------------------------------------------ موسيقى أصلية
# مقاطع القصة: (بداية، نهاية، طابع)
SECTIONS = [(0.0, 2.0, "hook"), (2.0, 11.5, "worry"), (11.5, 17.5, "struggle"), (17.5, 23.5, "idea"),
            (23.5, 29.0, "rescue"), (29.0, 35.0, "joy")]
CHORDS = {  # جذور (MIDI) لكل مقياس من 4 نبضات
    "hook": [57], "worry": [57, 53, 55, 52], "struggle": [50, 52, 50, 52], "idea": [48, 55, 57, 53],
    "rescue": [53, 55, 52, 57], "joy": [48, 53, 55, 48]}
SCALE = {"hook": [69, 72, 76], "worry": [69, 71, 72, 76, 74], "struggle": [62, 64, 65, 67], "idea": [72, 76, 79, 84],
         "rescue": [77, 76, 74, 72, 74], "joy": [72, 74, 76, 79, 81, 79, 76, 74]}


def music(buf):
    m = np.zeros_like(buf)
    beat_i = 0
    t = 0.0
    while t < DUR:
        sec = next(s for s in SECTIONS if s[0] <= t < s[1])
        mood = sec[2]
        bar = int(t / (4 * BEAT))
        root = CHORDS[mood][bar % len(CHORDS[mood])]
        if beat_i % 4 == 0:
            add(m, bass(root - 12, 4 * BEAT * 0.95), t, 0.55)
        if mood in ("joy", "idea", "rescue") or (mood == "worry" and beat_i % 2 == 0):
            add(m, kick(), t, 0.5)
        add(m, shaker(), t + BEAT / 2, 0.25, 0.3)
        sc = SCALE[mood]
        if mood == "worry":
            add(m, pluck(sc[beat_i % len(sc)] - 12), t, 0.5, -0.2)
            add(m, pluck(sc[(beat_i + 2) % len(sc)] - 12), t + BEAT / 2, 0.35, 0.2)
        elif mood == "struggle":
            add(m, pluck(sc[(beat_i * 3) % len(sc)] - 12), t, 0.55, -0.1)
            add(m, pluck(sc[(beat_i * 3 + 1) % len(sc)] - 12), t + BEAT / 2, 0.45, 0.1)
        elif mood == "hook":
            add(m, marimba(sc[beat_i % len(sc)] + 0), t, 0.5)
        else:
            add(m, marimba(sc[beat_i % len(sc)]), t, 0.42, -0.15)
            add(m, marimba(sc[(beat_i + 2) % len(sc)] - 12), t + BEAT / 2, 0.3, 0.15)
            if mood == "joy" and beat_i % 4 == 0:
                add(m, bell(sc[0] + 12, 1.0), t, 0.18, 0.3)
        t += BEAT
        beat_i += 1
    # نهاية تعود إلى البداية (حلقة): ذيل ناعم في آخر نصف ثانية
    n = m.shape[1]; fade = int(0.4 * SR)
    m[:, n - fade:] *= np.linspace(1, 0.35, fade)
    m[:, :int(0.05 * SR)] *= np.linspace(0.35, 1, int(0.05 * SR))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ev = json.load(open(a.events))
    buf = np.zeros((2, int(DUR * SR)))
    buf += music(buf) * 0.6
    cache = {}
    for kind, times in ev.items():
        if kind not in SFX:
            continue
        fn, g = SFX[kind]
        for i, t in enumerate(times):
            key = (kind, i % 3)
            if key not in cache:
                cache[key] = fn()
            add(buf, cache[key], t, g * (0.85 + 0.3 * rng.random()), float(rng.uniform(-0.3, 0.3)))
    peak = np.max(np.abs(buf)) or 1
    buf = np.tanh(buf / peak * 1.4) * 0.89
    pcm = (buf.T * 32767).astype("<i2")
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("wrote", a.out)


if __name__ == "__main__":
    main()
