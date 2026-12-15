"""مسار «آخر قطعة خشب»: حلقة صامتة بلا تعليق — مؤثرات CC0 + نغمة جريئة مع كل حركة فوق موسيقى «لحن»،
وطقطقة نار تتبع حجم اللهب، وصمت شبه تام عند انطفاء الجمرة الأخيرة (115.6)، ثم الإتقان إلى −14 LUFS."""
import sys, subprocess, numpy as np

exec(open("/home/user/mirai-sanad-series/art/weird-cartoon/bir/mix.py").read().split("SC = [")[0])
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/khashab")
from render import EVENTS

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/khashab"
DUR = 120
OUT = 115.6                                                      # تنطفئ الجمرة

SC = [164.81, 185.0, 196.0, 220.0, 246.94, 261.63, 293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 587.33, 659.25]  # مي الصغير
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


def steps(t, n, gap=0.34, g=0.3, f=0):
    for i in range(n):
        add(SFX["step"], t + i * gap, g)
        add(pizz(SC[(i * 2) % 7 + f], 0.25), t + i * gap, 0.09)


def crackle(t0, t1, density, g):
    """طقطقة نار: هسيس منخفض + فرقعات عشوائية."""
    add(noise_rustle(t1 - t0) * 0.5, t0, g * 0.5)
    n = int((t1 - t0) * density)
    for _ in range(n):
        tt = t0 + RNG.random() * (t1 - t0)
        add(SFX["pop"][:int(0.08 * SR)] * (0.4 + 0.6 * RNG.random()), tt, g)


def hiss(dur, g=0.3):
    n = RNG.standard_normal(int(dur * SR))
    tt = np.arange(len(n)) / SR
    return n * np.minimum(1, tt / 0.1) * np.exp(-tt / (dur * 0.5)) * g


# الأسِرّة: ريح باردة، دفء النار، العاصفة، الحريق
bed(SFX["wind"], 0.0, 9.0, 0.16, 1.0)
bed(SFX["wind"], 9.0, 46.8, 0.05, 1.5)
crackle(46.8, 60.0, 5, 0.18)
crackle(60.0, 80.0, 1, 0.08)                                   # جمر خافت
crackle(80.0, 90.0, 6, 0.2)
bed(SFX["wind"], 95.0, 108.0, 0.28, 0.8)
crackle(101.6, 108.6, 14, 0.35)
bed(SFX["rumble"], 102.0, 112.0, 0.25, 1.0)
crackle(108.6, 112.0, 16, 0.3)
bed(SFX["wind"], 108.6, 120.0, 0.1, 1.0)
crackle(112.0, OUT, 2, 0.12)

