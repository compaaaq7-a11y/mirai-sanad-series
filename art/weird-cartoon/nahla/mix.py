"""مسار «النحلة شَهدة»: بلا كلام — طنين نحل (مولّد)، عصافير، ريح، تمزّق، مطر، صراصير، بومة، فوق موسيقى «لحن».
الإتقان بمرورين (قياس ثم تطبيق) إلى −14 LUFS و TP ≤ −1 حسب مهارة haidrrrry."""
import subprocess, json, re, numpy as np

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nahla"
WC = "/home/user/mirai-sanad-series/art/weird-cartoon"
SR, DUR = 48000, 125.0


def load(path, a=0.0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{WC}/{path}.mp3"]
    x = np.frombuffer(subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


birds = load("naqnaq/sfx/fs745273", 5, 40)
crickets = load("nafas/sfx/fs402734", 2, 38)
owl = load("nafas/sfx/fs528623", 5.4, 7.3)
wind = load("nafas/sfx/fs877972", 0, 30.0)
rain = load("naqnaq/sfx/fs200272", 2, 50)
crack = load("nafas/sfx/fs164472")
knock = load("nafas/sfx/fs383761", 0.68, 0.98)
squish = load("nafas/sfx/fs485484", 7.0, 7.7)
whoosh = load("nafas/sfx/fs60002")
pop = load("nafas/sfx/fs741368", 0, 0.3)
boing = load("nafas/sfx/fs277291", 0, 0.9)
sparkle = load("nafas/sfx/fs880771", 0, 1.2)
plop = load("naqnaq/sfx/fs506545")

track = np.zeros(int(DUR * SR) + SR * 4)


def add(x, t, g=1.0):
    i = int(max(0, t) * SR)
    if i >= len(track):
        return
    track[i:i + len(x)] += x[:len(track) - i] * g


def bed(x, t0, t1, g, fade=1.0, off=0.0):
    n = int((t1 - t0) * SR)
    y = np.resize(np.roll(x, -int(off * SR)), n).astype(np.float64)
    tt = np.arange(n) / SR
    add(y * np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade), t0, g)


def glide(f1, f2, dur, harm=4):
    t = np.arange(int(dur * SR)) / SR
    f = f1 * (f2 / f1) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph) / k for k in range(1, harm + 1))
    return y * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.05)


def buzz(dur, f0=230.0, wob=1.0):
    """طنين نحلة دافئ: منشار ناعم مع ارتعاش بطيء."""
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.03 * wob * np.sin(2 * np.pi * 5 * t) + 0.012 * np.sin(2 * np.pi * 17 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 8))
    return y * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.3) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.9 * t))


def stutter(dur):
    """طنين متقطّع لجناح مصاب."""
    y = buzz(dur, 200, 2.0)
    t = np.arange(len(y)) / SR
    return y * (np.sin(2 * np.pi * 6 * t) > -0.2)


# ── الأجواء ──
bed(birds, 0, 31, 0.26, fade=1.2)
bed(wind, 30.6, 34.8, 0.45, fade=0.5)
bed(birds, 34.6, 46, 0.06, off=10)
bed(birds, 46, 56, 0.08, off=20, fade=2.5)
bed(crickets, 55, 64.2, 0.22, fade=2)
bed(rain, 64, 78.5, 0.30, fade=1.5)
bed(crickets, 78, 90, 0.08, off=6, fade=2)
bed(birds, 88, 125, 0.22, off=3, fade=2)
# ── طنين الطيران ──
for a, b, g in ((1.5, 11.8, 0.05), (12.0, 29.8, 0.06), (30.0, 32.9, 0.07), (96.8, 110, 0.06), (111.0, 124.5, 0.08)):
    add(buzz(b - a), a, g)
add(buzz(10, 320), 114.4, 0.03)   # سرب الخلية

ev = json.load(open(f"{S}/events.json"))
for t, k in ev:
    if k in ("whoosh", "zoom", "liftoff"):
        add(whoosh, t, 0.3)
    elif k == "pop":
        add(pop, t, 0.4)
    elif k == "giggle":
        for j in range(4):
            add(glide(900, 1200, 0.09, 2), t + j * 0.13, 0.04)
    elif k == "collect":
        add(sparkle, t, 0.16); add(pop, t + 0.4, 0.2)
    elif k == "whee":
        add(glide(500, 1100, 0.7, 2), t, 0.05)
    elif k == "rip":
        add(crack, t, 0.5); add(glide(700, 180, 0.6, 3), t + 0.05, 0.06)
    elif k == "thud":
        add(knock, t, 0.6)
    elif k == "flap_try":
        add(stutter(1.2), t, 0.08)
    elif k == "flap_ok":
        add(buzz(2.0), t, 0.08); add(sparkle, t + 0.6, 0.15)
    elif k == "sob":
        for j in range(3):
            add(glide(420, 330, 0.35, 2), t + j * 0.55, 0.035)
    elif k == "worry":
        add(glide(300, 260, 1.4, 2), t, 0.03)
    elif k == "night":
        add(owl, t + 0.8, 0.25)
    elif k == "firefly":
        add(sparkle, t, 0.08)
    elif k == "slime":
        for j in range(4):
            add(squish, t + j * 0.8, 0.18)
    elif k == "wrap":
        add(plop, t, 0.25); add(squish, t + 0.5, 0.15)
    elif k == "days":
        add(whoosh, t, 0.15)
    elif k == "unwrap":
        add(plop, t, 0.25)
    elif k == "shine":
        add(sparkle, t, 0.3)
    elif k == "thanks":
        add(boing[:int(0.35 * SR)], t, 0.1)
    elif k == "gasp":
        add(glide(500, 900, 0.25, 2), t, 0.06)
    elif k == "hug":
        add(pop, t, 0.3); add(sparkle, t + 0.2, 0.2)
    elif k == "crowd":
        for j in range(8):
            add(pop, t + j * 0.18, 0.12)
    elif k == "dance":
        for j in range(8):
            add(boing[:int(0.3 * SR)], t + j * 0.45, 0.08)
    elif k == "honey":
        add(plop, t + 0.4, 0.35)
    elif k == "end":
        add(sparkle, t, 0.2)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85
cmd = ["ffmpeg", "-v", "error", "-i", f"{S}/music/nahla.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
m = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
track.astype(np.float32).tofile(f"{S}/sfx.f32")
(m * 0.7).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
pre = (f"[0:a]volume=0.8[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
       f"aformat=channel_layouts=stereo,atrim=0:{DUR:.2f},afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5:.2f}:d=1.5")
base = ["ffmpeg", "-v", "info", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"]
# المرور الأول: قياس
r = subprocess.run(base + ["-filter_complex", pre + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"],
                   capture_output=True, text=True)
mm = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
# المرور الثاني: تطبيق بالقيم المقاسة
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
      f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true")
subprocess.run(base + ["-filter_complex", pre + "," + ln + "[o]", "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True,
               capture_output=True)
print("ok", mm["input_i"])
