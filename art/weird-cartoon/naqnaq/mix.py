"""مسار «نقنق»: مؤثرات CC0 + نغمة جريئة مع كل حركة (مولّدة برمجياً، سلّم مي) فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import json, subprocess, numpy as np
SR = 48000
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/naqnaq"
HERE = "/home/user/mirai-sanad-series/art/weird-cartoon/naqnaq"
DUR = 96.0


def load(name, a=0.0, b=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{HERE}/sfx/{name}.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    return x / (np.abs(x).max() + 1e-9)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def xylo(f, dur=0.6):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/0.05)) * env(len(t), 0.002, 0.22)


def bell(f, dur=2.0):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/0.4) + 0.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/0.15)) * env(len(t), 0.002, 0.8)


def whistle(f0, f1, dur, vib=6):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur) * (1 + 0.015 * np.sin(2*np.pi*vib*t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05)
    return (np.sin(ph) + 0.08 * np.sin(2 * ph)) * e


def stab(root=164.81, dur=0.4, chord=(1, 1.19, 1.5, 2)):
    """ضربة جريئة (أكورديون/نحاس): وتر مي الصغير بموجة منشارية مرشّحة."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for r in chord:
        out += (2 * ((root * r * t) % 1.0) - 1) * 0.3
    k = np.exp(-2 * np.pi * 2000 / SR)
    y = np.zeros_like(out)
    for i in range(1, len(out)):
        y[i] = (1 - k) * out[i] + k * y[i - 1]
    return y * env(len(t), 0.008, 0.2)


def timp(dur=0.8, f0=62):
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.35)


def woodblock(f=900):
    t = np.arange(int(0.15 * SR)) / SR
    return np.sin(2 * np.pi * f * t) * env(len(t), 0.001, 0.03)


def laugh():
    out = np.zeros(int(0.7 * SR))
    for i in range(3):
        w = whistle(900 - i * 80, 700 - i * 80, 0.16, vib=14)
        out[int(i * 0.2 * SR):int(i * 0.2 * SR) + len(w)] += w
    return out


SC = [329.63, 369.99, 392.0, 440.0, 493.88, 523.25, 587.33, 659.26, 739.99, 783.99, 880.0]     # مي الصغير
SCM = [329.63, 369.99, 415.30, 440.0, 493.88, 554.37, 622.25, 659.26, 739.99, 830.61, 880.0]    # مي الكبير (الصباح)
SFX = dict(meow=load("fs795848"), meow2=load("fs732521"), sneeze=load("fs185415"), thunder=load("fs194364", 14.2, 19.0),
           rain=load("fs200272", 2, 50), crack=load("fs164472"), creak=load("fs506665"), scribble=load("fs467201", 1.0, 19.0),
           knock=load("fs383761", 0.68, 0.98), step=load("fs770586", 1.1, 1.55), wind=load("fs877972", 0, 31.0),
           boing=load("fs277291", 0, 0.9), sparkle=load("fs880771", 0, 1.2), whoosh=load("fs60002"), pop=load("fs741368", 0, 0.3), plop=load("fs506545"), birds=load("fs745273", 5, 40))

track = np.zeros(int(DUR * SR) + SR * 3)
cnt = {"note": 0, "dot": 0, "peck": 0, "step": 0}


def add(x, t, g=1.0):
    i = int(t * SR)
    track[i:i + len(x)] += x[:len(track) - i] * g


def bed(x, t0, t1, g, fade=1.5):
    n = int((t1 - t0) * SR)
    y = np.resize(x, n).astype(np.float64)
    tt = np.arange(n) / SR
    y *= np.minimum(1, tt / fade) * np.minimum(1, ((t1 - t0) - tt) / fade)
    add(y, t0, g)


def scale(t):
    return SCM if t >= 58 else SC


