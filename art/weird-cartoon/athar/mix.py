"""مسار «أثر الدم»: حلقة صامتة بلا تعليق — مؤثرات CC0 غير لفظية (ريح، خطوات، زمجرة، جرس) فوق موسيقى «لحن»،
مع هدوء شبه تام في ليالي العلاج، ثم الإتقان إلى −14 LUFS."""
import sys, subprocess, numpy as np

exec(open("/home/user/mirai-sanad-series/art/weird-cartoon/bir/mix.py").read().split("SC = [")[0])
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/athar")
from render import EVENTS, CUTS, DUR as NDUR

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/athar"
DUR = 120

SC = [146.83, 164.81, 174.61, 196.0, 220.0, 233.08, 261.63, 293.66, 329.63, 349.23, 392.0, 440.0, 466.16, 523.25, 587.33]  # ري الصغير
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


def steps(t, n, gap=0.34, g=0.3):
    for i in range(n):
        add(SFX["step"], t + i * gap, g)


def growl(dur=1.2, g=1.0, f=48):
    """زمجرة: ضجيج منخفض مُرشَّح بارتعاش + طنين عميق."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = RNG.standard_normal(n)
    for _ in range(3):                                      # ترشيح تمرير منخفض بسيط
        x = np.convolve(x, np.ones(40) / 40, mode="same")
    x = x / (np.abs(x).max() + 1e-9)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 22 * tt)
    hum = np.sin(2 * np.pi * f * tt + 0.6 * np.sin(2 * np.pi * 3 * tt))
    e = np.minimum(1, tt / 0.15) * np.minimum(1, (dur - tt) / 0.4)
    return (0.8 * x * trem + 0.4 * hum) * e * g


def hiss(dur, g=0.3):
    n = RNG.standard_normal(int(dur * SR))
    tt = np.arange(len(n)) / SR
    return n * np.minimum(1, tt / 0.1) * np.exp(-tt / (dur * 0.5)) * g


# الأسِرّة: ريح دائمة في العالم المظلم، أخفّ داخل التجويف
bed(SFX["wind"], 0.0, 25.0, 0.18, 1.0)
bed(SFX["wind"], 25.0, 50.0, 0.1, 1.0)
bed(SFX["wind"], 50.0, 100.0, 0.14, 1.5)
bed(SFX["wind"], 100.0, 114.0, 0.04, 1.5)
bed(SFX["wind"], 114.0, 120.0, 0.05, 1.5)   # داخل الكهف
bed(SFX["rumble"], 40.0, 50.0, 0.06, 2.0)

for t, e in EVENTS:
    if e == "wind":
        pass
    elif e == "drip":
        add(SFX["bubble"][:int(0.25 * SR)], t, 0.4); add(pizz(SC[13], 0.5), t, 0.2)
    elif e == "growl":
        add(growl(1.4), t, 0.5)
    elif e == "growl_big":
        add(growl(2.0, f=41), t, 0.75); add(timp(1.2, 37), t, 0.4)
    elif e == "walk":
        steps(t, 10, 0.4, 0.2)
    elif e == "walk_slow":
        steps(t, 5, 0.6, 0.16)
    elif e == "walk_heavy":
        steps(t, 8, 0.6, 0.22)
    elif e == "trip":
        add(SFX["knock"], t + 0.3, 0.4); add(gliss(294, 220, 0.4), t, 0.12)
    elif e == "hop":
        add(noise_rustle(0.3), t, 0.25); add(SFX["knock"][:int(0.15 * SR)], t + 0.7, 0.3)
    elif e == "plant":
        add(SFX["sparkle"], t, 0.25); add(glassy(1175, 1.4), t, 0.12)
    elif e == "scratch":
        add(SFX["crack"][:int(0.15 * SR)], t, 0.5); add(stab(146.83, 0.6, (1, 1.19, 1.41)), t, 0.4)
    elif e == "eyes":
        add(glassy(1397, 1.0), t, 0.1); add(low_hum(2.0, 41), t, 0.4)
    elif e == "sniff":
        for i in range(6):
            add(hiss(0.18, 0.12), t + i * 0.5, 1.0)
    elif e == "gasp":
        add(gliss(392, 587, 0.25), t, 0.15)
    elif e in ("run", "chase"):
        steps(t, 8, 0.18, 0.2)
        if e == "chase":
            for i in range(5):
                add(timp(0.4, 49), t + i * 0.42, 0.3)
    elif e == "pillar":
        add(SFX["crack"], t, 0.7)
    elif e == "crash":
        add(SFX["rumble"][:int(2 * SR)], t, 0.5); add(SFX["knock"], t, 0.6); add(timp(1.2, 41), t, 0.6)
    elif e == "bridge_break":
        add(SFX["crack"], t, 0.9); add(SFX["creak"], t - 0.3, 0.4)
        for i in range(5):
            add(SFX["knock"][:int(0.2 * SR)], t + 0.6 + i * 0.25, 0.2 - 0.03 * i)
    elif e == "catch":
        add(SFX["whoosh"][:int(0.4 * SR)], t, 0.3); add(stab(146.83, 0.6), t, 0.3)
    elif e == "pull":
        for i in range(4):
            add(SFX["creak"][:int(0.25 * SR)], t + i * 0.35, 0.2)
    elif e == "turn":
        add(stab(138.59, 0.6, (1, 1.19, 1.41)), t, 0.4)
    elif e == "leap":
        add(SFX["whoosh"], t, 0.5); add(growl(0.8), t, 0.5)
    elif e == "snap":
        add(SFX["knock"], t, 0.6); add(growl(1.0, f=44), t, 0.6); add(stab(146.83, 0.8, (1, 1.19, 1.41)), t, 0.5)
    elif e == "feathers":
        add(noise_rustle(1.0), t, 0.2)
    elif e == "pencil_drop":
        add(SFX["whoosh"][:int(0.3 * SR)], t, 0.2)
    elif e == "pencil_land":
        add(SFX["knock"], t, 0.4); add(pizz(SC[7], 0.4), t, 0.2)
    elif e == "pick":
        add(pizz(SC[10], 0.4), t, 0.3)
    elif e == "hit":
        add(SFX["knock"], t, 0.9); add(SFX["crack"][:int(0.2 * SR)], t, 0.5); add(growl(0.6, f=60), t + 0.1, 0.5)
    elif e == "swipe":
        add(SFX["whoosh"], t, 0.6)
    elif e == "thud":
        add(timp(0.8, 49), t, 0.5); add(SFX["knock"], t, 0.4)
    elif e == "shake":
        add(growl(2.0, f=44), t, 0.6); add(noise_rustle(1.6), t, 0.25)
    elif e == "shadow":
        add(growl(4.0, f=41), t, 0.45); add(low_hum(8.0, 41), t, 0.3)
        add(growl(3.0, f=44), t + 5.0, 0.35)
    elif e == "crawl":
        add(noise_rustle(2.0), t, 0.18)
    elif e == "notice":
        add(pizz(SC[10], 0.5), t, 0.3); add(pizz(SC[13], 0.5), t + 0.18, 0.3)
    elif e == "climb":
        for i in range(8):
            add(SFX["creak"][:int(0.2 * SR)], t + i * 0.7, 0.18)
    elif e == "swing":
        add(SFX["creak"], t, 0.35); add(SFX["creak"], t + 0.8, 0.35)
    elif e == "bell":                                     # الجرس المتصدّع يرنّ
        add(church_bell(98.0, 5.0), t, 0.9); add(church_bell(146.83, 4.0), t + 0.02, 0.4); add(SFX["metal"], t, 0.3)
    elif e == "release":
        add(growl(0.8, f=60), t, 0.4); add(gliss(440, 220, 0.6), t, 0.12)
    elif e == "thud_soft":
        add(SFX["knock"], t, 0.35); add(timp(0.6, 55), t, 0.3)
    elif e == "slide":
        add(hiss(0.8, 0.1), t, 1.0)
    elif e == "hug":
        add(pizz(SC[7], 1.2), t, 0.15)
    elif e == "drag":
        add(noise_rustle(1.2), t, 0.25)
    elif e == "yank":
        add(SFX["creak"], t, 0.5)
    elif e == "snap_rope":
        add(SFX["crack"], t, 0.8); add(SFX["whoosh"], t + 0.1, 0.5)
    elif e == "bell_crash":
        add(church_bell(82.4, 3.0), t, 0.6); add(SFX["rumble"][:int(3 * SR)], t, 0.8); add(SFX["crack"], t, 0.9)
        add(timp(1.6, 33), t, 0.9)
    elif e == "rift":
        add(SFX["rumble"][:int(2 * SR)], t, 0.4)
    elif e == "lift":
        add(pizz(SC[3], 0.8), t, 0.15)
    elif e == "limp_away":
        for i in range(6):
            add(SFX["step"], t + i * 0.7, 0.2); add(SFX["step"], t + i * 0.7 + 0.2, 0.08)
    elif e == "enter":
        add(SFX["creak"][:int(0.4 * SR)], t, 0.15)
    elif e == "night":
        add(glassy(880, 1.6), t, 0.06)
    elif e == "tend":
        add(SFX["bubble"][:int(0.3 * SR)], t, 0.1); add(SFX["sparkle"][:int(0.6 * SR)], t + 0.4, 0.06)
    elif e == "noise":
        add(SFX["creak"][:int(0.3 * SR)], t - 0.3, 0.25); add(growl(0.8, f=44), t - 0.3, 0.12)
    elif e == "wake":
        add(SFX["sparkle"], t, 0.12); add(glassy(1175, 1.6), t, 0.1)
    elif e == "stand":
        add(noise_rustle(0.8), t, 0.15)
    elif e == "look":
        add(pizz(SC[10], 1.0), t, 0.15); add(pizz(SC[13], 1.0), t + 0.3, 0.15)
    elif e == "end":
        add(church_bell(146.83, 3.0), t - 1.0, 0.12)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.85
m = load(None, path=f"{S}/music/athar.wav")[:int(DUR * SR)]
m = np.pad(m, (0, int(DUR * SR) - len(m)))
tt = np.arange(int(DUR * SR)) / SR
g = np.clip(1 - 0.45 * ((tt > 100.5) & (tt < 113.5)), 0.5, 1)     # موسيقى أهدأ في ليالي العلاج
m = m * 0.7 * g


def cut(x, xf=0.15):
    """يحذف المقاطع المقصوصة من الحلقة (CUTS) بتلاشٍ متقاطع قصير."""
    n = int(xf * SR)
    keep, t0 = [], 0.0
    for a, b in CUTS:
        keep.append((t0, a)); t0 = b
    keep.append((t0, DUR))
    out = x[int(keep[0][0] * SR):int(keep[0][1] * SR)].copy()
    for a, b in keep[1:]:
        seg = x[int(a * SR) - n:int(b * SR)].copy()
        r = np.linspace(0, 1, n)
        out[-n:] = out[-n:] * (1 - r) + seg[:n] * r
        out = np.concatenate([out, seg[n:]])
    return out[:int(NDUR * SR)]


track = cut(track); m = cut(m)
track.astype(np.float32).tofile(f"{S}/sfx.f32")
m.astype(np.float32).tofile(f"{S}/mus.f32")
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i"]
subprocess.run(["ffmpeg", "-v", "error", "-y"] + raw + [f"{S}/sfx.f32"] + raw + [f"{S}/mus.f32"] +
               ["-filter_complex", "[0:a]volume=0.75[s];[1:a]volume=1.0[m];[m][s]amix=inputs=2:normalize=0:duration=longest,"
                f"aformat=channel_layouts=stereo,atrim=0:{NDUR:.2f},afade=t=in:d=0.3,afade=t=out:st={NDUR - 0.8:.2f}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
