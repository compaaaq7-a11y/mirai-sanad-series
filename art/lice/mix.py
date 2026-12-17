"""مسار «وليمة القمل»: صامت (بلا كلام) — موسيقى «لحن» احتفالية + مؤثرات كرتونية (طقطقة، نطّات، صفارة انزلاق، تحطّم، زلزال، مشط).
الإتقان بمرورين إلى −14 LUFS."""
import subprocess, json, re, numpy as np

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/lice"
WC = "/home/user/mirai-sanad-series/art/weird-cartoon"
SR, DUR = 48000, 95.0


def load(path, a=0.0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{WC}/{path}.mp3"]
    x = np.frombuffer(subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


boing = load("nafas/sfx/fs277291", 0, 0.9)
pop = load("nafas/sfx/fs741368", 0, 0.3)
whoosh = load("nafas/sfx/fs60002")
sparkle = load("nafas/sfx/fs880771", 0, 1.2)
plop = load("naqnaq/sfx/fs506545")
squish = load("nafas/sfx/fs485484", 7.0, 7.7)
knock = load("nafas/sfx/fs383761", 0.68, 0.98)
crack = load("nafas/sfx/fs164472")
steps = load("hatif/sfx/fs813622")
clock = load("hatif/sfx/fs42139")

track = np.zeros(int(DUR * SR) + SR * 4)
rnd = np.random.default_rng(7)


def add(x, t, g=1.0):
    i = int(max(0, t) * SR)
    if i >= len(track):
        return
    track[i:i + len(x)] += x[:len(track) - i] * g


def env(n, a=0.005, r=0.05):
    t = np.arange(n) / SR
    d = n / SR
    return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, d - t) / r)


def glide(f1, f2, dur, harm=3, curve=1.0):
    t = np.arange(int(dur * SR)) / SR
    u = (t / dur) ** curve
    f = f1 * (f2 / f1) ** u
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(np.sin(k * ph) / k for k in range(1, harm + 1)) * env(len(t))


def brass(f, dur):
    """نغمة بوق مولّدة: منشار مع ارتعاش."""
    t = np.arange(int(dur * SR)) / SR
    ff = f * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    y = sum(np.sin(k * ph) * (0.8 ** k) for k in range(1, 10))
    return y * env(len(t), 0.03, 0.08) * (0.7 + 0.3 * np.minimum(1, t / 0.15))


def fanfare(t0, g=0.12):
    for i, (f, d) in enumerate([(392, 0.18), (392, 0.18), (523, 0.18), (659, 0.5)]):
        add(brass(f, d), t0 + i * 0.2, g)


def thump(f0=70.0, dur=0.35, noise=0.4):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 1.5 * np.exp(-t * 30))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return y + rnd.standard_normal(len(t)) * np.exp(-t * 60) * noise


def rumble(dur):
    n = int(dur * SR)
    x = np.cumsum(rnd.standard_normal(n)); x -= np.convolve(x, np.ones(2000) / 2000, "same")
    return x / (np.abs(x).max() + 1e-9) * env(n, 0.2, 0.6)


def giggle(t0, base=900, n=5, g=0.05):
    for j in range(n):
        add(glide(base, base * 1.25, 0.08, 2), t0 + j * 0.12, g)


def hiccup(t0, g=0.08):
    add(glide(500, 1100, 0.1, 2, 0.5), t0, g)


