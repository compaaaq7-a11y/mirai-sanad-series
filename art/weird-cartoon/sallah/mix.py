"""مسار «السلّة»: بلا كلام — عصافير وماء وأغصان وثمار وضحكات مولّدة فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import sys, subprocess, numpy as np

exec(open("/home/user/mirai-sanad-series/art/weird-cartoon/bir/mix.py").read().split("SC = [")[0])
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/sallah")
from render import EVENTS, DUR

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/sallah"
ME = "/home/user/mirai-sanad-series/art/weird-cartoon/sallah/sfx"
SC = [174.61, 196.0, 220.0, 233.08, 261.63, 293.66, 329.63, 349.23, 392.0, 440.0, 466.16, 523.25, 587.33, 659.25, 698.46]  # فا الكبير
SFX = dict(step=load("fs770586", 1.1, 1.55), pop=load("fs741368", 0, 0.3), sparkle=load("fs880771", 0, 1.2), whoosh=load("fs60002"),
           creak=load("fs506665"), knock=load("fs383761", 0.68, 0.98), rumble=load("fs217657", 0, 12), crack=load("fs164472"),
           bubble=load("fs868713"), boing=load("fs277291", 0, 0.9),
           birds=load(None, path=f"{ME}/fs123999.mp3"), sticks=load(None, path=f"{ME}/fs481907.mp3"), stick=load(None, path=f"{ME}/fs470914.mp3"))

track = np.zeros(int(DUR * SR) + SR * 6)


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


def steps(t, n, gap=0.34, g=0.25):
    for i in range(n):
        add(SFX["step"], t + i * gap, g * (0.8 + 0.4 * RNG.random()))


def water(dur):
    """خرير جدول: ضجيج مُرشَّح بتموّج بطيء + فقاعات صغيرة."""
    n = int(dur * SR)
    x = RNG.standard_normal(n)
    for _ in range(2):
        x = np.convolve(x, np.ones(12) / 12, mode="same")
    tt = np.arange(n) / SR
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt) * np.sin(2 * np.pi * 1.7 * tt + 1)
    x /= np.abs(x).max() + 1e-9
    for k in range(int(dur * 3)):
        i = int(RNG.random() * (n - SR))
        b = SFX["bubble"][:int(0.12 * SR)] * (0.2 + 0.2 * RNG.random())
        x[i:i + len(b)] += b
    return x


def giggle(f0=520, n=5, gap=0.12, g=1.0):
    """ضحكة كرتونية بلا كلمات: نغمات قصيرة متقطعة تهبط قليلاً."""
    out = np.zeros(int((n * gap + 0.3) * SR))
    for i in range(n):
        f = f0 * (1 - 0.04 * i)
        x = gliss(f * 1.1, f, 0.09)
        j = int(i * gap * SR)
        out[j:j + len(x)] += x
    return out * g


bed(SFX["birds"], 0.0, 120.0, 0.16, 2.0)
bed(SFX["birds"], 120.0, 155.0, 0.07, 2.0)
bed(SFX["birds"], 155.0, 185.0, 0.12, 2.0)
bed(SFX["birds"], 220.0, 270.0, 0.12, 2.0)
bed(SFX["birds"], 255.0, 280.0, 0.07, 2.0)
bed(water(36.0), 185.0, 220.0, 0.16, 2.0)
bed(water(8.0), 220.0, 227.0, 0.12, 1.0)
bed(water(8.0), 270.0, 276.0, 0.14, 1.0)

for t, e in EVENTS:
    if e == "birds":
        pass
    elif e == "wake":
        add(SFX["sparkle"], t, 0.15); add(pizz(SC[11], 0.4), t + 0.2, 0.2)
    elif e == "boing":
        add(SFX["boing"], t, 0.4)
    elif e == "thud":
        add(SFX["knock"], t, 0.5); add(timp(0.5, 55), t, 0.3)
    elif e == "stretch":
        add(gliss(330, 520, 0.8), t, 0.08); add(SFX["creak"][:int(0.4 * SR)], t, 0.12)
    elif e == "sparkle":
        add(SFX["sparkle"], t, 0.3); add(glassy(1397, 1.2), t, 0.08)
    elif e == "talk":
        add(SFX["pop"], t, 0.12)
    elif e == "walk":
        steps(t, 8, 0.36, 0.18)
    elif e == "walk_slow":
        steps(t, 6, 0.6, 0.14)
    elif e == "run":
        steps(t, 14, 0.2, 0.18)
    elif e == "hop":
        add(gliss(392, 698, 0.18), t, 0.12); add(SFX["knock"][:int(0.12 * SR)], t + 0.8, 0.25)
    elif e == "pick":
        add(SFX["pop"], t, 0.4); add(pizz(SC[8], 0.5), t, 0.25)
    elif e == "cheer":
        add(giggle(560, 4), t, 0.18); add(giggle(400, 4, 0.14), t + 0.1, 0.16); add(SFX["sparkle"], t, 0.2)
    elif e == "plop":
        add(SFX["knock"][:int(0.2 * SR)], t, 0.35); add(pizz(SC[4], 0.4), t, 0.2)
    elif e == "rustle":
        add(noise_rustle(1.4), t, 0.25)
    elif e == "tummy":
        add(low_hum(0.8, 70), t, 0.25); add(gliss(180, 120, 0.6), t + 0.2, 0.06)
    elif e == "pop":
        add(SFX["pop"], t, 0.3)
    elif e == "roll":
        for i in range(8):
            add(woodblock(500 + 30 * (i % 3)), t + i * 0.45, 0.06)
    elif e == "swish":
        add(SFX["whoosh"][:int(0.5 * SR)], t, 0.3); add(SFX["stick"], t + 1.0, 0.35)
    elif e == "lift":
        add(gliss(196, 294, 0.8), t, 0.08)
    elif e == "clap":
        for i in range(6):
            add(SFX["knock"][:int(0.08 * SR)], t + i * 0.28, 0.25)
    elif e == "puff":
        add(gliss(262, 523, 0.6), t, 0.1); add(SFX["sparkle"], t + 0.3, 0.15)
    elif e == "whoosh":
        add(SFX["whoosh"], t, 0.3)
    elif e == "paper":
        add(noise_rustle(0.7), t, 0.3)
    elif e == "scratch":
        for i in range(10):
            add(SFX["stick"], t + i * 0.45, 0.15)
    elif e == "trip":
        add(SFX["sticks"], t + 0.1, 0.4); add(gliss(392, 262, 0.4), t, 0.1)
    elif e == "tap":
        add(SFX["stick"], t, 0.4); add(SFX["stick"], t + 1.0, 0.4)
    elif e == "climb":
        for i in range(6):
            add(SFX["creak"][:int(0.2 * SR)], t + i * 0.6, 0.14)
    elif e == "bonk":
        add(SFX["boing"], t, 0.5); add(SFX["knock"], t, 0.5)
        add(glassy(1760, 0.8), t + 0.3, 0.06); add(glassy(2093, 0.8), t + 0.5, 0.06)
    elif e == "creak":
        add(SFX["creak"], t, 0.3)
    elif e == "creak_long":
        add(SFX["creak"], t, 0.4); add(SFX["creak"], t + 1.2, 0.35); add(SFX["creak"], t + 2.6, 0.3)
    elif e == "crash":
        add(SFX["sticks"], t, 0.9); add(SFX["crack"], t + 0.1, 0.6); add(timp(1.2, 49), t + 0.2, 0.5)
        add(noise_rustle(2.0), t + 0.4, 0.4); add(SFX["rumble"][:int(1.5 * SR)], t, 0.3)
    elif e == "fruit_fly":
        for i in range(9):
            add(gliss(392, 784, 0.25), t + 0.25 * i, 0.05)
    elif e == "laugh":
        add(giggle(600, 6), t, 0.2); add(giggle(380, 6, 0.15), t + 0.3, 0.2)
    elif e == "notice":
        add(pizz(SC[9], 0.5), t, 0.25); add(pizz(SC[11], 0.5), t + 0.18, 0.25)
    elif e == "clasp":
        add(SFX["knock"][:int(0.1 * SR)], t, 0.25); add(glassy(1047, 1.4), t, 0.08)
    elif e == "build":
        for i in range(10):
            add(SFX["stick"], t + i * 0.55, 0.18)
    elif e == "end":
        add(glassy(1397, 1.6), t - 1.0, 0.08)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85
m = load(None, path=f"{S}/music/sallah.wav")[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
track.astype(np.float32).tofile(f"{S}/sfx.f32")
(m * 0.75).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.7[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
                f"aformat=channel_layouts=stereo,atrim=0:{DUR:.2f},afade=t=in:d=0.4,afade=t=out:st={DUR - 1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