ev = json.load(open(f"{S}/events.json"))
strokes = {"scratch_nest2": 1.8, "scratch_bridge": 1.2, "scratch_branch": 4.8, "scratch_leaf": 4.4, "scratch_nest": 3.0, "scratch_door": 1.4, "scratch_path": 2.8}
for t, e in ev:
    sc = scale(t)
    if e == "tok":
        add(woodblock(1300), t, 0.9); add(xylo(sc[9], 0.3), t, 0.3)
    elif e == "roll":
        for i in range(6):
            add(xylo(sc[8 - i], 0.25), t + i * 0.3, 0.35)
    elif e == "duck":
        add(whistle(900, 300, 0.35), t, 0.4)
    elif e == "bump":
        add(woodblock(600), t, 0.8); add(SFX["boing"][:int(0.4 * SR)], t, 0.3)
    elif e == "step":
        add(SFX["step"], t, 0.55); add(timp(0.4, 55 if cnt["step"] % 2 else 70), t, 0.5); cnt["step"] += 1
    elif e in ("meow", "meow2"):
        add(SFX[e], t, 0.8)
    elif e == "inflate":
        add(whistle(250, 900, 1.1), t, 0.35)
    elif e == "sneeze":
        add(SFX["sneeze"], t - 0.2, 1.0); add(stab(), t + 0.05, 0.9); add(SFX["whoosh"], t + 0.05, 0.8)
    elif e == "thunder":
        add(SFX["thunder"], t, 0.7); add(timp(1.2, 45), t, 0.7)
    elif e == "rainstart":
        bed(SFX["rain"], t, 56.5, 0.22, 2.0); bed(SFX["wind"], t, 55.5, 0.2, 1.5)
    elif e == "creak":
        add(SFX["creak"], t, 0.8)
    elif e == "crack":
        add(SFX["crack"], t, 0.9)
    elif e == "snap":
        add(SFX["crack"], t - 0.15, 1.0); add(stab(146.83), t, 0.8)
    elif e in ("fall", "whistle_fall"):
        add(whistle(1300, 220, 2.2), t, 0.4)
    elif e == "boing":
        add(SFX["boing"], t, 0.6)
    elif e == "grab":
        add(SFX["pop"], t, 0.7); add(stab(196.0, 0.3), t, 0.5)
    elif e == "laugh":
        add(laugh(), t, 0.3)
    elif e == "coal":
        add(SFX["plop"], t, 0.8); add(woodblock(500), t + 0.3, 0.5)
    elif e == "slide":
        add(whistle(700, 240, 2.0), t, 0.35)
    elif e == "land":
        add(woodblock(450), t, 0.8); add(timp(0.5, 80), t, 0.5)
    elif e == "pick":
        add(SFX["pop"], t, 0.7); add(xylo(sc[7]), t, 0.5)
    elif e == "look":
        add(xylo(sc[4]), t, 0.4); add(xylo(sc[7]), t + 0.15, 0.4)
    elif e in strokes:
        add(SFX["scribble"][:int(strokes[e] * SR)], t, 0.45)
    elif e == "note":
        n = cnt["note"]; cnt["note"] += 1
        add(xylo(sc[(n * 2) % 9 + (1 if n % 3 == 2 else 0)], 0.5), t, 0.45)
    elif e == "sigh":
        add(whistle(520, 300, 0.9), t, 0.25)
    elif e == "twitch":
        add(xylo(sc[10], 0.3), t, 0.6); add(SFX["boing"][:int(0.5 * SR)], t, 0.35)
    elif e == "peel":
        add(stab(164.81, 0.6), t, 0.9); add(SFX["creak"], t + 0.1, 0.8); add(SFX["whoosh"], t, 0.6)
    elif e == "sprout":
        add(SFX["sparkle"], t, 0.6)
    elif e == "wrap":
        add(SFX["whoosh"], t, 0.7); add(SFX["creak"], t + 0.2, 0.6)
    elif e == "lift":
        add(whistle(300, 1200, 3.0), t, 0.3); add(bell(659.26, 2.5), t + 2.8, 0.4)
    elif e == "arrive":
        add(bell(493.88), t, 0.4); add(bell(659.26), t + 0.12, 0.35); add(SFX["sparkle"], t, 0.5)
    elif e == "leaf":
        add(SFX["whoosh"], t, 0.5)
    elif e == "fly_nest":
        add(SFX["whoosh"], t, 0.6); add(whistle(400, 900, 1.4), t, 0.25)
    elif e == "plop":
        add(SFX["plop"], t, 0.9); add(woodblock(700), t, 0.5)
    elif e == "hop":
        add(SFX["boing"][:int(0.5 * SR)], t, 0.4)
    elif e == "peck":
        n = cnt["peck"]; cnt["peck"] += 1
        add(woodblock(800 + 100 * (n % 3)), t, 0.6); add(xylo(sc[3 + n % 5], 0.3), t, 0.3)
    elif e == "content":
        add(bell(sc[7], 2.0), t, 0.35)
    elif e == "door_done":
        add(SFX["pop"], t, 0.6); add(bell(sc[9]), t, 0.35)
    elif e == "knock":
        add(SFX["knock"], t, 0.9)
    elif e == "breeze":
        add(SFX["whoosh"], t, 0.4); add(bell(sc[10], 1.2), t, 0.25)
    elif e == "wave":
        add(xylo(sc[7]), t, 0.4); add(xylo(sc[9]), t + 0.12, 0.4)
    elif e == "breath":
        add(whistle(330, 440, 0.6), t, 0.2)
    elif e == "door_open":
        add(SFX["creak"], t, 0.6); add(xylo(sc[5]), t, 0.4)
    elif e == "dot":
        n = cnt["dot"]; cnt["dot"] += 1
        add(xylo(sc[min(10, 3 + n)], 0.35), t, 0.45)
    elif e == "peep":
        for i in range(3):
            add(whistle(2200 + i * 150, 1700 + i * 100, 0.09, vib=20), t + i * 0.12, 0.25)
    elif e == "bridge":
        add(SFX["sparkle"], t, 0.6); add(bell(sc[7]), t, 0.35); add(bell(sc[9]), t + 0.12, 0.3)
    elif e == "hop_small":
        add(SFX["boing"][:int(0.4 * SR)], t, 0.35); add(xylo(sc[10], 0.3), t + 0.3, 0.4)
    elif e == "gift":
        add(SFX["whoosh"], t, 0.4)
        for i in range(4):
            add(xylo(sc[3 + 2 * i], 0.3), t + i * 0.12, 0.4)
    elif e == "pstep":
        add(woodblock(1000), t, 0.3)
    elif e == "night":
        add(bell(sc[4], 2.5), t, 0.2); add(bell(sc[7], 2.5), t + 0.4, 0.15)
    elif e == "dawn":
        bed(SFX["birds"], t, 96.0, 0.5, 2.5)
    elif e == "wake":
        add(xylo(sc[7], 0.4), t, 0.3); add(xylo(sc[9], 0.4), t + 0.15, 0.3)
    elif e == "final":
        add(bell(659.26, 2.5), t, 0.35); add(bell(987.77, 2.5), t + 0.2, 0.25)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.9
track.astype(np.float32).tofile(f"{S}/sfx.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{S}/sfx.f32",
                "-i", f"{S}/music/naqnaq.wav",
                "-filter_complex", "[0:a]volume=0.85,aformat=channel_layouts=stereo[s];[1:a]volume=0.8[m];[m][s]amix=inputs=2:normalize=0:duration=longest,atrim=0:96,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
