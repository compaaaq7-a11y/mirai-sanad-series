"""مسار «الهاتف»: بلا كلام — أصوات المدينة والحافلة والمطر والمحطة، ونغمات الهاتف والهاتف العمومي،
وخطوات ولهاث ودقات ساعة، فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import subprocess, numpy as np

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/hatif"
ME = "/home/user/mirai-sanad-series/art/weird-cartoon/hatif/sfx"
DK = "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra/sfx"
SR, DUR = 48000, 290.0
RNG = np.random.default_rng(5)


def load(name, a=0.0, b=None, d=ME):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{d}/{name}.mp3"]
    x = np.frombuffer(subprocess.run(cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


def tone(fs, dur, a=0.005, rel=0.02):
    t = np.arange(int(dur * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * t) for f in fs) / len(fs)
    return y * np.minimum(1, t / a) * np.minimum(1, (dur - t) / rel)


traffic, bus, rain, ring = load("fs582935"), load("fs818467"), load("fs869851"), load("fs459045", 0, 3.2)
train, cafe, steps = load("fs593096"), load("fs382314", 10, 130), load("fs813622")
tick, coins, handset, bell, pant = load("fs42139"), load("fs510735"), load("fs616840"), load("fs57743", 0, 2.5), load("fs874196", 2, 14)

track = np.zeros(int(DUR * SR) + SR * 6)


def add(x, t, g=1.0):
    i = int(t * SR)
    track[i:i + len(x)] += x[:len(track) - i] * g


def bed(x, t0, t1, g, fade=1.2, off=0.0):
    n = int((t1 - t0) * SR)
    x = np.roll(x, -int(off * SR))
    y = np.resize(x, n).astype(np.float64)
    tt = np.arange(n) / SR
    add(y * np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade), t0, g)


def hum(dur):
    t = np.arange(int(dur * SR)) / SR
    return 0.5 * np.sin(2 * np.pi * 100 * t) + 0.25 * np.sin(2 * np.pi * 200 * t) + 0.05 * RNG.standard_normal(len(t))


DTMF = [(941, 1336), (697, 1209), (697, 1336), (697, 1477), (770, 1209), (770, 1336), (770, 1477), (852, 1209), (852, 1336), (852, 1477)]


def dial(t, n=7, gap=0.22, g=0.12):
    for i in range(n):
        add(tone(DTMF[RNG.integers(10)], 0.12), t + i * gap, g)


# ── أسرّة الأجواء ──
bed(traffic, 0, 4.2, 0.30)
bed(traffic, 4, 8.2, 0.14, off=40)
bed(traffic, 8, 27, 0.04, off=60)                  # المدينة من وراء النافذة
bed(traffic, 27, 30.2, 0.30, off=20)
bed(bus, 30, 41.2, 0.35)
bed(traffic, 41, 60, 0.26, off=80)
bed(traffic, 54.6, 60, 0.06, off=10)
bed(hum(36), 60, 95, 0.025)                          # أزيز مصابيح المحل
bed(cafe, 95, 130, 0.16)
bed(rain, 95, 130, 0.22)
bed(traffic, 130, 165, 0.30, off=100)
bed(hum(36), 165, 200, 0.02)
bed(cafe, 165, 200, 0.05, off=60)
bed(hum(36), 200, 235, 0.025)
bed(cafe, 235, 270, 0.07, off=30)                    # همهمة المحطة
bed(traffic, 270, 290, 0.18, off=130, fade=2.5)

# ── الأحداث ──
add(train, 4.3, 0.45); add(train, 236, 0.4)
for i in range(6):                                   # الهاتف يموت: نغمات هابطة
    add(tone([880 * 0.86 ** i], 0.09), 13.4 + i * 0.12, 0.10)
bed(steps, 23, 30, 0.22)
for i in range(4):                                   # المكالمة لا تتصل
    add(tone([425], 0.35), 33.0 + i * 0.7, 0.08)
add(coins, 45.6, 0.35); add(handset[:int(1.2 * SR)], 46.2, 0.4); dial(47.0)
add(handset[:int(0.8 * SR)], 54.4, 0.3)
add(bell, 60.2, 0.25); add(bell, 200.2, 0.22); add(bell, 165.3, 0.15)
add(coins, 76.0, 0.3); add(coins, 101.0, 0.25)
bed(tick, 127, 130, 0.35, fade=0.3); bed(tick, 156, 158, 0.4, fade=0.3)
bed(steps, 136, 142, 0.30); bed(steps, 142, 150, 0.32)
bed(pant, 150, 158, 0.35, fade=0.8)
add(handset[:int(1.2 * SR)], 160.4, 0.3); add(tone([1000], 0.4), 160.9, 0.08)
add(tone([1400], 0.06), 219.5, 0.06); add(tone([1400], 0.06), 221.0, 0.06)   # نقل الصورة إلى البطاقة
dial(240.6, 9); add(tone([440, 480], 1.6), 242.0, 0.05)
bed(steps, 270, 276, 0.15)
add(ring, 276.0, 0.35)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85
cmd = ["ffmpeg", "-v", "error", "-i", f"{S}/music/hatif.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
m = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
track.astype(np.float32).tofile(f"{S}/sfx.f32")
(m * 0.75).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.8[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
                f"aformat=channel_layouts=stereo,atrim=0:{DUR:.2f},afade=t=in:d=0.4,afade=t=out:st={DUR - 2.5:.2f}:d=2.5,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
