"""مسار «آخر غصن»: حلقة صامتة بلا تعليق — مؤثرات CC0 + نغمة جريئة مع كل حركة فوق موسيقى «لحن»،
مع صمت شبه تام حول «طَق» (35.6)، ثم الإتقان إلى −14 LUFS."""
import json, subprocess, numpy as np

# أدوات التوليد المشتركة (pizz، timp، stab، gliss…) من مزج «البئر» — الجزء الذي قبل الإعدادات فقط
exec(open("/home/user/mirai-sanad-series/art/weird-cartoon/bir/mix.py").read().split("SC = [")[0])
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/ghusn"
CUT = 35.6

SC = [146.83, 164.81, 174.61, 196.0, 220.0, 233.08, 261.63, 293.66, 329.63, 349.23, 392.0, 440.0, 523.25, 587.33]  # ري الصغير
SFX = dict(step=load("fs770586", 1.1, 1.55), pop=load("fs741368", 0, 0.3), sparkle=load("fs880771", 0, 1.2), whoosh=load("fs60002"),
           creak=load("fs506665"), knock=load("fs383761", 0.68, 0.98), rumble=load("fs217657", 0, 12), wind=load("fs877972", 0, 30.0),
           crack=load("fs164472"), bubble=load("fs868713"), boing=load("fs277291", 0, 0.9), metal=load("fs145190"))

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


def steps(t, n, gap=0.34, g=0.3, f=0, snow=True):
    for i in range(n):
        s = SFX["step"]
        add(s, t + i * gap, g)
        add(pizz(SC[(i * 2) % 7 + f], 0.25), t + i * gap, 0.09)


def hops(t, n, gap=0.5, g=0.3):
    for i in range(n):
        add(SFX["step"], t + i * gap, g); add(woodblock(520 + 40 * (i % 2)), t + i * gap, 0.12)


def drag(dur, g=0.2):
    n = RNG.standard_normal(int(dur * SR))
    y = np.zeros_like(n)
    for i in range(1, len(n)):
        y[i] = 0.93 * y[i - 1] + 0.07 * n[i]
    tt = np.arange(len(n)) / SR
    return y * (0.6 + 0.4 * np.sin(2 * np.pi * 1.4 * tt) ** 2) * np.minimum(1, tt / 0.3) * np.minimum(1, (dur - tt) / 0.4) * g * 8


bed(SFX["wind"], 0.0, 53.6, 0.12, 2.0)
bed(low_hum(20.0, 41), 54.0, 74.0, 0.07, 2.0)
bed(SFX["wind"], 74.2, 90.0, 0.07, 2.0)

