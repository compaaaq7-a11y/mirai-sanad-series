"""مسار «البئر الذي لا يعكس الوجوه»: تعليق الراوي (Edge TTS، استثناء بإذن المستخدم) + ألحان الأسماء (صفّارة مولّدة)
+ أجراس ومؤثرات CC0 + نغمة جريئة مع كل حركة، فوق موسيقى «لحن» تنخفض تحت الصوت، ثم الإتقان إلى −14 LUFS."""
import json, subprocess, sys, importlib.util, numpy as np

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/bir"
SR, DUR = 48000, 100.0
HERE = "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra"
RNG = np.random.default_rng(11)


def load(name, a=0.0, b=None, path=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", path or f"{HERE}/sfx/{name}.mp3"]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def pizz(f, dur=0.5):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t)*np.exp(-t/0.06)) * env(len(t), 0.002, 0.12)


def church_bell(f=196.0, dur=4.0):
    """جرس برج الساعة: نغمات جزئية غير متناسقة تخفت ببطء."""
    t = np.arange(int(dur * SR)) / SR
    parts = ((0.5, 1.0, 2.2), (1.0, 0.8, 1.6), (1.19, 0.5, 1.2), (1.5, 0.35, 1.0), (2.0, 0.4, 0.8), (2.74, 0.25, 0.5), (3.76, 0.15, 0.3))
    y = sum(a * np.sin(2*np.pi*f*r*t) * np.exp(-t/d) for r, a, d in parts)
    return y * np.minimum(1, t / 0.003)


def glassy(f=1760, dur=1.2):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.6*np.sin(2*np.pi*f*2.32*t)) * env(len(t), 0.001, 0.35)


def whistle(notes, shift=1.0, breath=0.05):
    """ألحان الأسماء: صفّارة أوكارينا."""
    out = []
    for f, d in notes:
        t = np.arange(int(d * SR)) / SR
        ff = f * shift * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15))
        ph = 2 * np.pi * np.cumsum(ff) / SR
        x = np.sin(ph) + 0.08 * np.sin(2 * ph) + breath * RNG.standard_normal(len(t))
        out.append(x * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06))
        out.append(np.zeros(int(0.04 * SR)))
    return np.concatenate(out)


def echo(x, dl=0.23, fb=0.45, n=5):
    y = np.zeros(len(x) + int(dl * SR * n))
    for i in range(n):
        o = int(dl * SR * i)
        y[o:o + len(x)] += x * fb ** i
    return y


def gliss(f0, f1, dur):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    e = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.12)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * e


def timp(dur=0.9, f0=55):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.4)


def stab(root=130.81, dur=0.6, chord=(1, 1.19, 1.5, 2)):
    t = np.arange(int(dur * SR)) / SR
    out = sum((2 * ((root * r * t) % 1.0) - 1) * 0.3 for r in chord)
    k = np.exp(-2 * np.pi * 1500 / SR)
    y = np.zeros_like(out)
    for i in range(1, len(out)):
        y[i] = (1 - k) * out[i] + k * y[i - 1]
    return y * env(len(t), 0.008, 0.25)


def woodblock(f=900):
    t = np.arange(int(0.15 * SR)) / SR
    return np.sin(2 * np.pi * f * t) * env(len(t), 0.001, 0.03)


def low_hum(dur, f=49):
    t = np.arange(int(dur * SR)) / SR
    e = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*1.5*t + np.sin(2*np.pi*0.7*t))) * e


def noise_rustle(dur=1.6):
    """حفيف ورق مبلول: ضجيج مُرشَّح متقطّع."""
    n = RNG.standard_normal(int(dur * SR))
    y = np.zeros_like(n)
    for i in range(1, len(n)):
        y[i] = 0.82 * y[i - 1] + 0.18 * n[i]
    t = np.arange(len(n)) / SR
    return y * (0.5 + 0.5 * np.sin(2*np.pi*7*t) ** 2) * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.3)


SC = [261.63, 293.66, 311.13, 349.23, 392.0, 415.3, 466.16, 523.25, 622.25, 698.46, 783.99, 1046.5]   # دو الصغير
RASS = ((659.26, .30), (523.25, .30), (880.0, .62))                       # لحن اسم رصّوص
NAMES = [((587.33, .28), (698.46, .28), (523.25, .55)), ((783.99, .26), (622.25, .26), (698.46, .6)),
         ((523.25, .3), (466.16, .3), (622.25, .55)), ((698.46, .26), (783.99, .26), (587.33, .6)),
         ((466.16, .3), (587.33, .3), (523.25, .6))]
FULL = RASS + ((783.99, .30), (659.26, .30), (587.33, .36), (523.25, .9))  # اسمه كاملاً
SFX = dict(step=load("fs770586", 1.1, 1.55), pop=load("fs741368", 0, 0.3), sparkle=load("fs880771", 0, 1.2), whoosh=load("fs60002"),
           creak=load("fs506665"), knock=load("fs383761", 0.68, 0.98), rumble=load("fs217657", 0, 12), wind=load("fs877972", 0, 30.0),
           crack=load("fs164472"), bubble=load("fs868713"), boing=load("fs277291", 0, 0.9))

