"""مسار «المدينة التي تسرق الذكريات»: لحن اسم رصّوص (صفّارة مولّدة) + مؤثرات CC0 + نغمة جريئة مع كل حركة
(لا الصغير) فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import json, subprocess, numpy as np
SR = 48000
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/dhikra"
HERE = "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra"
DUR = 100.0
RNG = np.random.default_rng(7)


def load(name, a=0.0, b=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{HERE}/sfx/{name}.mp3"]
    cmd += (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def pizz(f, dur=0.5):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t)*np.exp(-t/0.06)) * env(len(t), 0.002, 0.12)


def bell(f, dur=2.0):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/0.4) + 0.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/0.15)) * env(len(t), 0.002, 0.8)


def glass(f=1760, dur=1.2):
    """رنين زجاج القارورة."""
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.6*np.sin(2*np.pi*f*2.32*t) + 0.3*np.sin(2*np.pi*f*4.1*t)*np.exp(-t/0.05)) * env(len(t), 0.001, 0.35)


def whistle(notes=((659.26, .30), (523.25, .30), (880.0, .62)), shift=1.0, trem=0.0):
    """لحن اسم رصّوص: صفّارة أوكارينا (جيب + نفَس + اهتزاز)."""
    out = []
    for f, d in notes:
        t = np.arange(int(d * SR)) / SR
        ff = f * shift * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.15))
        ph = 2 * np.pi * np.cumsum(ff) / SR
        x = np.sin(ph) + 0.08 * np.sin(2 * ph)
        x += 0.05 * RNG.standard_normal(len(t))
        if trem:
            x *= 1 - trem * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t))
        e = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06)
        out.append(x * e)
        out.append(np.zeros(int(0.04 * SR)))
    return np.concatenate(out)


def echo(x, dl=0.23, fb=0.45, n=5):
    y = np.zeros(len(x) + int(dl * SR * n))
    for i in range(n):
        o = int(dl * SR * i)
        y[o:o + len(x)] += x * fb ** i
    return y


def saw_gliss(f0, f1, dur, vib=5.5):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur) * (1 + 0.02 * np.sin(2*np.pi*vib*t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / 0.12) * np.minimum(1, (dur - t) / 0.15)
    return (np.sin(ph) + 0.25 * np.sin(2 * ph)) * e


def stab(root=220.0, dur=0.5, chord=(1, 1.19, 1.5, 2)):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for r in chord:
        out += (2 * ((root * r * t) % 1.0) - 1) * 0.3
    k = np.exp(-2 * np.pi * 1800 / SR)
    y = np.zeros_like(out)
    for i in range(1, len(out)):
        y[i] = (1 - k) * out[i] + k * y[i - 1]
    return y * env(len(t), 0.008, 0.22)


def timp(dur=0.9, f0=55):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.4)


def woodblock(f=900):
    t = np.arange(int(0.15 * SR)) / SR
    return np.sin(2 * np.pi * f * t) * env(len(t), 0.001, 0.03)


def low_hum(dur, f=55):
    t = np.arange(int(dur * SR)) / SR
    e = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*1.5*t + np.sin(2*np.pi*0.7*t))) * e


SC = [220.0, 246.94, 261.63, 293.66, 329.63, 349.23, 392.0, 440.0, 493.88, 523.25, 659.26, 880.0]   # لا الصغير
SFX = dict(step=load("fs770586", 1.1, 1.55), pop=load("fs741368", 0, 0.3), boing=load("fs277291", 0, 0.9),
           sparkle=load("fs880771", 0, 1.2), whoosh=load("fs60002"), creak=load("fs506665"), knock=load("fs383761", 0.68, 0.98),
           beat=load("fs784658"), rumble=load("fs217657", 0, 12), wind=load("fs877972", 0, 30.0), crack=load("fs164472"),
           metal=load("fs145190"), bubble=load("fs868713"))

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
    y *= np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade)
    add(y, t0, g)


def steps(t, n, gap=0.36, g=0.3):
    for i in range(n):
        add(SFX["step"], t + i * gap, g); add(pizz(SC[(i * 2) % 8 + 2], 0.25), t + i * gap, 0.12)


bed(SFX["wind"], 0.0, 20.0, 0.12, 2.0); bed(SFX["wind"], 88.0, 100.0, 0.12, 2.0)
ev = json.load(open(f"{S}/events.json"))
for t, e in ev:
    if e == "tune":
        add(echo(whistle(), 0.3, 0.35, 4), t, 0.55)
    elif e == "tune_near":
        add(whistle(), t, 0.75)
    elif e == "guard_tune":
        add(whistle(shift=0.75, trem=0.6), t, 0.7); add(SFX["metal"][:int(0.6 * SR)], t, 0.25)
    elif e == "door_tune":
        add(echo(whistle(shift=0.5), 0.27, 0.55, 6), t, 0.7); add(low_hum(2.5, 55), t, 0.3)
    elif e in ("eye1", "eye2", "eye_g"):
        add(pizz({"eye1": SC[9], "eye2": SC[10], "eye_g": SC[7]}[e], 0.4), t, 0.5)
    elif e == "crest_up":
        add(saw_gliss(330, 990, 0.35), t, 0.25)
    elif e == "walk":
        steps(t, 6)
    elif e == "note":
        add(stab(220.0, 0.6), t, 0.7); add(bell(SC[10], 1.5), t + 0.1, 0.3)
    elif e == "tilt":
        add(saw_gliss(440, 520 if t < 10.5 else 380, 0.3), t, 0.2)
    elif e == "open_beak":
        add(pizz(SC[11], 0.3), t, 0.4)
    elif e == "hand_back":
        add(woodblock(700), t, 0.6)
    elif e == "shake":
        for i in range(4):
            add(woodblock(1100 + 200 * (i % 2)), t + i * 0.18, 0.4)
    elif e == "follow":
        steps(t, 16, 0.38)
    elif e == "city":
        add(stab(174.61, 0.9), t, 0.8); add(timp(1.4, 44), t, 0.8); add(SFX["sparkle"], t + 0.3, 0.4)
    elif e == "guard_eye":
        add(SFX["metal"], t, 0.5); add(stab(207.65, 0.5, (1, 1.19, 1.41)), t, 0.6)
    elif e == "jar_offer":
        add(glass(1568, 1.0), t + 0.6, 0.35); add(SFX["creak"][:int(0.8 * SR)], t, 0.3)
    elif e == "refuse":
        for i in range(4):
            add(woodblock(900 + 150 * (i % 2)), t + i * 0.2, 0.45)
    elif e == "lock_open":
        add(SFX["metal"][:int(0.8 * SR)], t, 0.6); add(SFX["boing"], t + 0.05, 0.3)
    elif e == "gate_glow":
        add(SFX["sparkle"], t, 0.5); add(bell(SC[7], 2.0), t, 0.25)
    elif e == "enter":
        add(SFX["whoosh"], t, 0.35)
    elif e == "shock":
        add(stab(220.0, 0.8), t, 0.9); add(timp(1.2, 41), t, 0.8); add(saw_gliss(880, 440, 0.8), t + 0.1, 0.25)
    elif e == "smile":
        add(saw_gliss(300, 600, 0.6), t, 0.2); add(SFX["creak"][:int(0.6 * SR)], t, 0.3)
    elif e == "market":
        add(bell(SC[9], 2.0), t, 0.3); add(bell(SC[10], 2.0), t + 0.25, 0.25)
    elif e == "jars":
        for i in range(10):
            add(glass(1400 + 90 * (i % 5), 0.6), t + i * 0.42, 0.12)
    elif e == "spot":
        add(pizz(SC[10]), t, 0.45); add(pizz(SC[11]), t + 0.18, 0.45)
    elif e == "crouch":
        add(saw_gliss(500, 380, 0.4), t, 0.2)
    elif e == "jump":
        add(saw_gliss(300, 900, 0.5), t, 0.3); add(SFX["boing"], t, 0.4)
    elif e == "clink":
        add(glass(1760, 1.2), t, 0.6)
    elif e == "land":
        add(woodblock(500), t, 0.6); add(timp(0.5, 70), t, 0.4)
    elif e == "catch":
        add(glass(1318, 0.8), t, 0.45); add(pizz(SC[7]), t, 0.4)
    elif e == "crowd_turn":
        for i in range(6):
            add(woodblock(1800 + 100 * i), t + i * 0.05, 0.12)
    elif e == "memory":
        add(SFX["bubble"], t, 0.3); add(echo(whistle(((523.25, .4), (659.26, .4), (440.0, .8)), 0.5), 0.4, 0.4, 3), t + 0.6, 0.25)
    elif e == "turn_glass":
        add(saw_gliss(660, 440, 1.2), t, 0.2)
    elif e == "glass_tap":
        add(glass(1975, 1.5), t, 0.5); add(glass(1975, 1.5), t + 0.4, 0.35)
    elif e == "pencil":
        add(saw_gliss(392, 330, 0.6), t, 0.2)
    elif e == "scratch":
        add(SFX["crack"][:int(0.4 * SR)], t, 0.25)
    elif e == "beckon":
        add(pizz(SC[3]), t, 0.35); add(pizz(SC[3]), t + 0.3, 0.35)
    elif e == "heartbeat":
        for i in range(4):
            add(SFX["beat"], t + i * 0.9, 0.5)
    elif e == "heart_room":
        bed(SFX["beat"], t, 88.0, 0.35, 1.0); add(low_hum(4.0, 55), t, 0.3)
    elif e == "drawings":
        for i in range(6):
            add(pizz(SC[i + 4], 0.4), t + 0.3 + i * 0.66, 0.25)
    elif e == "today":
        add(stab(220.0, 0.7), t, 0.8); add(bell(SC[11], 2.0), t + 0.05, 0.3)
    elif e == "moon_flash":
        add(SFX["sparkle"], t, 0.5)
    elif e == "realize":
        add(timp(1.2, 41), t, 0.8); add(saw_gliss(660, 330, 1.2), t, 0.2)
    elif e == "cage":
        add(SFX["crack"][:int(2.5 * SR)], t, 0.15); add(low_hum(3.0, 49), t, 0.35)
    elif e == "slow_turn":
        add(saw_gliss(440, 415, 1.0), t, 0.2)
    elif e in ("twig_eye", "twig_eye2"):
        add(pizz(SC[1]), t, 0.4)
    elif e == "squeeze":
        add(SFX["rumble"][:int(4 * SR)], t, 0.6); add(SFX["creak"], t + 0.5, 0.5)
    elif e in ("draw_door", "draw_door2"):
        for i in range(8 if e == "draw_door" else 5):
            add(saw_gliss(500 + 40 * i, 700 + 40 * i, 0.3), t + i * 0.36, 0.12)
    elif e == "stop":
        add(woodblock(1900), t, 0.8)
    elif e == "decide":
        add(stab(261.63, 0.5), t, 0.7)
    elif e == "door_glow":
        add(SFX["sparkle"], t, 0.6); add(bell(SC[7], 2.5), t, 0.3); add(bell(SC[10], 2.5), t + 0.2, 0.25)
    elif e == "beckon2":
        add(pizz(SC[7]), t, 0.4); add(pizz(SC[9]), t + 0.2, 0.4)
    elif e == "cross":
        add(SFX["whoosh"], t, 0.6)
    elif e == "flash":
        add(saw_gliss(400, 1600, 0.7), t, 0.3); add(SFX["sparkle"], t + 0.3, 0.5)
    elif e == "tumble":
        add(SFX["boing"], t + 0.3, 0.5)
    elif e == "pant":
        for i in range(4):
            add(saw_gliss(380, 300, 0.25), t + i * 0.34, 0.1)
    elif e == "who":
        add(pizz(SC[7]), t, 0.5); add(pizz(SC[9]), t + 0.18, 0.5)
    elif e == "jar_out":
        add(SFX["pop"], t + 0.4, 0.5); add(glass(1568, 1.0), t + 0.8, 0.35)
    elif e == "memory2":
        add(SFX["bubble"], t, 0.3)
    elif e == "wing_beak":
        add(bell(SC[9], 2.0), t, 0.35); add(bell(SC[7], 2.5), t + 0.4, 0.3)
    elif e == "shock2":
        add(timp(1.4, 37), t, 0.8); add(saw_gliss(587, 294, 1.2), t, 0.2)
    elif e == "fade_note":
        add(SFX["sparkle"], t + 0.4, 0.3)
    elif e == "black":
        add(timp(1.0, 41), t, 0.4)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.9
track.astype(np.float32).tofile(f"{S}/sfx.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{S}/sfx.f32",
                "-i", f"{S}/music/dhikra.wav",
                "-filter_complex", "[0:a]volume=0.9,aformat=channel_layouts=stereo[s];[1:a]volume=0.7[m];[m][s]amix=inputs=2:normalize=0:duration=longest,atrim=0:100,afade=t=out:st=99.4:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