for t, e in json.load(open(f"{S}/events.json")):
    if e == "drag":
        add(drag(2.6), t, 1.0); add(drag(2.0), t + 4.0, 0.8)
    elif e == "shiver":
        for i in range(6):
            add(woodblock(1500 + 120 * (i % 2)), t + i * 0.09, 0.12)
    elif e == "walk":
        steps(t, 4, 0.36, 0.25); hops(t + 0.18, 4, 0.36, 0.15)
    elif e == "growl":
        add(gliss(110, 82, 0.9), t, 0.18); add(gliss(98, 73, 0.8), t + 0.5, 0.15)
    elif e == "berry":
        add(SFX["sparkle"], t, 0.3); add(pizz(SC[12], 0.6), t + 0.15, 0.3)
    elif e == "tiptoe":
        for i in range(4):
            add(pizz(SC[7 + i], 0.2), t + i * 0.28, 0.2)
    elif e == "snap":
        add(SFX["metal"], t, 0.9); add(SFX["crack"], t, 0.5)
        add(stab(146.83, 0.9, (1, 1.19, 1.5)), t, 0.9); add(timp(1.3, 41), t, 0.9)
    elif e == "fall":
        add(SFX["knock"], t + 0.1, 0.5)
    elif e == "run":
        steps(t, 3, 0.25, 0.3, 3); add(SFX["whoosh"], t, 0.25)
    elif e == "hits":
        for i in range(7):
            add(SFX["metal"][:int(0.35 * SR)], t + 0.15 + i * 0.37, 0.45); add(pizz(SC[3 + (i % 3)], 0.3), t + 0.15 + i * 0.37, 0.2)
    elif e == "beak":
        for i in range(4):
            add(woodblock(1100), t + 0.3 + i * 0.45, 0.4)
    elif e == "pain":
        add(gliss(392, 220, 1.0), t, 0.2); add(SFX["bubble"][:int(0.6 * SR)], t + 0.2, 0.3)
    elif e == "look_berry":
        add(pizz(SC[11], 0.6), t, 0.25)
    elif e == "shame":
        add(gliss(330, 262, 1.2), t, 0.15)
    elif e == "dusk":
        add(timp(2.0, 37), t, 0.4)
    elif e == "stone":
        add(SFX["knock"], t, 0.35); add(noise_rustle(0.6), t + 0.1, 0.2); add(pizz(SC[2]), t, 0.3)
    elif e == "away":
        add(gliss(294, 440, 0.5), t, 0.18); add(pizz(SC[9]), t + 0.6, 0.25)
    elif e == "no":
        add(pizz(SC[5]), t, 0.35); add(pizz(SC[3]), t + 0.45, 0.35); add(pizz(SC[1]), t + 0.9, 0.35)
    elif e == "smile":
        add(pizz(SC[9], 0.7), t, 0.22); add(pizz(SC[11], 0.7), t + 0.3, 0.2)
    elif e == "raise":
        add(gliss(110, 220, 1.2), t, 0.2)
    elif e == "eyes_shut":
        add(timp(0.6, 49), t, 0.3)
    elif e == "crack":                                    # «طَق» في السواد
        add(SFX["crack"], t, 1.2); add(SFX["knock"], t, 0.8); add(timp(2.2, 33), t, 1.0)
    elif e == "open":
        add(SFX["creak"], t, 0.4); add(SFX["metal"][:int(0.4 * SR)], t, 0.3)
    elif e == "cage_fall":
        add(SFX["metal"], t + 0.3, 0.4); add(pizz(SC[12], 0.4), t + 0.5, 0.2)
    elif e == "scarf":
        add(noise_rustle(1.2), t, 0.3)
    elif e == "tie":
        add(noise_rustle(0.4), t, 0.35); add(pizz(SC[7], 0.6), t + 0.2, 0.25)
    elif e == "escape":                                   # خطوات رصّوص + احتكاك الزلّاجة بالثلج
        steps(t, 28, 0.4, 0.2); add(drag(11.2, 0.12), t, 1.0)
    elif e == "stumble":
        add(SFX["knock"], t, 0.5); add(gliss(330, 196, 0.5), t, 0.2); add(stab(146.83, 0.5, (1, 1.19, 1.5)), t, 0.4)
    elif e == "enter":
        add(SFX["whoosh"], t, 0.25)
    elif e == "hollow":
        add(echo(SFX["knock"], 0.3, 0.4, 4), t, 0.2)
    elif e == "berry_out":
        add(pizz(SC[11], 0.6), t, 0.25)
    elif e == "split":
        add(SFX["pop"], t, 0.5); add(pizz(SC[7]), t, 0.3); add(pizz(SC[11]), t + 0.15, 0.3)
    elif e in ("push", "push_back"):
        add(gliss(294, 349 if e == "push" else 262, 0.4), t, 0.18); add(woodblock(800), t + 0.4, 0.2)
    elif e == "give":
        add(pizz(SC[9], 0.8), t, 0.25); add(pizz(SC[12], 0.8), t + 0.4, 0.22)
    elif e == "close":
        add(timp(1.0, 49), t, 0.25)
    elif e == "sleep":
        add(gliss(349, 294, 1.5), t, 0.1)
    elif e == "morning":
        add(SFX["sparkle"], t, 0.18)
    elif e == "shake":
        for i in range(5):
            add(woodblock(700), t + i * 0.35, 0.25)
    elif e == "realize":
        add(stab(146.83, 1.2, (1, 1.19, 1.41)), t, 0.6); add(timp(1.6, 37), t, 0.6)
    elif e == "leaf_fall":
        add(gliss(587, 294, 1.4), t, 0.12); add(pizz(SC[9], 0.9), t, 0.18); add(pizz(SC[7], 1.0), t + 0.8, 0.18)
    elif e == "berry_drop":
        add(SFX["pop"], t + 0.45, 0.35); add(woodblock(600), t + 0.5, 0.2)
    elif e == "topple":
        add(SFX["knock"], t + 0.55, 0.6); add(timp(1.6, 37), t + 0.55, 0.7)
    elif e == "hug":
        add(gliss(294, 220, 2.0), t, 0.08)
    elif e == "dig":
        for i in range(10):
            add(SFX["step"], t + i * 0.25, 0.3); add(noise_rustle(0.2), t + i * 0.25, 0.25)
    elif e == "mound":
        add(SFX["knock"], t, 0.35); add(timp(1.2, 41), t, 0.4)
    elif e == "place_berry":
        add(pizz(SC[12], 0.8), t + 0.8, 0.25)
    elif e == "leave":
        steps(t + 0.4, 9, 0.42, 0.18)
    elif e == "ground_crack":
        add(SFX["crack"][:int(0.6 * SR)], t, 0.5); add(noise_rustle(0.5), t + 0.4, 0.3)
    elif e == "sprout":
        add(SFX["sparkle"], t, 0.35); add(gliss(294, 587, 2.6), t, 0.12)
        for i, k in enumerate((7, 9, 11, 12)):
            add(pizz(SC[k], 0.9), t + 0.6 + i * 0.6, 0.22)
    elif e == "joy":
        for i in range(12):
            add(SFX["boing"][:int(0.4 * SR)], t + i * 0.75, 0.12); add(pizz(SC[7 + (i % 5)], 0.4), t + i * 0.75, 0.18)
    elif e == "flowers":
        for i in range(5):
            add(SFX["pop"], t + [0, 0.5, 1.2, 2.0, 2.6][i], 0.25); add(SFX["sparkle"][:int(0.5 * SR)], t + [0, 0.5, 1.2, 2.0, 2.6][i], 0.12)
    elif e == "wave":
        add(noise_rustle(2.0), t, 0.2); add(glassy(1175, 1.5), t + 0.5, 0.12)
    elif e == "sad_smile":
        add(pizz(SC[9], 0.9), t, 0.2); add(pizz(SC[7], 1.2), t + 0.5, 0.2)
    elif e == "alone":
        steps(t + 0.3, 18, 0.42, 0.18)
    elif e == "end":
        add(church_bell(293.66, 3.0), t - 1.5, 0.12)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85

# الموسيقى: تخفت حتى الصمت قبل «طَق» وتعود بعد السواد، وتنخفض في السوادين القصيرين
tt = np.arange(int(DUR * SR)) / SR
g = np.ones_like(tt)
g = np.minimum(g, np.clip(np.maximum((34.4 - tt) / 0.8, (tt - (CUT + 1.4)) / 1.2), 0.04, 1))
for a in (53.4, 73.4):
    g = np.minimum(g, np.clip(np.maximum((a - tt) / 0.5, (tt - (a + 1.0)) / 0.6), 0.35, 1))
sfx_g = np.clip(np.maximum((34.9 - tt) / 0.3, (tt - (CUT - 0.05)) / 0.05), 0.15, 1)    # لحظة صمت تام قبل الطَّق
(track * sfx_g).astype(np.float32).tofile(f"{S}/sfx.f32")
m = load(None, path=f"{S}/music/ghusn.wav")[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
(m * 0.7 * g).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.75[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
                "aformat=channel_layouts=stereo,atrim=0:100,afade=t=in:d=0.5,afade=t=out:st=99.2:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