track = np.zeros(int(DUR * SR) + SR * 4)


def add(x, t, g=1.0):
    i = int(t * SR)
    if i >= len(track):
        return
    track[i:i + len(x)] += x[:len(track) - i] * g


def bed(x, t0, t1, g, fade=1.5):
    n = int((t1 - t0) * SR)
    y = np.resize(x, n).astype(np.float64)
    tt = np.arange(n) / SR
    add(y * np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade), t0, g)


def steps(t, n, gap=0.34, g=0.3, f=None):
    for i in range(n):
        add(SFX["step"], t + i * gap, g)
        add(pizz(SC[(i * 2) % 7 + (f or 0)], 0.25), t + i * gap, 0.1)


bed(SFX["wind"], 0.0, 21.4, 0.10, 2.0); bed(SFX["wind"], 72.0, 100.0, 0.09, 2.0)
bed(low_hum(50.0, 41), 21.4, 72.0, 0.10, 2.0)                  # همهمة القاعة تحت الأرض
for t, e in json.load(open(f"{S}/events.json")):
    if e == "folk_steps":
        steps(t, 10, 0.38, 0.12, 4)
    elif e == "door_close":
        add(SFX["knock"], t, 0.5); add(SFX["creak"][:int(0.5 * SR)], t - 0.4, 0.2)
    elif e == "bell":
        add(church_bell(196.0, 4.0), t, 0.75); add(timp(1.0, 49), t, 0.4)
    elif e == "windows":
        for i in range(5):
            add(pizz(SC[9 - i], 0.35), t + i * 0.44, 0.25)
    elif e == "stain":
        add(SFX["bubble"], t, 0.35); add(stab(130.81, 0.9, (1, 1.19, 1.41)), t, 0.8); add(timp(1.3, 41), t, 0.7)
    elif e == "shock":
        add(gliss(330, 990, 0.35), t, 0.25); add(pizz(SC[10]), t + 0.05, 0.4)
    elif e == "walk":
        steps(t, 5, 0.32)
    elif e == "lean":
        add(gliss(523, 440, 0.5), t, 0.2)
    elif e == "water":
        add(glassy(1046, 2.5), t, 0.2); add(echo(pizz(SC[7], 0.8), 0.35, 0.5, 5), t + 0.4, 0.3)
    elif e == "twig_lean":
        add(gliss(440, 660, 0.9), t, 0.18); add(pizz(SC[11]), t + 1.0, 0.35)
    elif e == "ripple":
        add(SFX["bubble"][:int(0.8 * SR)], t, 0.35); add(echo(glassy(1568, 0.6), 0.25, 0.5, 4), t, 0.2)
    elif e == "hop":
        add(SFX["boing"], t, 0.3); add(gliss(300, 700, 0.35), t, 0.2)
    elif e == "dive":
        add(SFX["whoosh"], t, 0.5); add(gliss(900, 200, 0.7), t, 0.22)
    elif e == "hall":
        add(timp(1.8, 37), t, 0.7); add(echo(SFX["knock"], 0.3, 0.5, 5), t + 0.2, 0.3)
    elif e == "stairs":
        for i in range(14):
            add(echo(SFX["step"], 0.18, 0.35, 3), t + i * 0.42, 0.18)
    elif e == "faces":
        for i in range(6):
            add(pizz(SC[i], 0.5), t + i * 0.5, 0.18)
    elif e == "rustle":
        add(noise_rustle(2.2), t, 0.55); add(stab(123.47, 0.6, (1, 1.19, 1.41)), t + 0.1, 0.6)
    elif e == "rise":
        add(gliss(110, 165, 2.2), t, 0.25); add(SFX["creak"], t, 0.35)
    elif e == "eyes":
        add(stab(130.81, 0.8), t, 0.8); add(timp(1.2, 44), t, 0.6)
    elif e == "eyes2":
        add(stab(130.81, 0.8), t, 0.8); add(pizz(SC[11]), t, 0.35)
    elif e == "flick":
        for i in range(5):
            add(woodblock(1300 + 200 * (i % 2)), t + i * 0.45, 0.3)
    elif e in ("point", "point2"):
        add(gliss(330, 495 if e == "point" else 392, 0.4), t, 0.25); add(noise_rustle(0.6), t, 0.3)
    elif e == "hide":
        steps(t, 4, 0.22, 0.35)
    elif e == "folk_down":
        for i in range(16):
            add(echo(SFX["step"], 0.18, 0.35, 3), t + i * 0.36, 0.14)
    elif e == "elder_down":
        for i in range(8):
            add(SFX["knock"][:int(0.15 * SR)], t + i * 0.62, 0.25)              # العصا على الدرج
    elif e == "erase":
        for i in range(8):
            add(noise_rustle(0.25), t + i * 0.27, 0.35)
    elif e == "absorb":
        add(SFX["bubble"], t, 0.4); add(gliss(392, 196, 1.2), t, 0.2); add(timp(1.2, 41), t, 0.5)
    elif e == "folk_up":
        for i in range(12):
            add(echo(SFX["step"], 0.18, 0.35, 3), t + i * 0.36, 0.1)
    elif e == "feather":
        add(SFX["sparkle"], t, 0.3); add(pizz(SC[7], 0.6), t + 0.2, 0.3)
    elif e == "own_feather":
        add(pizz(SC[7], 0.6), t, 0.3)
    elif e == "feather_hit":
        add(stab(130.81, 1.0, (1, 1.19, 1.5)), t, 0.8); add(timp(1.5, 37), t, 0.8)
    elif e == "raise":
        add(gliss(262, 523, 0.4), t, 0.25)
    elif e == "hold":
        add(woodblock(700), t, 0.6)
    elif e == "point_up":
        add(pizz(SC[3]), t, 0.35); add(pizz(SC[5]), t + 0.25, 0.35)
    elif e == "point_faces":
        add(pizz(SC[7]), t, 0.4)
    elif e == "draw_door":
        for i in range(8):
            add(gliss(500 + 40 * i, 700 + 40 * i, 0.3), t + i * 0.37, 0.12)
    elif e == "door_glow":
        add(SFX["sparkle"], t, 0.5); add(church_bell(523.25, 2.5), t, 0.15)
    elif e == "flash":
        add(gliss(400, 1600, 0.6), t, 0.25); add(SFX["whoosh"], t + 0.2, 0.5)
    elif e == "square":
        add(church_bell(196.0, 3.0), t + 0.2, 0.6); add(church_bell(196.0, 3.0), t + 1.4, 0.55)
    elif e == "emerge":
        add(noise_rustle(1.6), t, 0.4)
    elif e == "bell_stop":
        add(stab(130.81, 0.4), t, 0.5); add(church_bell(196.0, 0.4) * np.linspace(1, 0, int(0.4 * SR)), t, 0.3)
    elif e == "name_tunes":
        for i, nm in enumerate(NAMES):
            add(echo(whistle(nm), 0.28, 0.4, 4), t + i * 1.4, 0.55)
    elif e == "remember":
        for i in range(5):
            add(pizz(SC[7 + i % 4], 0.6), t + i * 1.35, 0.25); add(SFX["sparkle"][:int(0.6 * SR)], t + i * 1.35, 0.15)
    elif e == "book_drop":
        add(SFX["knock"], t + 0.5, 0.6); add(timp(0.8, 55), t + 0.5, 0.5)
    elif e == "fade_creature":
        add(gliss(392, 196, 1.4), t, 0.15)
    elif e == "dawn":
        add(church_bell(523.25, 3.0), t, 0.12)
    elif e == "walk2":
        steps(t, 7, 0.34, 0.2)
    elif e == "look":
        add(pizz(SC[4]), t + 0.6, 0.3)
    elif e == "ink_hand":
        add(SFX["bubble"][:int(0.8 * SR)], t + 0.4, 0.3); add(gliss(392, 349, 1.0), t + 0.8, 0.15)
    elif e == "night2":
        add(timp(1.2, 37), t, 0.4)
    elif e == "full_name":
        add(echo(whistle(FULL, breath=0.08), 0.42, 0.55, 6), t, 0.6)
    elif e == "wake":
        add(stab(130.81, 0.9), t + 0.4, 0.8); add(timp(1.4, 37), t + 0.4, 0.8)
    elif e == "black":
        add(church_bell(196.0, 4.0), t + 0.3, 0.35)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85