# ── الأجواء: همهمة الغرفة ثم حماس الحفلة ──
ev = json.load(open(f"{S}/events.json"))
for t, k in ev:
    if k == "room":
        add(clock[:int(6 * SR)], t, 0.10)
    elif k == "zoom":
        add(glide(200, 900, 1.8, 3, 2.0), t, 0.05); add(whoosh, t + 1.2, 0.25)
    elif k == "swoosh":
        add(whoosh, t, 0.35)
    elif k == "snore":
        for j in range(3):
            add(glide(110, 90, 0.7, 5), t + j * 1.1, 0.05)
    elif k == "horn":
        fanfare(t, 0.13)
    elif k == "pop":
        add(pop, t, 0.4); add(boing[:int(0.3 * SR)], t + 0.05, 0.1)
    elif k in ("shout", "shout2"):
        add(brass(330, 0.35), t, 0.08); add(brass(440, 0.45), t + 0.35, 0.08)
    elif k == "banner":
        add(whoosh, t, 0.25); add(knock, t + 0.75, 0.3); add(sparkle, t + 0.8, 0.2)
    elif k == "cheer":
        giggle(t, 800, 6, 0.05); giggle(t + 0.07, 1100, 6, 0.04)
        for j in range(10):
            add(pop, t + j * 0.13, 0.12)
    elif k == "kitchen":
        for j in range(8):
            add(squish[:int(0.25 * SR)], t + 0.4 + j * 0.42, 0.12)
    elif k == "flip":
        add(glide(400, 1200, 0.5, 2), t, 0.06)
    elif k == "plop":
        add(plop, t, 0.35)
    elif k == "sparkle":
        add(sparkle, t, 0.15)
    elif k == "ta_da":
        fanfare(t, 0.10); add(sparkle, t + 0.6, 0.2)
    elif k == "pour":
        for j in range(5):
            add(plop, t + j * 0.25, 0.12)
    elif k == "gulp":
        for j in range(3):
            add(glide(300, 180, 0.15, 3), t + j * 0.2, 0.08)
    elif k == "hats":
        for j in range(5):
            add(pop, t + j * 0.1, 0.3)
    elif k == "hiccup":
        hiccup(t); hiccup(t + 0.45, 0.06)
    elif k in ("band", "band2"):
        add(sparkle, t, 0.1)
    elif k == "spin":
        add(glide(300, 900, 0.9, 2, 0.5), t, 0.06); add(whoosh, t, 0.2)
    elif k == "boing":
        add(boing, t, 0.3)
    elif k == "crash":
        add(thump(55, 0.6, 0.6), t, 0.6); add(crack, t + 0.02, 0.35)
        for j in range(8):
            add(knock[:int(0.12 * SR)], t + 0.1 + j * 0.09 + rnd.uniform(0, 0.05), 0.15)
    elif k == "laugh":
        giggle(t, 850, 8, 0.06); giggle(t + 0.2, 650, 7, 0.05)
    elif k == "strut":
        for j in range(8):
            add(steps[int(0.2 * SR):int(0.4 * SR)], t + j * 0.37, 0.25)
    elif k == "slip":
        add(glide(1400, 300, 0.7, 2), t, 0.08)
    elif k == "splat":
        add(squish, t, 0.4); add(plop, t + 0.05, 0.3)
    elif k == "quake":
        add(rumble(5.0), t, 0.5); add(thump(40, 1.5, 0.3), t, 0.5)
    elif k == "scream":
        for j in range(6):
            add(glide(900 + j * 80, 1400 + j * 60, 0.35, 2), t + j * 0.11, 0.03)
    elif k == "peek":
        add(glide(500, 800, 0.25, 2), t, 0.05)
    elif k == "comb":
        add(rumble(3.0), t - 0.4, 0.25)
        for j in range(6):
            add(thump(60, 0.3, 0.2), t + j * 0.5, 0.35); add(knock, t + j * 0.5 + 0.02, 0.2)
    elif k == "comb2":
        add(whoosh, t, 0.4); add(thump(45, 0.8, 0.4), t + 0.4, 0.5)
    elif k == "bubbles":
        for j in range(12):
            add(pop, t + 0.3 + j * 0.45 + rnd.uniform(0, 0.2), 0.12)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85
cmd = ["ffmpeg", "-v", "error", "-i", f"{S}/music/lice.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
m = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
# سدّ فجوات الصمت بين مقاطع الموسيقى بنسخ ما قبلها بتلاشٍ ناعم
m = m.astype(np.float64)
blk = int(0.05 * SR)
rms = np.array([np.sqrt(np.mean(m[i:i + blk] ** 2)) for i in range(0, len(m) - blk, blk)])
quiet = rms < 10 ** (-40 / 20)
i = 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if (j - i) * blk > 0.2 * SR and i * blk > 4 * SR:
            a, b = i * blk - int(0.15 * SR), j * blk + int(0.15 * SR)
            n = b - a
            src = m[a - int(3 * SR):a - int(3 * SR) + n].copy()
            w = np.ones(n); f = int(0.15 * SR)
            w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
            m[a:b] = m[a:b] * (1 - w) + src * w
        i = j
    i += 1
track.astype(np.float32).tofile(f"{S}/sfx.f32")
(m * 0.7).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
pre = (f"[0:a]volume=0.85[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
       f"aformat=channel_layouts=stereo,atrim=0:{DUR:.2f},afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5:.2f}:d=1.5")
base = ["ffmpeg", "-v", "info", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"]
r = subprocess.run(base + ["-filter_complex", pre + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"],
                   capture_output=True, text=True)
mm = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
      f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true")
subprocess.run(base + ["-filter_complex", pre + "," + ln + "[o]", "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True,
               capture_output=True)
print("ok", mm["input_i"])
