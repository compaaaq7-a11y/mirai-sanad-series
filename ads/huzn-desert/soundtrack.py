# صوت «دعاء الهم والحزن» على مشهد رجل الصحراء (مأخوذ من karb-desert): عاصفة تتبع منحنى WIND في karb.js، خطوات رمل على كل خطوة، ارتطام عند التعثّر والانهيار،
# ثم سكون ونسمة مع الفجر — بلا موسيقى. والصوت: تسجيل صاحب القناة نفسه (voice/seg_*.wav من docs/pronunciation/dua-karb-ref.m4a).
# الصوت مفخّم تفخيماً خفيفاً (pitch ×0.891 مع إزاحة الرنين) حتى لا يُعرف صاحبه — انظر README.
# python3 soundtrack.py → soundtrack.wav (32 ث، 48kHz ستيريو)
import json, numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import lfilter
H = Path(__file__).parent
SR, DUR, INTRO = 48000, 52.0, 3.0                                       # مقدّمة 3 ث (القربة + وصول العاصفة)
t = np.arange(int(SR * (DUR + INTRO))) / SR - INTRO                     # t = زمن القصة (سالب في المقدّمة)
sm = lambda p: (lambda q: q * q * (3 - 2 * q))(np.clip(p, 0, 1))
seg = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
CALM = sm(seg(t, 12, 40))
ARR = np.where(t >= 0, 1, sm(seg(t, -2.2, -.2)))
WIND = (.12 + .88 * ARR) * ((1 - CALM) * 1 + .13 * CALM) + .45 * bump(t, 3.25, .35) + .25 * bump(t, 7.1, .4) + .12 * np.sin(t * 2.3) * np.sin(t * .71) * (1 - CALM)
rng = np.random.default_rng(11)
lp = lambda x, a, n=1: [x := lfilter([a], [1, a - 1], x) for _ in range(n)][-1]

WIND_GAIN = .07                                                       # كانت .30 (مع الخطوات)
out = np.zeros((len(t), 2))
for ch in range(2):
    n = rng.normal(0, 1, len(t))
    roar = lp(n, .010, 2) * 10                                         # هدير منخفض
    howl = lp(n, .05, 1) * (1 + .6 * np.sin(2 * np.pi * (.17 + .04 * ch) * t + ch))   # عويل يتموّج
    hiss = (lp(n, .5, 1) - lp(n, .12, 1)) * 1.1                        # فحيح الرمل المتطاير
    w = np.clip(WIND, 0, None)
    out[:, ch] = (roar * .6 + howl * .4) * w ** 1.4 + hiss * np.clip(w - .1, 0, None) ** 1.6
out *= WIND_GAIN / (np.abs(out).max() + 1e-9)                         # الريح خفيفة جداً (بطلب صاحب القناة)

def burst(at, dur, gain, a_lo, a_hi, seed):                            # ضجيج قصير مرشَّح (خطوة/ارتطام)
    r = np.random.default_rng(seed); L = int(dur * SR); s0 = int((at + INTRO) * SR)
    x = r.normal(0, 1, L); x = lp(x, a_hi, 1) - lp(x, a_lo, 1)
    env = np.exp(-np.arange(L) / (L / 4)) * np.minimum(1, np.arange(L) / (.004 * SR))
    if s0 + L < len(t): out[s0:s0 + L] += (x * env * gain)[:, None]
for i, s in enumerate(json.loads((H / 'steps.json').read_text())):   # خطوات في الرمل (من محرّك المشهد)
    burst(s + .02, .16, .05 if s < 5 else .04, .02, .35, i)
burst(3.52, .35, .16, .004, .08, 90)                                   # ركبته على الرمل عند التعثّر
burst(8.02, .45, .2, .003, .07, 91)                                   # الانهيار على ركبتيه
for j, x in enumerate(np.arange(-1.95, -1.35, 1 / 11)): burst(x, .05, .035, .15, .6, 200 + j)   # هزّ القربة الفارغة
burst(-.53, .25, .13, .01, .2, 300)                                   # القربة تسقط على الرمل
for j, x in enumerate(np.arange(-.35, 1.3, .16)): burst(x, .09, .018 * (1 - (x + .35) / 1.8), .05, .3, 310 + j)   # تتدحرج

# نسمة الفجر بعد السكون + تلاشٍ أخير
out *= (1 - sm(seg(t, DUR - .8, DUR)))[:, None]

# ---------- الصوت: الحديث (حمدان) ثم الدعاء («اللهم» بلفظ صاحب القناة + حمدان) ----------
hadith = sf.read(H / 'hadith_placed.wav')[0]                       # موضوع مسبقاً على زمن الفيديو (من 0.4 ث)
dua = sf.read(H / 'voice_dry.wav')[0]                              # جمل الدعاء بوقفاتها (times.json)، يبدأ عند زمن القصة 14.3
voice = np.zeros(len(t)); voice[:len(hadith)] += hadith[:len(voice)] * .92
s0 = int((14.3 + INTRO) * SR); voice[s0:s0 + len(dua)] += dua[:len(voice) - s0]
# صدى صحراوي خفيف (ارتدادان) يقلّ مع العاصفة لأن الريح تبتلعه
wet = np.zeros_like(voice)
for d, g in [(.17, .2), (.39, .1)]: wet[int(d * SR):] += voice[:-int(d * SR)] * g
wet = lp(wet, .25, 1) * (.4 + .6 * CALM)
vv = voice + wet
duck = 1 - .45 * np.clip(lp(np.abs(voice), .0005, 2) * 25, 0, 1)        # الريح تخفت قليلاً تحت الصوت
out *= duck[:, None]
out[:, 0] += vv * .9; out[:, 1] += vv * .9
out *= .89 / (np.abs(out).max() + 1e-9)
sf.write(H / 'soundtrack_raw.wav', out, SR)
print('soundtrack_raw.wav', DUR + INTRO)