# التعليق: ملفات n1..n11 عند أزمنتها، وخفض الموسيقى والمؤثرات تحته
narr = json.load(open(f"{S}/narr.json"))
vo = np.zeros(int(DUR * SR) + SR * 8)
duck = np.ones(int(DUR * SR))
for i, t in enumerate(narr):
    x = load(None, path=f"{S}/vo/n{i + 1}.wav") * 0.9
    a = int(t * SR)
    vo[a:a + len(x)] += x
    b = a + len(x)
    tt = np.arange(len(duck)) / SR
    r = 0.35
    g = np.clip(np.minimum((tt - (t - r)) / r, ((b / SR + r) - tt) / r), 0, 1)   # 1 أثناء الكلام
    duck = np.minimum(duck, 1 - 0.58 * g)
vo = vo[:int(DUR * SR)]
if vo.max() > 0:
    print("vo peak", np.abs(vo).max())
(track * (0.55 + 0.45 * duck)).astype(np.float32).tofile(f"{S}/sfx.f32")
vo.astype(np.float32).tofile(f"{S}/vo.f32")
duck.astype(np.float32).tofile(f"{S}/duck.f32")

m = load(None, path=f"{S}/music/bir.wav")[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
(m * 0.62 * duck).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/vo.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.8[s];[1:a]highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,volume=1.5[v];"
                "[2:a]volume=1.0[m];[m][s][v]amix=inputs=3:normalize=0:duration=longest,aformat=channel_layouts=stereo,atrim=0:100,"
                "afade=t=out:st=99.4:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11[o]", "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