for t, e in EVENTS:
    if e == "wind":
        pass
    elif e in ("walk_cold", "walk2", "walk3"):
        steps(t, 6 if e == "walk_cold" else 4, 0.38, 0.22)
    elif e == "door_creak":
        add(SFX["creak"], t, 0.4)
    elif e == "door_bang":
        add(SFX["knock"], t, 0.7); add(SFX["whoosh"], t, 0.4); add(stab(164.81, 0.6, (1, 1.19, 1.5)), t, 0.5)
    elif e == "push_door":
        add(gliss(196, 247, 1.0), t, 0.18); add(SFX["creak"], t + 0.2, 0.3)
    elif e == "door_shut":
        add(SFX["knock"], t, 0.6); add(timp(0.8, 41), t, 0.5)
    elif e == "shiver":
        for i in range(8):
            add(woodblock(1500 + 120 * (i % 2)), t + i * 0.09, 0.12)
    elif e in ("notice", "notice2", "notice_late"):
        add(pizz(SC[9], 0.5), t, 0.3); add(pizz(SC[12], 0.5), t + 0.18, 0.3)
    elif e == "tiptoe":
        for i in range(4):
            add(pizz(SC[7 + i], 0.2), t + i * 0.3, 0.2)
    elif e == "grate":
        add(SFX["metal"][:int(0.5 * SR)], t, 0.4); add(SFX["creak"], t, 0.2)
    elif e == "peek":
        add(gliss(330, 440, 0.4), t, 0.12)
    elif e in ("ash_puff", "ash_burst"):
        add(SFX["whoosh"], t, 0.4 if e == "ash_burst" else 0.25); add(noise_rustle(1.0), t, 0.3)
        add(stab(164.81, 0.5, (1, 1.19, 1.41)), t, 0.35)
    elif e == "deflate":
        add(gliss(330, 165, 0.9), t, 0.18)
    elif e == "frost_inside":
        add(glassy(1568, 1.2), t, 0.14); add(SFX["sparkle"][:int(0.5 * SR)], t + 0.2, 0.1)
    elif e == "basket":
        add(noise_rustle(0.4), t, 0.25); add(pizz(SC[7], 0.3), t, 0.2)
    elif e == "shake_basket":
        for i in range(4):
            add(woodblock(600 + 60 * (i % 2)), t + i * 0.08, 0.15)
    elif e == "stick_fall":                                 # عود واحد… «طق» صغيرة
        add(SFX["knock"][:int(0.2 * SR)], t + 0.15, 0.4); add(pizz(SC[12], 0.5), t + 0.15, 0.25)
    elif e == "basket_drop":
        add(SFX["knock"], t + 0.35, 0.35); add(gliss(330, 196, 0.7), t + 0.4, 0.12)
    elif e == "toss_stick":
        add(SFX["whoosh"][:int(0.5 * SR)], t, 0.2); add(SFX["knock"][:int(0.2 * SR)], t + 0.4, 0.3)
    elif e == "flint_place":
        add(SFX["knock"][:int(0.2 * SR)], t + 0.3, 0.3)
    elif e == "strike":                                     # ضربة الصوّان + شرر
        add(SFX["metal"][:int(0.25 * SR)], t, 0.55); add(SFX["crack"][:int(0.15 * SR)], t, 0.4)
        add(SFX["sparkle"][:int(0.4 * SR)], t + 0.03, 0.2); add(pizz(SC[11], 0.25), t, 0.2)
    elif e == "wisp":
        add(hiss(0.6, 0.06), t, 1.0); add(pizz(SC[9], 0.6), t, 0.2); add(pizz(SC[12], 0.6), t + 0.3, 0.2)
    elif e in ("scrape", "scrape2"):
        for i in range(6):
            add(SFX["metal"][:int(0.12 * SR)], t + i * 0.16, 0.25)
    elif e == "blow":
        add(hiss(1.2, 0.15), t, 1.0)
    elif e == "cough":
        for i in range(5):
            add(woodblock(300 + 40 * (i % 2)), t + i * 0.35, 0.3); add(pizz(SC[0], 0.2), t + i * 0.35, 0.15)
    elif e == "hop":
        add(SFX["boing"], t, 0.3)
    elif e == "chair_break":
        add(SFX["crack"], t, 0.9); add(SFX["knock"], t + 0.1, 0.6); add(timp(1.2, 41), t, 0.6)
    elif e == "crawl":
        add(noise_rustle(0.8), t, 0.2)
    elif e == "stare":
        add(pizz(SC[4], 0.6), t, 0.25); add(pizz(SC[4], 0.6), t + 0.6, 0.25)
    elif e == "tug":
        for i in range(6):
            add(SFX["creak"][:int(0.25 * SR)], t + i * 0.6, 0.25); add(woodblock(500 + 60 * (i % 2)), t + i * 0.6, 0.15)
    elif e == "snap":
        add(SFX["crack"], t, 1.0); add(stab(164.81, 0.8, (1, 1.19, 1.5)), t, 0.7); add(timp(1.2, 41), t, 0.7)
    elif e == "toss":
        add(SFX["knock"], t + 0.3, 0.4); add(SFX["knock"], t + 0.6, 0.3)
    elif e == "sparks":
        add(SFX["sparkle"], t, 0.25)
    elif e == "ignite":
        add(SFX["whoosh"], t, 0.5); add(gliss(165, 660, 0.8), t, 0.2); add(stab(196.0, 1.0, (1, 1.26, 1.5)), t + 0.3, 0.5)
    elif e == "joy":
        for i in range(6):
            add(SFX["boing"][:int(0.4 * SR)], t + i * 0.45, 0.12); add(pizz(SC[7 + (i % 5)], 0.4), t + i * 0.45, 0.18)
    elif e in ("bump", "push_back"):
        add(gliss(247, 294 if e == "bump" else 220, 0.4), t, 0.2); add(woodblock(800), t + 0.3, 0.25)
    elif e == "glare":
        add(pizz(SC[3], 0.4), t, 0.3); add(pizz(SC[1], 0.4), t + 0.3, 0.3)
    elif e == "share":
        add(pizz(SC[9], 0.8), t, 0.2); add(pizz(SC[11], 0.8), t + 0.4, 0.2)
    elif e == "relax":
        add(gliss(392, 330, 1.2), t, 0.1)
    elif e == "fizzle":
        add(hiss(1.6, 0.25), t, 1.0); add(gliss(330, 147, 1.5), t, 0.15)
    elif e == "smoke_face":
        add(SFX["whoosh"], t, 0.2)
        for i in range(3):
            add(woodblock(320), t + 0.3 + i * 0.3, 0.25)
    elif e == "wave":
        add(noise_rustle(0.8), t, 0.2)
    elif e == "coal":
        add(low_hum(4.0, 41), t, 0.15)
    elif e == "look_each":
        add(pizz(SC[7], 0.5), t, 0.2); add(pizz(SC[9], 0.5), t + 0.8, 0.2)
    elif e == "scarf_look":
        add(pizz(SC[11], 0.8), t, 0.18)
    elif e == "hug_scarf":
        add(gliss(392, 330, 1.6), t, 0.1)
    elif e in ("point_wind", "point_fire"):
        add(pizz(SC[12 if e == "point_wind" else 7], 0.4), t, 0.3)
    elif e == "sigh":
        add(gliss(294, 196, 1.0), t, 0.15)
    elif e == "scarf_in":
        add(noise_rustle(1.0), t, 0.3); add(pizz(SC[5], 0.6), t + 0.8, 0.2)
    elif e == "smolder":
        add(hiss(1.0, 0.1), t, 1.0)
    elif e == "whoosh_fire":
        add(SFX["whoosh"], t, 0.6); add(stab(164.81, 0.7, (1, 1.19, 1.5)), t, 0.6)
    elif e == "yank":
        add(gliss(330, 660, 0.3), t, 0.25)
    elif e == "chase":
        steps(t, 14, 0.32, 0.25, 3); add(SFX["whoosh"], t + 2.0, 0.3); add(SFX["whoosh"], t + 3.2, 0.3)
    elif e == "dive":
        add(SFX["boing"], t, 0.3); add(gliss(440, 880, 0.5), t, 0.2)
    elif e == "splat":
        add(SFX["knock"], t, 0.5); add(hiss(1.4, 0.35), t + 0.05, 1.0); add(timp(0.9, 49), t, 0.5)
    elif e == "get_up":
        add(noise_rustle(0.6), t, 0.2)
    elif e == "clog":
        add(SFX["bubble"][:int(0.8 * SR)], t, 0.25); add(pizz(SC[1], 0.6), t, 0.25)
    elif e == "poke":
        for i in range(4):
            add(SFX["knock"][:int(0.15 * SR)], t + i * 0.4, 0.3)
    elif e == "window_push":
        add(SFX["creak"], t, 0.35)
    elif e == "window_open":
        add(SFX["whoosh"], t, 0.5); add(stab(164.81, 0.6, (1, 1.19, 1.41)), t, 0.5)
    elif e == "storm":
        add(timp(2.0, 37), t, 0.4)
    elif e == "ember_jump":
        add(SFX["pop"], t, 0.5); add(gliss(330, 880, 0.4), t, 0.15)
    elif e == "ember_land":
        add(SFX["pop"], t, 0.3); add(pizz(SC[12], 0.3), t, 0.2)
    elif e == "floor_fire":
        add(SFX["whoosh"], t, 0.7); add(stab(164.81, 1.2, (1, 1.19, 1.5, 2)), t, 0.8); add(timp(1.6, 37), t, 0.8)
    elif e == "throw":
        add(SFX["whoosh"], t, 0.25); add(SFX["whoosh"], t + 0.7, 0.25)
    elif e == "steam":
        add(hiss(2.0, 0.45), t, 1.0)
    elif e == "fly_items":
        add(SFX["whoosh"], t, 0.4); add(SFX["boing"], t + 0.3, 0.2)
    elif e == "grab":
        add(pizz(SC[7], 0.3), t, 0.3)
    elif e == "run_jump":
        steps(t, 4, 0.25, 0.3, 3)
    elif e == "burst_door":
        add(SFX["crack"], t, 0.8); add(SFX["knock"], t, 0.6); add(timp(1.2, 41), t, 0.7)
    elif e == "outside_fire":
        add(SFX["whoosh"], t, 0.5)
    elif e == "pant":
        for i in range(6):
            add(hiss(0.25, 0.12), t + i * 0.4, 1.0)
    elif e == "bag":
        add(noise_rustle(0.6), t, 0.25)
    elif e == "relief":
        add(pizz(SC[9], 0.8), t, 0.22); add(pizz(SC[11], 0.8), t + 0.3, 0.22); add(pizz(SC[12], 0.9), t + 0.6, 0.22)
    elif e == "flake":
        add(glassy(1319, 1.4), t, 0.15); add(SFX["sparkle"][:int(0.6 * SR)], t + 0.4, 0.12)
    elif e == "ember_out":                                  # «تسسس» ثم صمت
        add(hiss(0.8, 0.3), t, 1.0)
    elif e == "frozen":
        add(timp(1.4, 37), t + 0.4, 0.4)
    elif e == "collapse":
        add(SFX["crack"], t, 0.7); add(SFX["rumble"][:int(2.5 * SR)], t, 0.4); add(SFX["knock"], t + 0.3, 0.5)
    elif e == "huddle":
        for i in range(5):
            add(woodblock(1500 + 120 * (i % 2)), t + i * 0.09, 0.1)
    elif e == "end":
        add(church_bell(164.81, 3.0), t - 1.6, 0.1)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85

tt = np.arange(int(DUR * SR)) / SR
g = np.ones_like(tt)
g = np.minimum(g, np.clip(np.maximum((OUT - tt) / 0.6, (tt - (OUT + 1.6)) / 1.0), 0.05, 1))   # صمت عند انطفاء الجمرة
(track).astype(np.float32).tofile(f"{S}/sfx.f32")
m = load(None, path=f"{S}/music/khashab.wav")[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
(m * 0.7 * g).astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.75[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
                "aformat=channel_layouts=stereo,atrim=0:120,afade=t=in:d=0.5,afade=t=out:st=119.2:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
