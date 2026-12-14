"""مسار المؤثرات + نغمة جريئة مع كل حركة (مولّدة برمجياً) فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import json, subprocess, sys, numpy as np
SR = 48000
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/icecats"
HERE = "/home/user/mirai-sanad-series/art/weird-cartoon/icecream-cats"
DUR = 60.0


def load(name, a=0.0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{HERE}/sfx/{name}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def xylo(f, dur=0.6):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/0.05) + 0.15*np.sin(2*np.pi*f*9.5*t)*np.exp(-t/0.02)) * env(len(t), 0.002, 0.22)


def bell(f, dur=2.0):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/0.4) + 0.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/0.15)) * env(len(t), 0.002, 0.8)


def whistle(f0, f1, dur):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur) * (1 + 0.012 * np.sin(2*np.pi*6*t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05)
    return (np.sin(ph) + 0.08 * np.sin(2 * ph)) * e


def stab(root=233.08, dur=0.35):
    """ضربة نحاسية جريئة: وتر Bb الكبير بموجة منشارية مرشّحة."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for r in (1, 1.26, 1.5, 2):
        f = root * r
        ph = (f * t) % 1.0
        out += (2 * ph - 1) * 0.3
    k = np.exp(-2 * np.pi * 1800 / SR)                    # تمرير منخفض بسيط
    y = np.zeros_like(out)
    for i in range(1, len(out)):
        y[i] = (1 - k) * out[i] + k * y[i - 1]
    return y * env(len(t), 0.008, 0.16)


def timp(dur=0.8):
    t = np.arange(int(dur * SR)) / SR
    f = 70 * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.35)


def woodblock():
    t = np.arange(int(0.15 * SR)) / SR
    return np.sin(2 * np.pi * 900 * t) * env(len(t), 0.001, 0.03)


SC = [233.08, 261.63, 293.66, 349.23, 392.0, 466.16, 523.25, 587.33, 698.46, 783.99]   # Bb خماسي
SFX = dict(pop=load("fs741368", 0, 0.3), boing=load("fs277291", 0, 0.9), plop=load("fs506545"), whoosh=load("fs60002"),
           sparkle=load("fs880771", 0, 1.2), crunch=load("fs528962"), slurp=load("fs485379", 1.55, 2.95), clang=load("fs145190", 0, 0.6),
           bub=load("fs868713"), cough=load("fs566048", 3.8, 4.45), gulp=load("fs449868"), rumble=load("fs454448", 2, 3.6))

track = np.zeros(int(DUR * SR) + SR * 3)
counters = {"pop": 0, "stack": 0}


def add(x, t, g=1.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    track[i:i + len(x)] += x[:len(track) - i] * g


ev = json.load(open(f"{S}/events.json"))
for t, k in ev:
    if k == "pop":
        n = counters["pop"]; counters["pop"] += 1
        add(SFX["pop"], t, 0.5); add(xylo(SC[n % 10] * 2), t, 0.35)
    elif k == "fling":
        add(whistle(700, 1500, 0.22), t - 0.05, 0.16)
    elif k == "plop":
        add(SFX["plop"], t, 0.5)
    elif k == "sprinkle":
        add(SFX["sparkle"][:int(0.6 * SR)], t, 0.18)
        for j, f in enumerate((SC[5], SC[7], SC[9])):
            add(xylo(f * 2, 0.4), t + j * 0.06, 0.18)
    elif k == "bonk":
        add(woodblock(), t, 0.5); add(stab(), t, 0.35)
    elif k == "stack":
        n = counters["stack"]; counters["stack"] += 1
        add(xylo(SC[n % 10], 0.5), t, 0.3); add(SFX["plop"], t, 0.4)
    elif k == "stretch":
        add(whistle(400, 1400, 0.9), t, 0.2); add(stab(233.08 * 1.5), t + 0.9, 0.3)
    elif k == "snap":
        add(SFX["boing"], t, 0.55); add(whistle(1400, 300, 0.4), t, 0.15)
    elif k == "ting":
        add(bell(1046.5), t, 0.5); add(stab(), t, 0.35)
    elif k == "hop":
        add(SFX["boing"][:int(0.35 * SR)], t, 0.3)
    elif k == "bubble":
        add(SFX["bub"], t, 0.5)
    elif k == "cough":
        add(SFX["cough"], t, 0.55); add(SFX["cough"], t + 0.8, 0.45)
    elif k == "bong":
        add(SFX["clang"], t, 0.55); add(timp(), t, 0.5); add(stab(233.08 * 0.75), t, 0.3)
    elif k == "burp":
        add(SFX["gulp"], t, 0.5)
    elif k == "crunch":
        add(SFX["crunch"], t, 0.95)
    elif k == "gulp":
        add(SFX["gulp"], t, 0.6); add(timp(), t, 0.5); add(stab(), t + 0.05, 0.4)
    elif k == "slurp":
        add(SFX["slurp"], t, 0.6)
    elif k == "plunk":
        add(SFX["plop"], t, 0.6); add(timp(), t, 0.6)
    elif k == "rumble":
        add(SFX["rumble"], t, 0.45)
    elif k == "moonroll":
        add(whistle(260, 520, 2.4), t, 0.07); add(SFX["whoosh"], t + 0.3, 0.4)
    elif k == "moonstop":
        add(timp(), t, 0.7); add(stab(233.08 * 0.75), t, 0.4); add(SFX["boing"], t + 0.05, 0.3)
    elif k == "rise":
        add(whistle(300, 1800, 3.0), t, 0.09)

track = track[:int(DUR * SR)]
track /= max(1.0, np.abs(track).max() / 0.9)
stereo = np.stack([track, track], 1).astype(np.float32)
stereo.tofile(f"{S}/sfx.f32")
music = sys.argv[1]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", music, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{S}/sfx.f32",
                "-filter_complex", "[0]volume=0.75[m];[1]volume=1.0[s];[m][s]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                "-t", str(DUR), f"{S}/mix.wav"], check=True)
print("ok")
