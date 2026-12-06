# صوت «قل من ينجيكم»: التلاوة كما هي من مقطع صاحب القناة (recitation.wav) + بحر ورعد خفيفان جداً يتبعان منحنيات sea.js — بلا موسيقى.
# python3 soundtrack.py → soundtrack.wav (60 ث، 48kHz ستيريو)
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import lfilter
H = Path(__file__).parent
SR, DUR = 48000, 60.0
t = np.arange(int(SR * DUR)) / SR
sm = lambda p: (lambda q: q * q * (3 - 2 * q))(np.clip(p, 0, 1))
seg = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
STORM = 1 - sm(seg(t, 22.7, 27.8)); WARN = sm(seg(t, 33.2, 36.5)) * (1 - sm(seg(t, 52.3, 55.5)))
lp = lambda x, a: lfilter([a], [1, a - 1], x)
rng = np.random.default_rng(5); amb = np.zeros((len(t), 2))
for ch in range(2):
    n = rng.normal(0, 1, len(t))
    surf = lp(lp(n, .02), .02) * 6 * (1 + .7 * np.sin(2 * np.pi * (.11 + .02 * ch) * t + ch))   # أمواج تتكسّر
    lap = lp(n, .006) * 14 * (.6 + .4 * np.sin(2 * np.pi * .25 * t))                          # ارتطام هادئ
    amb[:, ch] = surf * (.25 + .75 * STORM + .3 * WARN) + lap * .5
amb /= np.abs(amb).max()
def thunder(at, g, seed):
    r = np.random.default_rng(seed); L = int(3 * SR); s0 = int(at * SR); x = lp(lp(r.normal(0, 1, L), .01), .01)
    env = np.exp(-np.arange(L) / (SR * .7)) * np.minimum(1, np.arange(L) / (SR * .08)); x = x * env / np.abs(x).max()
    e = min(len(t), s0 + L); amb[s0:e] += (x[:e - s0] * g)[:, None]
for i, (a, g) in enumerate([(.4, .9), (4.4, .5), (9.2, .5), (13.7, .5), (18.4, .5), (40.0, .8), (41.4, .5), (45.2, .7), (45.95, .45)]): thunder(a, g, i)
amb *= .07 / np.abs(amb).max()                                  # خفيف جداً تحت التلاوة
rec, sr = sf.read(H / 'recitation.wav'); assert sr == SR
if rec.ndim == 1: rec = np.stack([rec, rec], 1)
out = amb.copy(); n = min(len(rec), len(out)); out[:n] += rec[:n]
out *= (1 - sm(seg(t, DUR - .6, DUR)))[:, None]
out *= .89 / np.abs(out).max()
sf.write(H / 'soundtrack.wav', out, SR); print('soundtrack.wav')
