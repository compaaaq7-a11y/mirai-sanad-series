"""مسار «ماذا لو شربت البعوضة الماء؟»: بلا كلام — طنين طنّانة (مولّد)، شفط وبلع وتجشّؤ، صراصير الليل،
عصافير الصباح، البركة والضفدع والفقاعات، فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import subprocess, json, numpy as np

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/baouda"
WC = "/home/user/mirai-sanad-series/art/weird-cartoon"
SR, DUR = 48000, 95.0
RNG = np.random.default_rng(11)


def load(path, a=0.0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{WC}/{path}.mp3"]
    x = np.frombuffer(subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


crickets = load("nafas/sfx/fs402734", 2, 38)
birds = load("naqnaq/sfx/fs745273", 5, 40)
pond = load("baouda/sfx/fs560292", 2, 60)
frog = load("baouda/sfx/fs716959")
slurp = load("baouda/sfx/fs568043")
bubbl = load("baouda/sfx/fs875132")
scribble = load("nafas/sfx/fs467201", 1.0, 6.0)
whoosh = load("nafas/sfx/fs60002")
pop = load("nafas/sfx/fs741368", 0, 0.3)
plop = load("naqnaq/sfx/fs506545")
boing = load("nafas/sfx/fs277291", 0, 0.9)
sparkle = load("nafas/sfx/fs880771", 0, 1.2)
step = load("nafas/sfx/fs770586", 1.1, 1.55)

track = np.zeros(int(DUR * SR) + SR * 4)


def add(x, t, g=1.0):
    i = int(t * SR)
    if i >= len(track):
        return
    track[i:i + len(x)] += x[:len(track) - i] * g


def bed(x, t0, t1, g, fade=1.0, off=0.0):
    n = int((t1 - t0) * SR)
    y = np.resize(np.roll(x, -int(off * SR)), n).astype(np.float64)
    tt = np.arange(n) / SR
    add(y * np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade), t0, g)


def buzz(dur, f0=560.0, amp_mod=None):
    """طنين البعوضة: موجة منشارية بارتجاف سريع."""
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.025 * np.sin(2 * np.pi * 7 * t) + 0.01 * np.sin(2 * np.pi * 23 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph) / k for k in range(1, 7))
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.2)
    return y * env * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t))


def glide(f1, f2, dur, harm=4):
    t = np.arange(int(dur * SR)) / SR
    f = f1 * (f2 / f1) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph) / k for k in range(1, harm + 1))
    return y * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.05)


def burp(dur=0.7):
    y = glide(110, 70, dur, 8)
    return y * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 18 * np.arange(len(y)) / SR)))


# ── الأجواء ──
bed(crickets, 0, 17.4, 0.22, fade=0.6)
bed(birds, 17.0, 35.5, 0.28, fade=1.2)
bed(pond, 35, 78.3, 0.20, fade=1.5)
bed(birds, 35, 78, 0.07, off=12)
bed(crickets, 78, 95, 0.2, off=10)
# ── الطنين حين تطير ──
for a, b, g in ((0.2, 1.9, 0.10), (2.4, 3.6, 0.09), (5.4, 6.9, 0.09), (8.2, 10.1, 0.09), (78.0, 88.2, 0.045), (93.4, 95.0, 0.10)):
    add(buzz(b - a, 560 if a < 90 else 560), a, g)
# ── الأحداث ──
ev = json.load(open(f"{S}/events.json"))
for t, k in ev:
    if k == "sip":
        for j in range(3):
            add(slurp, t + j * 0.55, 0.35)
    elif k == "gulp":
        add(pop, t, 0.45)
    elif k == "swell":
        add(glide(300, 900, 1.1, 3), t - 1.1, 0.06)
    elif k == "burp":
        add(burp(), t, 0.25); add(bubbl[:int(1.6 * SR)], t + 0.2, 0.2)
    elif k == "twitch":
        add(boing[:int(0.4 * SR)], t, 0.15)
    elif k in ("card",):
        add(sparkle, t, 0.18)
    elif k == "wake":
        add(glide(500, 900, 0.25, 2), t, 0.05)
    elif k == "ding":
        add(sparkle, t, 0.25)
    elif k == "dance":
        for j in range(6):
            add(boing[:int(0.35 * SR)], t + j * 0.36, 0.12)
    elif k == "draw":
        add(scribble[:int(2.6 * SR)], t, 0.3)
    elif k in ("whoosh", "hide"):
        add(whoosh, t, 0.3 if k == "whoosh" else 0.15)
    elif k == "strain":
        add(glide(220, 180, 1.6, 3), t + 0.3, 0.04); add(glide(240, 190, 1.6, 3), t + 2.4, 0.04)
    elif k == "plip":
        add(plop, t, 0.3)
    elif k == "dream":
        add(sparkle, t, 0.22)
    elif k == "pop":
        add(pop, t, 0.5)
    elif k == "gulp_fish":
        add(pop, t, 0.2); add(pop, t + 0.9, 0.2); add(pop, t + 1.8, 0.2)
    elif k == "bubbles":
        add(bubbl, t, 0.25)
    elif k == "tongue":
        add(glide(900, 300, 0.18, 2), t, 0.08); add(boing[:int(0.3 * SR)], t + 0.5, 0.12)
    elif k == "steps":
        for j in range(6):
            add(step, t + j * 0.35, 0.3)
    elif k == "croak":
        add(frog, t, 0.45); add(frog, t + 1.3, 0.35)
    elif k == "lean":
        add(glide(330, 360, 0.5, 2), t - 0.5, 0.03)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85
cmd = ["ffmpeg", "-v", "error", "-i", f"{S}/music/baouda.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
m = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
track.astype(np.float32).tofile(f"{S}/sfx.f32")
(m * 0.7).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.8[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
                f"aformat=channel_layouts=stereo,atrim=0:{DUR:.2f},afade=t=in:d=0.3,afade=t=out:st={DUR - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
