"""مسار «من جدّ وجد»: صوت سلمى + موسيقى «لحن» مع خفض تلقائي تحت الصوت + مؤثرات (خطوات، ضربات، ريح).
الإتقان بمرورين (قياس ثم تطبيق) إلى −14 LUFS."""
import subprocess, json, re, numpy as np

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/kungfu"
WC = "/home/user/mirai-sanad-series/art/weird-cartoon"
SR, DUR = 48000, 105.0


def dec(path, a=0.0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", path]
    return np.frombuffer(subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()


def load(path, a=0.0, b=None):
    x = dec(f"{WC}/{path}.mp3", a, b)
    return x / (np.abs(x).max() + 1e-9)


birds = load("naqnaq/sfx/fs745273", 5, 40)
crickets = load("nafas/sfx/fs402734", 2, 38)
wind = load("nafas/sfx/fs877972", 0, 30.0)
steps = load("hatif/sfx/fs813622")
knock = load("nafas/sfx/fs383761", 0.68, 0.98)
whoosh = load("nafas/sfx/fs60002")
wood = load("sallah/sfx/fs470914")
pant = load("hatif/sfx/fs874196")
sparkle = load("nafas/sfx/fs880771", 0, 1.2)

track = np.zeros(int(DUR * SR) + SR * 4)


def add(x, t, g=1.0, buf=None):
    b = track if buf is None else buf
    i = int(max(0, t) * SR)
    if i >= len(b):
        return
    b[i:i + len(x)] += x[:len(b) - i] * g


def bed(x, t0, t1, g, fade=1.0, off=0.0):
    n = int((t1 - t0) * SR)
    y = np.resize(np.roll(x, -int(off * SR)), n).astype(np.float64)
    tt = np.arange(n) / SR
    add(y * np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade), t0, g)


rnd = np.random.default_rng(4)


def thump(f0=70.0, dur=0.35, noise=0.4):
    """ضربة/ارتطام: جيب منخفض منزلق + نقرة ضجيج قصيرة."""
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 1.5 * np.exp(-t * 30))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    n = rnd.standard_normal(len(t)) * np.exp(-t * 60) * noise
    return (y + n) * np.minimum(1, t / 0.002)


def boom(dur=2.5):
    """طبل تايكو عميق للانتقالات الكبيرة."""
    return thump(48, dur, 0.25)


# ── الأجواء ──
bed(birds, 0, 24, 0.16, fade=2)
bed(wind, 0, 10, 0.10, fade=2, off=4)
bed(birds, 24, 55, 0.10, off=8, fade=1.5)
bed(crickets, 55, 61.5, 0.20, fade=1.5)
bed(birds, 61, 64, 0.14, off=14, fade=1)
bed(wind, 64, 90, 0.12, fade=2, off=10)
bed(wind, 90, 105, 0.32, fade=2.5)

ev = json.load(open(f"{S}/events.json"))
for t, k in ev:
    if k.startswith("vo:"):
        continue
    if k == "dawn":
        add(sparkle, t + 1.0, 0.08)
    elif k == "steps":
        add(steps[:int(4.5 * SR)], t, 0.35)
    elif k == "bow":
        add(whoosh, t, 0.10)
    elif k in ("whoosh",):
        add(whoosh, t, 0.28)
    elif k == "fall":
        add(thump(60, 0.5, 0.5), t, 0.55); add(knock, t + 0.04, 0.35)
    elif k == "fall_big":
        add(thump(52, 0.7, 0.6), t, 0.7); add(knock, t + 0.05, 0.4)
    elif k == "rise":
        add(pant[:int(1.6 * SR)], t, 0.18)
    elif k == "hand":
        add(knock, t, 0.25)
    elif k in ("run", "run_fast"):
        for j in range(10 if k == "run" else 14):
            add(steps[int(0.2 * SR):int(0.45 * SR)], t + j * (0.36 if k == "run" else 0.27), 0.28)
    elif k == "jump":
        add(whoosh, t, 0.22); add(thump(80, 0.25, 0.3), t + 0.55, 0.3)
    elif k == "hit":
        add(thump(75, 0.4, 0.7), t, 0.6)
    elif k == "punches":
        for j, dt in enumerate([0, 0.9, 1.6, 2.2, 2.7, 3.1, 3.45, 3.75, 4.0, 4.25, 4.5]):
            add(wood[:int(0.25 * SR)], t + dt, 0.35); add(thump(90, 0.2, 0.5), t + dt, 0.25)
    elif k == "kick":
        add(whoosh, t - 0.15, 0.25); add(thump(70, 0.35, 0.6), t + 0.1, 0.45)
    elif k == "spin":
        add(whoosh, t, 0.35)
    elif k == "land":
        add(thump(60, 0.45, 0.4), t, 0.45)
    elif k == "creak":
        add(wood[:int(0.5 * SR)], t, 0.18)
    elif k == "days":
        add(whoosh, t, 0.15); add(boom(), t, 0.35)
    elif k == "night":
        add(sparkle, t, 0.06)
    elif k == "birds":
        pass
    elif k == "wind":
        add(boom(), t, 0.45)
    elif k == "block":
        add(thump(85, 0.35, 0.8), t, 0.65); add(sparkle, t + 0.05, 0.12)
    elif k == "bow" or k == "swell":
        add(sparkle, t, 0.15)
    elif k == "wind_peak":
        add(boom(3.0), t, 0.35)
    elif k == "text":
        add(sparkle, t, 0.22)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.8

# ── الصوت ──
vo = np.zeros(int(DUR * SR))
for t, k in ev:
    if k.startswith("vo:"):
        x = dec(f"{S}/vo/{k[3:]}.mp3")
        add(x, t, 1.0, vo)
vo = vo / (np.abs(vo).max() + 1e-9) * 0.9
# غلاف الخفض: حيث يوجد كلام تنخفض الموسيقى والمؤثرات بنعومة
env = np.abs(vo)
win = int(0.4 * SR)
env = np.convolve(env > 0.02, np.ones(win) / win, mode="same")
env = np.clip(env * 3, 0, 1)
sm = int(0.25 * SR)
env = np.convolve(env, np.ones(sm) / sm, mode="same")
duck = 1 - 0.55 * env

m = dec(f"{S}/music/kungfu.wav")[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
(track * (1 - 0.35 * env)).astype(np.float32).tofile(f"{S}/sfx.f32")
(m * 0.6 * duck).astype(np.float32).tofile(f"{S}/mus.f32")
vo.astype(np.float32).tofile(f"{S}/vo.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
pre = (f"[0:a]volume=0.75[s];[1:a]volume=1.0[m];[2:a]volume=1.25,highpass=f=80[v];[m][s][v]amix=inputs=3:normalize=0:duration=longest,"
       f"aformat=channel_layouts=stereo,atrim=0:{DUR:.2f},afade=t=in:d=0.3,afade=t=out:st={DUR - 1.5:.2f}:d=1.5")
base = ["ffmpeg", "-v", "info", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] + raw + [f"{S}/vo.f32"]
r = subprocess.run(base + ["-filter_complex", pre + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"],
                   capture_output=True, text=True)
mm = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
      f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true")
subprocess.run(base + ["-filter_complex", pre + "," + ln + "[o]", "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True,
               capture_output=True)
print("ok", mm["input_i"])
