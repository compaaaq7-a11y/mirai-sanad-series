"""مسار «العشّ الذي يتنفّس»: مؤثرات CC0 + نغمة جريئة مع كل حركة (ري الصغير) فوق موسيقى «لحن»، ثم الإتقان إلى −14 LUFS."""
import json, subprocess, numpy as np
SR = 48000
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nafas"
HERE = "/home/user/mirai-sanad-series/art/weird-cartoon/nafas"
DUR = 90.0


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


def saw_gliss(f0, f1, dur, vib=5.5):
    """منشار موسيقي: نغمة منزلقة مرتجفة."""
    t = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** (t / dur) * (1 + 0.02 * np.sin(2*np.pi*vib*t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.2)
    return (np.sin(ph) + 0.15 * np.sin(2 * ph)) * e


def stab(root=146.83, dur=0.5, chord=(1, 1.19, 1.5, 2)):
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


SC = [293.66, 329.63, 349.23, 392.0, 440.0, 466.16, 523.25, 587.33, 659.26, 698.46, 880.0]   # ري الصغير
SFX = dict(breath=load("fs722717", 22.0, 24.8, "asetrate=36000,aresample=48000"),
           exhale=load("fs400851", 0, 2.2, "asetrate=38400,aresample=48000"),
           crickets=load("fs402734", 2, 38), rumble=load("fs217657", 0, 12), owl=load("fs528623", 5.4, 7.3),
           squish=load("fs485484", 7.0, 7.7), beat=load("fs784658"), scribble=load("fs467201", 1.0, 19.0),
           step=load("fs770586", 1.1, 1.55), boing=load("fs277291", 0, 0.9), sparkle=load("fs880771", 0, 1.2),
           whoosh=load("fs60002"), pop=load("fs741368", 0, 0.3), crack=load("fs164472"), knock=load("fs383761", 0.68, 0.98),
           wind=load("fs877972", 0, 30.0), creak=load("fs506665"))

track = np.zeros(int(DUR * SR) + SR * 4)
cnt = {"print": 0, "step": 0}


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


ev = json.load(open(f"{S}/events.json"))
for t, e in ev:
    if e == "crickets":
        bed(SFX["crickets"], 0.0, 50.0, 0.16, 2.0); bed(SFX["crickets"], 62.0, 88.0, 0.12, 2.0)
    elif e == "inhale":
        add(SFX["breath"], t, 0.75 if t < 62 else 0.5)
    elif e == "final_inhale":
        add(SFX["breath"], t - 0.4, 1.0); add(low_hum(2.0, 49), t, 0.25)
    elif e in ("eye1", "eye2"):
        add(pizz(SC[7] if e == "eye1" else SC[9], 0.4), t, 0.5)
    elif e == "crouch":
        add(saw_gliss(500, 380, 0.35), t, 0.2)
    elif e == "jump":
        add(saw_gliss(300, 900, 0.6), t, 0.3); add(SFX["boing"], t, 0.4)
    elif e == "land":
        add(woodblock(500), t, 0.7); add(timp(0.5, 70), t, 0.5)
    elif e == "reveal":
        add(stab(), t, 0.9); add(timp(1.4, 41), t, 0.9); add(saw_gliss(587, 294, 1.8), t + 0.1, 0.35)
    elif e == "steps_g":
        for i in range(10):
            add(SFX["step"], t + 0.18 + i * 0.36, 0.35); add(pizz(SC[(i * 3) % 7], 0.3), t + 0.18 + i * 0.36, 0.2)
    elif e == "lean":
        add(pizz(SC[4]), t, 0.4); add(pizz(SC[3]), t + 0.25, 0.4)
    elif e == "exhale":
        add(SFX["exhale"], t - 0.1, 1.0); add(SFX["whoosh"], t, 0.9); add(stab(174.61), t + 0.05, 0.8)
    elif e == "tumble_land":
        add(SFX["boing"], t + 0.5, 0.6); add(woodblock(450), t + 0.55, 0.8)
    elif e == "laugh":
        for i in range(5):
            add(pizz(SC[8 - i % 3], 0.2), t + i * 0.16, 0.35)
    elif e == "huff":
        add(saw_gliss(440, 330, 0.5), t, 0.25)
    elif e in ("gesture", "point", "shrug"):
        add(pizz(SC[5]), t, 0.35); add(pizz(SC[7]), t + 0.14, 0.35)
    elif e == "print":
        n = cnt["print"]; cnt["print"] += 1
        add(woodblock(1500 + 60 * (n % 4)), t, 0.35); add(pizz(SC[n % 8], 0.25), t, 0.18)
    elif e == "tik":
        add(woodblock(1900), t, 0.9); add(bell(SC[10], 1.5), t + 0.05, 0.25)
    elif e == "droop":
        add(saw_gliss(440, 220, 0.9), t, 0.3)
    elif e == "crest_up":
        add(saw_gliss(330, 990, 0.35), t, 0.3); add(stab(196.0, 0.3), t, 0.5)
    elif e == "scribble":
        add(SFX["scribble"][:int(5.0 * SR)], t, 0.5)
    elif e == "done":
        add(pizz(SC[7]), t, 0.5); add(bell(SC[9], 1.2), t + 0.12, 0.25)
    elif e == "pull":
        add(saw_gliss(700, 180, 2.4), t, 0.35); add(SFX["creak"], t + 0.3, 0.5)
    elif e == "gone":
        add(SFX["pop"], t + 0.6, 0.6)
    elif e == "crack":
        add(SFX["crack"], t, 1.0); add(SFX["rumble"][:int(4 * SR)], t, 0.8); add(timp(1.2, 41), t, 0.8)
    elif e == "descend":
        add(low_hum(5.5, 41), t, 0.35)
    elif e == "grow":
        for i in range(8):
            add(SFX["creak"][:int(0.5 * SR)], t + i * 0.8, 0.25); add(pizz(SC[i % 7], 0.3), t + i * 0.8, 0.3)
        add(SFX["sparkle"], t + 4.0, 0.4)
    elif e == "root_up":
        add(SFX["creak"], t, 0.5)
    elif e == "tap":
        add(SFX["knock"], t, 0.6); add(woodblock(1500), t, 0.4)
    elif e == "pulse":
        for i in range(3):
            add(SFX["beat"], t + i * 0.6, 0.9)
    elif e == "eye_open":
        add(SFX["squish"], t, 0.9); add(stab(146.83, 0.8), t + 0.3, 0.9); add(timp(1.4, 37), t + 0.3, 0.8)
    elif e == "look":
        add(saw_gliss(587, 440, 0.8), t, 0.25)
    elif e == "approach":
        bed(SFX["wind"], t, 68.5, 0.35, 1.0); add(low_hum(5.0, 46), t, 0.3)
        for i in range(5):
            add(timp(0.6, 50), t + 0.6 + i * 1.0, 0.45)
    elif e == "owl":
        add(SFX["owl"], t, 0.7)
    elif e == "turn":
        add(pizz(SC[3]), t, 0.4)
    elif e == "glance":
        add(pizz(SC[7]), t, 0.45); add(pizz(SC[9]), t + 0.2, 0.45)
    elif e == "run":
        add(stab(146.83, 0.4), t, 0.8)
        for i in range(20):
            add(SFX["step"], t + i * 0.25, 0.3)
    elif e == "stuck":
        add(SFX["squish"], t, 0.6); add(saw_gliss(500, 300, 0.6), t, 0.3)
    elif e == "grab":
        add(pizz(SC[5]), t, 0.5)
    elif e == "pop":
        add(SFX["pop"], t, 0.9); add(SFX["boing"], t, 0.6); add(stab(196.0, 0.3), t, 0.6)
    elif e == "look_back":
        add(saw_gliss(440, 660, 0.4), t, 0.3)
    elif e == "rise":
        add(SFX["creak"], t, 0.8); add(SFX["rumble"][:int(2.5 * SR)], t, 0.5); add(stab(130.81, 0.7), t + 0.4, 0.7)
    elif e == "nest_walk":
        for i in range(12):
            add(woodblock(300 + 40 * (i % 2)), t + i * 0.45, 0.4)
    elif e == "pant":
        for i in range(4):
            add(saw_gliss(380, 300, 0.25), t + i * 0.32, 0.12)
    elif e == "knock":
        add(SFX["knock"], t, 1.0); add(woodblock(700), t, 0.4)
    elif e == "moss_fall":
        add(SFX["whoosh"], t, 0.5)
        for i in range(5):
            add(SFX["pop"], t + 0.25 + i * 0.22, 0.3)
    elif e == "reveal2":
        add(stab(146.83, 0.8), t, 0.9); add(bell(SC[7], 2.5), t + 0.1, 0.4)
    elif e == "tomorrow":
        add(SFX["sparkle"], t, 0.6); add(bell(SC[4], 2.5), t, 0.35); add(bell(SC[7], 2.5), t + 0.3, 0.3)
    elif e == "turn_cam":
        add(saw_gliss(587, 554, 1.6), t, 0.3)
    elif e == "black":
        add(timp(1.2, 41), t - 0.1, 0.6)

track = track[:int(DUR * SR)]
track = track / (np.abs(track).max() + 1e-9) * 0.9
track.astype(np.float32).tofile(f"{S}/sfx.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{S}/sfx.f32",
                "-i", f"{S}/music/nafas.wav",
                "-filter_complex", "[0:a]volume=0.9,aformat=channel_layouts=stereo[s];[1:a]volume=0.75[m];[m][s]amix=inputs=2:normalize=0:duration=longest,atrim=0:90,afade=t=out:st=89.3:d=0.7,loudnorm=I=-14:TP=-1.5:LRA=11[o]",
                "-map", "[o]", "-ar", "48000", f"{S}/mix.wav"], check=True)
print("ok")
